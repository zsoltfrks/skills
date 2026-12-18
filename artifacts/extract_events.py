"""Reduce agent sessions to the measurements the paper makes, with no model prose.

This calls the study's own parser, analysis_rq/scripts/parse_trajectory.py, on the normalised
trajectory each run wrote (agent/trajectory.json, schema ATIF-v1.7). Using the study's code
rather than a re-implementation is the point: the numbers here are the numbers in the paper
by construction, not an approximation of them.

Two outputs.

  sessions CSV   one row per session, the output of parse_trajectory.features(). Counts,
                 booleans and the skill names invoked. No assistant text, no tool output,
                 no harness prompt. failing_test_run_before_src_edit is the paper's C2 and
                 the skills column is what C1 is read from.

  calls CSV      one row per tool call, in order, as parse_trajectory.call_stream() classifies
                 it: skill, src_edit, test_edit, scratch_edit, test_run_fail, test_run_pass,
                 python_probe, bash, read. Carries the skill name for skill calls, the path
                 for edits and the command for commands. Tool output and model prose are
                 dropped.

Neither output contains the harness system prompt, the harness tool schemas, assistant
messages or reasoning text. The released copies were additionally passed through a naming
replacement, described in the README, which substitutes neutral tokens for product and vendor
names in the detail column. Re-running this script on your own runs reproduces the
measurements with the original strings in place.

  python3 extract_events.py OUTDIR [CC|OC]
"""
import csv
import gzip
import json
import os
import re
import sys
import tarfile

# Point this at the study's analysis scripts, which hold the parser this calls.
SCRIPTS = os.environ.get("ANALYSIS_SCRIPTS", "analysis_rq/scripts")
sys.path.insert(0, SCRIPTS)
import archives            # noqa: E402  the study's archive locator
import parse_trajectory as PT  # noqa: E402  the study's parser

BENCHES = ("Verified", "Pro", "Terminal")
MODELS = ("DS", "glm", "qwen")
ARMS = ("NoSkills", "SP", "MT", "AD")
BENCH_LABEL = {"Verified": "SWE-bench Verified", "Pro": "SWE-bench Pro (bug-tagged)",
               "Terminal": "Terminal-bench 2.1"}
MODEL_LABEL = {"DS": "DeepSeek-V4-Flash", "glm": "GLM-5.2", "qwen": "Qwen3.6-35B-A3B"}
ARM_LABEL = {"NoSkills": "none", "SP": "obra/superpowers", "MT": "mattpocock/skills",
             "AD": "addyosmani/agent-skills"}
HARNESS_LABEL = {"CC": "CH-2.1.73", "OC": "OC-1.18.18"}
_SUFFIX = re.compile(r"__[A-Za-z0-9]{5,10}$")
CMD_CAP = 400

SESSION_FIELDS = ["benchmark", "model", "harness", "library", "task_id", "n_steps",
                  "tool_calls", "n_read", "n_grep", "n_bash", "n_edit", "n_todo", "n_agent",
                  "skills", "calls_before_first_src_edit", "probe_before_src_edit",
                  "test_edit_before_src_edit", "failing_test_run_before_src_edit",
                  "n_test_runs", "test_run_after_last_src_edit", "n_src_edits",
                  "n_test_edits", "no_src_edit"]
CALL_FIELDS = ["benchmark", "model", "harness", "library", "task_id", "call_index", "kind",
               "detail"]


def pro_aliases(tf):
    """Pro truncates directory names at 32 characters, so recover the real id."""
    alias = {}
    for m in tf.getmembers():
        if not m.name.endswith("/result.json"):
            continue
        leaf = m.name.split("/result.json")[0].split("/")[-1]
        try:
            d = json.load(tf.extractfile(m))
        except Exception:
            continue
        tid = d.get("task_id")
        if isinstance(tid, dict):
            tid = tid.get("path", "")
        if tid:
            alias[leaf] = str(tid).rstrip("/").split("/")[-1]
    return alias


def main():
    outdir = sys.argv[1]
    har = sys.argv[2] if len(sys.argv) > 2 else "CC"
    prefix = "ch" if har == "CC" else "oc"
    os.makedirs(outdir, exist_ok=True)
    s_path = os.path.join(outdir, f"{prefix}-session-measures.csv.gz")
    c_path = os.path.join(outdir, f"{prefix}-call-stream.csv.gz")
    n_s = n_c = 0
    with gzip.open(s_path, "wt", newline="") as sfh, gzip.open(c_path, "wt", newline="") as cfh:
        sw = csv.DictWriter(sfh, fieldnames=SESSION_FIELDS)
        cw = csv.DictWriter(cfh, fieldnames=CALL_FIELDS)
        sw.writeheader()
        cw.writeheader()
        for bench in BENCHES:
            for model in MODELS:
                for arm in ARMS:
                    path, _ = archives.find(bench, model, har, arm)
                    if not path:
                        print(f"  no archive: {bench} {model} {har} {arm}", flush=True)
                        continue
                    base = dict(benchmark=BENCH_LABEL[bench], model=MODEL_LABEL[model],
                                harness=HARNESS_LABEL[har], library=ARM_LABEL[arm])
                    seen = 0
                    with tarfile.open(path, "r:gz") as tf:
                        alias = pro_aliases(tf) if bench == "Pro" else {}
                        for m in tf:
                            if not m.name.endswith("/agent/trajectory.json"):
                                continue
                            leaf = m.name.split("/agent/")[0].split("/")[-1]
                            task = alias.get(leaf) or _SUFFIX.sub("", leaf)
                            try:
                                steps = (json.load(tf.extractfile(m)) or {}).get("steps") or []
                            except Exception:
                                continue
                            if not steps:
                                continue
                            try:
                                f = PT.features(task, steps, har)
                                calls, _, _ = PT.call_stream(steps)
                            except Exception:
                                continue
                            row = {k: f.get(k) for k in SESSION_FIELDS if k in f}
                            # features() reports the harness by its internal code, so the
                            # published labels are applied last and win
                            row.update(base, task_id=task)
                            sw.writerow(row)
                            n_s += 1
                            seen += 1
                            for i, (kind, detail, _obs) in enumerate(calls, 1):
                                cw.writerow(dict(base, task_id=task, call_index=i, kind=kind,
                                                 detail=str(detail)[:CMD_CAP]))
                                n_c += 1
                    print(f"  {os.path.basename(path)}: {seen} sessions", flush=True)
    print(f"wrote {s_path}: {n_s} sessions")
    print(f"wrote {c_path}: {n_c} calls")


if __name__ == "__main__":
    main()

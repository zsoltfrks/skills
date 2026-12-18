# Artifacts package: When Skill Libraries Help Coding Agents

Three published skill libraries, obra/superpowers, mattpocock/skills and
addyosmani/agent-skills, were run against a no-library baseline across three models, two
harnesses and three benchmarks. That is 18 cells and 54 paired comparisons. Three libraries
were then edited, each at one diagnosed condition, and re-run.

Everything here supports a specific claim in the paper. Nothing here needs code you do not
have: every file is CSV, Markdown, JSON or a tar archive.

## Naming

The paper names the two harnesses CH and OC rather than by product. CH is a commercial
harness at version 2.1.73, OC is OpenCode 1.18.18, and both ran the same three open-weight
models. The motivating study in Section II used a commercial frontier model, also unnamed.

Product and vendor names have been replaced throughout with neutral tokens, so this package
names no product. Where you see `commercial-harness`, `HARNESS.md`, `vendor` or `model`, a
specific name stood in the original text. This affects only incidental strings: the
third-party library text, commands the agents issued, and a commit trailer the harness
appended. No measurement reads any of them. For the libraries verbatim, fetch the upstream
repositories listed in `libraries/UPSTREAM.md`.

## Start here

| If you want to | Open |
|---|---|
| the headline result, which comparisons gained | `data/cell_summary.csv` |
| to re-run the significance test yourself | `data/per_task_outcomes.csv` |
| the three conditions, per task | `data/per_task_conditions.csv` |
| what the three edits were worth | `data/repair_outcomes.csv` |
| what the three edits changed in behaviour | `data/repair_behaviour.csv` |
| the exact text the agents read | `libraries-as-published.tar.gz` |
| what we changed in it | `library-edits/*.diff` |
| what the agents did, step by step | `trajectory-events/` |
| to run the same diagnosis on your own library | `tools/skilldiag-0.1.0.tar.gz` |

## How to read each file

### `data/cell_summary.csv`, 51 rows

One row per comparison, a library against the no-library baseline in one cell. The row carries
the effect, the rescue and break counts, the test result and the four condition rates.

```python
import csv
rows = list(csv.DictReader(open("data/cell_summary.csv")))
gains = [r for r in rows if r["significant_q05"] == "1"]
print(len(gains))                      # 9, the paper's RQ1 answer
print({r["benchmark"] for r in gains})  # all on SWE-bench Verified
```

`effect_pct_points` is library minus baseline. `rescued` and `broken` are the discordant
pairs, tasks the library turned around and tasks it lost. `mcnemar_exact_p` is the raw test,
`bh_q_within_benchmark` the corrected one, and `significant_q05` the paper's flag.
`headroom_pct` is the share of tasks the baseline left unresolved.

### `data/per_task_outcomes.csv`, 19,610 rows

`resolved` is 0 or 1 for one arm on one task. The `none` rows are the baseline. Everything in
`cell_summary.csv` can be rebuilt from here.

```python
# the discordant pairs for one comparison, which is what McNemar uses
import csv, collections
r = list(csv.DictReader(open("data/per_task_outcomes.csv")))
k = lambda x: (x["benchmark"], x["model"], x["harness"])
cell = [x for x in r if k(x) == ("SWE-bench Verified", "GLM-5.2", "CH-2.1.73")]
base = {x["task_id"]: x["resolved"] for x in cell if x["library"] == "none"}
lib  = {x["task_id"]: x["resolved"] for x in cell if x["library"] == "obra/superpowers"}
gained = sum(1 for t in base if base[t] == "0" and lib.get(t) == "1")
lost   = sum(1 for t in base if base[t] == "1" and lib.get(t) == "0")
print(gained, lost)
```

### `data/per_task_conditions.csv`, 15,006 rows

The three conditions and the completion precondition, as 0/1 indicators on one task for one
library, across all 18 cells. `c1_routing` is whether the skill carrying the demand for a
check was invoked, `c2_adherence` whether a failing check ran before the first source edit,
`c3_single_target` whether the task has exactly one grading target, `n_grading_targets` how
many it has, and `completion` whether the model ended the session itself rather than hitting
the budget. `baseline_resolved` and `library_resolved` are the two outcomes, so rescue and
break rates can be computed per condition without joining anything.

### `data/cell_table_published.csv`, 54 rows

The cells as the paper prints them, all 18, so the table can be checked line by line.
`per_task_outcomes_in_this_package` flags the one cell whose per-task grades are not here.

### `data/repair_outcomes.csv`, 6 rows, and `data/repair_behaviour.csv`, 6 rows

Two rows per edit in the first file, since each edit is compared both against no library and
against the library it was edited from; `compared_against` says which. The second file gives
the published and edited arms side by side on the four workflow steps, which is how the paper
shows an edit moved behaviour without moving the score.

### `data/run_index.csv`, 70 rows

Which result file each run came from, with tasks graded and resolved. Provenance only.

### `trajectory-events/`

What the agents actually did, reduced to the measurements the paper makes. Four files, two per
harness.

- `ch-session-measures.csv.gz`, 10,190 sessions, and `oc-session-measures.csv.gz`, 8,418
  sessions. One row per session: tool-call counts by kind, the skills invoked, and the
  booleans the conditions are read from. `failing_test_run_before_src_edit` is C2. `skills` is
  a `|`-separated list and C1 is read from it.
- `ch-call-stream.csv.gz`, 757,973 calls, and `oc-call-stream.csv.gz`, 463,222 calls. Every
  tool call in order, classified as `skill`, `src_edit`, `test_edit`, `scratch_edit`,
  `test_run_fail`, `test_run_pass`, `python_probe`, `bash` or `read`. `detail` holds the skill
  name, the path or the command.

```python
# reproduce C2 for one cell straight from the session measures
import csv, gzip
rows = [r for r in csv.DictReader(gzip.open("trajectory-events/ch-session-measures.csv.gz","rt"))
        if r["model"] == "GLM-5.2" and r["benchmark"] == "SWE-bench Verified"
        and r["library"] == "obra/superpowers"]
c2 = 100 * sum(1 for r in rows if r["failing_test_run_before_src_edit"] == "1") / len(rows)
print(round(c2, 1))   # 78.2, the c2_adherence_pct in cell_summary.csv
```

These files were produced by `extract_events.py`, which calls the study's own parser on the
normalised trajectory each run wrote. That is deliberate: the numbers are the paper's numbers
by construction rather than a re-implementation of its rules. Checked against the published
values for all 27 commercial-harness comparisons, C2 matches exactly in 27 of 27, and C1 is
within 0.5 points in 23 of 27 and within 1.1 in all 27.

They contain no harness system prompt, no harness tool schemas, no assistant messages and no
reasoning text.

### `libraries-as-published.tar.gz` and `libraries-as-edited.tar.gz`

The three libraries as installed, and the same three with our edits applied. Diff the two
trees to see every change at once, or read `library-edits/*.diff` for the same thing per
library. `library-edits/edit_index.csv` says which condition each edit targets and how many
lines it touches. The edits are small on purpose: one changes a single passage, one changes a
single passage, and the third adds one step and carries it into two later ones.

### `prompts/` and `run-config/run_config.json`

The instruction each arm received, and the run configuration: benchmarks, task counts, models,
harness versions, per-task budget, tool environment, and the condition definitions.

## `tools/skilldiag-0.1.0.tar.gz`, the diagnostic tool

The paper's practical claim is that a team can tell *which* of the three conditions is failing
before paying for a full outcome evaluation. `skilldiag` is the tool that does that. It is a
self-contained Python package with no network access, no API keys and no model calls.

```
tar -xzf tools/skilldiag-0.1.0.tar.gz && cd skilldiag
python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"
.venv/bin/python -m pytest          # 59 tests
.venv/bin/skilldiag analyze --library examples/example-library \
                            --tasks examples/example-tasks.json \
                            --trajectories examples/example-trajectories --output out/
```

It reports, for each task, whether the relevant skill was invoked (C1), whether a test ran and
was seen to fail before the first source edit (C2), and what evidence exists that verification
covered the task's requirements (C3). Every measurement is `observed`, `not_observed` or
`unknown`, and rates are reported over decidable tasks with the unknown count printed beside
them, so missing instrumentation is never silently counted as a failure. It produces no
combined score, does not apply the paper's exploratory 30 percent threshold as a pass mark,
and estimates no effect on task resolution.

**It reproduces the measurements in this package.** `skilldiag/scripts/validate_against_study.py`
reads `data/` and `trajectory-events/` from this very archive and recomputes C1 and C2 through
the tool's own diagnostics. Across the 27 commercial-harness comparisons, C2 matches
`cell_summary.csv` exactly in 27 of 27, and C1 is within 0.5 points in 23 of 27 and within
1.1 in all 27. The run is recorded in `skilldiag/docs/validation-results.md`, and
`skilldiag/docs/research-reproduction.md` explains the two places where the tool and the study
differ by design: the tool excludes `unknown` from denominators where the study divides by
every session, and the tool treats a trace with no source edit as undefined rather than as
satisfying C2, which `--research-compat` reverses.

```
python3 skilldiag/scripts/validate_against_study.py /path/to/this/package
```

Start from `skilldiag/README.md`, then `skilldiag/docs/practitioner-guide.md` for the
procedure and `skilldiag/docs/limitations.md` before quoting any number from it.

## Libraries and attribution

The library trees are third-party content, copied as installed because altering what the
agents read would misrepresent the study, then passed through the naming replacement described
above. `libraries/UPSTREAM.md` lists the repositories and the versions installed, which is
where to get the verbatim text. The edits in `library-edits/` are ours.

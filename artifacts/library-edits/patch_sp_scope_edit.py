#!/usr/bin/env python3
"""Patch SP v5.0.2 SKILL.md files to fix the Phase 4 step 2 short-circuit pattern
observed on GLM (and to a lesser extent Pangu / Qwen) when running OC + SP.

The pattern (from cc-bench/analysis):
  Model invokes systematic-debugging, completes Phase 1-3 investigation,
  invokes TDD which writes the failing test (Phase 4 step 1), then STOPS.
  Patch contains test files only; no source-side fix. Eval scores it as a
  test-only patch and reports the bug as unresolved.

Two patches applied:
  1. systematic-debugging/SKILL.md gets a "Phase 4 Exit Gate" section appended
     that forces the model to consciously check "do I have non-test files
     modified?" before declaring done.
  2. verification-before-completion/SKILL.md gets two new rationalizations
     added to the Rationalizations table that target the specific GLM
     failure modes:
       - "I wrote a failing test ... I'm done"  ← caught by rule 1
       - "Importing the symbol the fix should add counts as the fix"
         ← caught by rule 2 (django-14915 pattern)

Idempotent. Safe to re-run.

Usage:
  python3 patch_sp_phase4_gate.py <sp-skills-root>

  Example for the OpenCode SP bundle:
    python3 patch_sp_phase4_gate.py /opt/superpowers_skills_src

  The script walks the dir and finds:
    <root>/systematic-debugging/SKILL.md
    <root>/verification-before-completion/SKILL.md

Exits 0 on success (or already-patched), 1 on missing target files.
"""
import sys, os

PHASE4_GATE = """

## Phase 4 Exit Gate (MANDATORY before declaring complete)

Before you finish this skill, verify ALL THREE conditions:

1. **Your patch modifies at least one NON-TEST file.**
   Run mentally: "Of the files in my diff, how many are NOT under `tests/`,
   `test_*`, `*_test.py`, or `conftest.py`?"
   - If the answer is 0, you have written a reproduction, NOT a fix. STOP and
     write the source-side fix in the file(s) Phase 1-3 identified as the root
     cause. Phase 4 step 1 (the failing test) is not the finish line; Phase 4
     step 2 (the source fix) is.

2. **The non-test modification addresses the Phase 3 root cause.**
   Map each non-test edit back to a specific finding from Phase 1-3. If you
   cannot do this for every edit, you have over-fixed; if some Phase 3 findings
   are unaddressed, you have under-fixed.

3. **All pre-existing tests still pass (not just your new test).**

Patches that satisfy only (1) but not (2)+(3) are "speculative fixes" — fix the
specific behavior identified in Phase 3, not the general code area.
"""

NEW_RATIONALIZATIONS = """
| "I wrote a failing test that reproduces the bug, that's the fix" | A test reproduces a bug; it does NOT fix it. Check your diff — if NO non-test files are modified, write the source fix before declaring done. Phase 4 step 1 is a reproduction; Phase 4 step 2 is the fix. |
| "The test I just wrote imports a class/function the fix should add, so adding the test counts as the fix" | A test that imports a symbol the source does not define is INVALID — it won't even run. You MUST add the symbol's definition to the source before the test can pass. |
"""

GATE_MARKER = "Phase 4 Exit Gate (MANDATORY"
RATIONALIZATION_MARKER = '"I wrote a failing test that reproduces the bug, that\'s the fix"'


def patch_phase4_gate(sd_path):
    """Append the Phase 4 Exit Gate to systematic-debugging/SKILL.md."""
    with open(sd_path) as f:
        src = f.read()
    if GATE_MARKER in src:
        print(f"  systematic-debugging/SKILL.md: ALREADY patched — skipping")
        return False
    src = src.rstrip() + "\n" + PHASE4_GATE
    with open(sd_path, "w") as f:
        f.write(src)
    print(f"  systematic-debugging/SKILL.md: added Phase 4 Exit Gate ({len(PHASE4_GATE)} chars)")
    return True


def patch_rationalizations(vbc_path):
    """Insert two new rows into the Rationalizations table in
    verification-before-completion/SKILL.md.

    Strategy: find the existing Rationalizations table (markdown table with
    '| Thought | Reality |' header), and append our two new rows right before
    the next blank line / section heading after the last existing row.
    """
    with open(vbc_path) as f:
        src = f.read()
    if RATIONALIZATION_MARKER in src:
        print(f"  verification-before-completion/SKILL.md: ALREADY patched — skipping")
        return False

    # Find the Rationalization Prevention table — header line "| Excuse | Reality |"
    # (Note: SP v5.0.2 uses "Excuse", NOT "Thought". There's also a Common
    # Failures table earlier with "| Claim | Requires | Not Sufficient |" — we
    # specifically want the Excuse/Reality one which lives under
    # "## Rationalization Prevention".)
    lines = src.splitlines(keepends=True)
    table_header_idx = None
    for i, line in enumerate(lines):
        l = line.strip().lower()
        if l.startswith("| excuse") and "| reality" in l:
            table_header_idx = i
            break
        # Accept "thought" / "rationaliz..." variants too for future-proofing.
        if l.startswith("| thought") and "| reality" in l:
            table_header_idx = i
            break
        if l.startswith("| rationaliz") and "| reality" in l:
            table_header_idx = i
            break
    if table_header_idx is None:
        print(f"  verification-before-completion/SKILL.md: NO Rationalizations table found", file=sys.stderr)
        print(f"  Searched for '| Excuse |' / '| Thought |' / '| Rationaliz... |' + '| Reality |'.", file=sys.stderr)
        return False

    # Walk forward to find where the table ends (first line that does NOT
    # start with '|' after the header). Append our rows there.
    end_idx = table_header_idx + 1
    while end_idx < len(lines) and lines[end_idx].lstrip().startswith("|"):
        end_idx += 1

    # Insert our new rows right before end_idx
    new_rows = NEW_RATIONALIZATIONS.strip("\n").splitlines(keepends=True)
    new_rows = [(r if r.endswith("\n") else r + "\n") for r in new_rows]
    lines[end_idx:end_idx] = new_rows
    with open(vbc_path, "w") as f:
        f.writelines(lines)
    print(f"  verification-before-completion/SKILL.md: added 2 rationalizations to table at line {end_idx}")
    return True


def main():
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        sys.exit(1)
    root = sys.argv[1]
    sd = os.path.join(root, "systematic-debugging", "SKILL.md")
    vbc = os.path.join(root, "verification-before-completion", "SKILL.md")

    missing = [p for p in (sd, vbc) if not os.path.isfile(p)]
    if missing:
        print(f"ERROR: target file(s) not found: {missing}", file=sys.stderr)
        sys.exit(1)

    print(f"Patching SP skills under: {root}")
    p1 = patch_phase4_gate(sd)
    p2 = patch_rationalizations(vbc)
    if p1 or p2:
        print("DONE: SP catalog patched for GLM-fix experiment.")
    else:
        print("DONE: no changes needed (already patched).")
    sys.exit(0)


if __name__ == "__main__":
    main()

# Agent Skills

You have access to the **mattpocock engineering** skills installed at `~/.config/opencode/skills/`.

## Critical rules

1. **Always check if a skill applies** before taking any action.
2. **If a skill applies, you MUST invoke it** via the `skill` tool and follow it exactly.
3. **Do not jump to fixing code** without first letting the skills guide the workflow.
4. **Do not skip required workflows.**

## Available skills

- `diagnose` — disciplined diagnosis loop for hard bugs
- `tdd` — test-driven development with red-green-refactor
- `grill-with-docs` — stress-test a plan against the domain model
- `improve-codebase-architecture` — find refactoring opportunities
- `prototype` — build throwaway prototypes
- `to-issues` — break a plan into independently-grabbable issues
- `to-prd` — turn conversation into a PRD
- `triage` — triage issues through a state machine

## Lifecycle mapping for bug fixes

DEBUG → `diagnose`
IMPLEMENT → `tdd`
VERIFY → re-run tests

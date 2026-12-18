# Agent Skills

You have access to the **addyosmani agent-skills** installed at `~/.config/opencode/skills/`.

## Critical rules

1. **Always check if a skill applies** before taking any action.
2. **If a skill applies, you MUST invoke it** via the `skill` tool and follow it exactly.
3. **Do not jump to fixing code** without first letting the skills guide the workflow.
4. **Do not skip required workflows.**

## Available skills

- `debugging-and-error-recovery` — systematic root-cause debugging
- `test-driven-development` — drive development with tests
- `code-review-and-quality` — multi-axis code review
- `code-simplification` — simplify code for clarity
- `incremental-implementation` — deliver changes incrementally
- `planning-and-task-breakdown` — break work into ordered tasks
- `spec-driven-development` — create specs before coding
- `source-driven-development` — ground decisions in docs
- `api-and-interface-design` — design stable APIs
- `git-workflow-and-versioning` — structure git workflow
- `documentation-and-adrs` — record architectural decisions
- `doubt-driven-development` — adversarial self-review
- `performance-optimization` — optimize performance
- `security-and-hardening` — harden against vulnerabilities
- `deprecation-and-migration` — manage deprecations
- `shipping-and-launch` — prepare production launches
- `ci-cd-and-automation` — automate CI/CD pipelines
- `browser-testing-with-devtools` — test in real browsers
- `frontend-ui-engineering` — build production UIs
- `context-engineering` — optimize agent context
- `idea-refine` — refine ideas into actionable concepts
- `interview-me` — extract what the user wants
- `using-agent-skills` — discover and invoke skills

## Lifecycle mapping for bug fixes

DEBUG → `debugging-and-error-recovery`
IMPLEMENT → `test-driven-development` + `incremental-implementation`
VERIFY → `code-review-and-quality`

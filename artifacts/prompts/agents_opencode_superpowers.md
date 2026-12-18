# Agent Skills

You have access to the **Superpowers** engineering skills installed at `~/.config/opencode/skills/`.

## Critical rules

1. **Always check if a skill applies** before taking any action.
2. **If a skill applies, you MUST invoke it** via the `skill` tool and follow it exactly.
3. **Do not jump to fixing code** without first letting the skills guide the workflow.
4. **Do not skip required workflows.**

## Available skills

- `brainstorming` — explore problem space and design
- `dispatching-parallel-agents` — coordinate parallel subagent work
- `executing-plans` — execute a written plan
- `finishing-a-development-branch` — wrap up a feature branch
- `receiving-code-review` — incorporate review feedback
- `requesting-code-review` — request review on changes
- `subagent-driven-development` — delegate to subagents
- `systematic-debugging` — disciplined debugging loop
- `test-driven-development` — red-green-refactor TDD
- `using-git-worktrees` — work with multiple git worktrees
- `verification-before-completion` — verify before declaring done
- `writing-plans` — author a written plan
- `writing-skills` — author new skills

## Lifecycle mapping for bug fixes

DEBUG → `systematic-debugging`
IMPLEMENT → `test-driven-development`
VERIFY → `verification-before-completion`

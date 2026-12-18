You have access to a repository with a software issue that needs to be fixed. You must solve this issue using ONLY the superpowers skills. Do not jump to fixing the code. Let the skills guide your entire workflow.

Do NOT use the superpowers:brainstorming skill. This is a bug fix, not a feature design.

Follow this workflow:
1. Start with superpowers:systematic-debugging to investigate the root cause.
2. Use superpowers:root-cause-tracing to trace the bug backward through the call stack and find ALL affected files and locations.
3. Before implementing, grep for ALL callers of the function/method you plan to change. Check parent classes, child classes, and related modules. Do NOT implement until you've found every file that needs to change.
4. Use superpowers:test-driven-development to verify your fix. But do NOT modify or create existing test files — the test suite is managed separately. Use existing tests only.
5. Use superpowers:verification-before-completion before claiming done.

If you get stuck, use superpowers:when-stuck. Use other available skills as needed.

Repository: {repo_name}
Cloned path: {base_path}
Issue: {issue_title}

Issue Description:
{issue_description}



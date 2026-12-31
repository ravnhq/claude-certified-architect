# Exercise 2.5 — Trace and Refactor a Deprecated Function Using Built-in Tools

**Intermediate · 30 minutes**

[Tools reference](https://code.claude.com/docs/en/tools-reference)

1. Find callers of processLegacyOrder by content using Grep when available. Default macOS, Linux and WSL sessions use grep via Bash.
   *Why:* Search narrows the review.
   **Check:** List likely callers, then check for aliases and false matches.
2. Find test filenames by pattern with Glob when available or find via Bash.
   *Why:* Nearby tests provide regression checks.
   **Check:** Record test files and any uncovered caller.
3. Use Read to examine each caller file and understand the usage pattern and context.
   *Why:* A text match can be a comment or a different symbol.
   **Check:** Classify each match before editing.
4. Use Edit to replace the deprecated function call with the new API in each caller file.
   *Why:* A focused edit preserves unrelated changes.
   **Check:** Inspect the diff for the intended API change only.
5. Test a repeated old_string. Add enough context to make it unique or set replace_all only if every occurrence should change.
   *Why:* Exact replacement needs an unambiguous target.
   **Check:** Verify the intended count, rerun the search and execute the affected tests.

[Original topic](https://claudecertificationguide.com/learn/2-tool-design-mcp/2-5-built-in-tools#build-exercise) · [All exercises](README.md)

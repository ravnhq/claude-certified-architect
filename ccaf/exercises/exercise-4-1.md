# Exercise 4.1 — Build an Explicit Criteria Code Review Prompt

**Intermediate · 45 minutes**

[Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) · [Agent evaluations](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

1. Write a system prompt with vague instructions (be conservative, only flag important issues) and test it against 5 code snippets containing known bugs, security issues, and style nitpicks.
   *Why:* A labeled test set establishes a baseline.
   **Check:** Record expected and actual findings for each snippet.
2. Rewrite the prompt with explicit categorical criteria: define exactly which issues to report (bugs, security vulnerabilities) and which to skip (style preferences, local patterns).
   *Why:* A rubric makes ambiguous boundaries testable.
   **Check:** The rubric distinguishes observable failures from preferences.
3. Add concrete code examples for each severity level — critical, major, minor — showing actual code patterns, not prose descriptions.
   *Why:* Examples anchor severity to impact.
   **Check:** A reader can explain the severity of each example with the rubric.
4. Compare false positive rates between the two versions on the same test set and document which approach produces more consistent classification.
   *Why:* Counting false alarms alone can reward a reviewer that flags nothing.
   **Check:** Record false positives over actual negatives and missed defects over actual positives. Mark missing denominators as unavailable.
5. Use 25% as a trial alert threshold for this fixture. Route noisy categories to review and test a refined rule on more examples.
   *Why:* A tiny sample cannot justify suppressing important findings.
   **Check:** Document counts, risk and the evidence needed before changing production policy.

[Original topic](https://claudecertificationguide.com/learn/4-prompt-engineering/4-1-system-prompts#build-exercise) · [All exercises](README.md)

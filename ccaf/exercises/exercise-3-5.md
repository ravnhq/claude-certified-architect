# Exercise 3.5 — Practice Iterative Refinement Techniques

**Beginner · 30 minutes**

[Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) · [Agent evaluations](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

1. Describe a code transformation in prose and run it three times, noting how interpretation varies across runs.
   *Why:* A baseline helps distinguish improvement from variation.
   **Check:** Compare three outputs with the same input and rubric.
2. Provide three to five varied examples and repeat the runs on unseen inputs.
   *Why:* Examples make edge cases concrete.
   **Check:** Record pass counts and remaining failure patterns.
3. Write a test suite for a function with happy path, edge cases, and error cases, then iterate by sharing test failures with Claude Code.
   *Why:* Failing assertions give precise feedback.
   **Check:** Tests reproduce the original defect and pass after the fix.
4. Use the interview pattern for a task outside your expertise — ask Claude to pose questions before implementing and note what considerations surface.
   *Why:* Clarifying a missing constraint can prevent rework.
   **Check:** Document the answers and how they affect the design.
5. Practice batching: give Claude three interdependent issues in one message and observe whether the fix is coherent across all three.
   *Why:* A shared cause can explain multiple symptoms.
   **Check:** Run a regression check for each symptom.

[Original topic](https://claudecertificationguide.com/learn/3-claude-code-config/3-5-iterative-refinement#build-exercise) · [All exercises](README.md)

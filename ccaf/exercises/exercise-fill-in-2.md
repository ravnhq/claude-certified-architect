# Exercise F2 — Isolate Verbose Discovery with an Explore Subagent

**Intermediate · 40 minutes**

[Claude Code subagents](https://code.claude.com/docs/en/sub-agents) · [Skills](https://code.claude.com/docs/en/skills)

1. Pick a verbose codebase discovery task, for example: "Trace every import chain that reaches the payments module." Estimate its raw output size before running it.
   *Why:* A large discovery task makes the context cost easier to measure.
   **Check:** Record a baseline estimate and expected file references.
2. Run the task inline in the main session and note the effect on the conversation.
   *Why:* The inline run establishes a comparison.
   **Check:** Capture /context before and after the task and record the answer’s accuracy.
3. Repeat in a fresh session using the built-in Explore subagent. Include key constraints in the prompt.
   *Why:* Explore starts without the parent transcript and project CLAUDE.md.
   **Check:** The parent receives a concise answer with paths. Check for missed dependencies.
4. Check the context budget difference between the two runs.
   *Why:* Delegation also consumes tokens in the worker.
   **Check:** Compare parent context growth and total cost separately, using the same task.
5. Create a discovery skill with context: fork and agent: Explore.
   *Why:* A concrete task makes the workflow reusable.
   **Check:** The skill specifies scope, required evidence and maximum summary length.

[Original topic](https://ravnhq.github.io/claude-certified-architect/guides/en.html) · [All exercises](README.md)

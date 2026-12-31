# Exercise 5.4 — Build a Context-Resilient Codebase Explorer

**Advanced · 60 minutes**

[Context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) · [Agent SDK subagents](https://code.claude.com/docs/en/agent-sdk/subagents)

1. Create a coordinator agent that delegates specific codebase exploration tasks to subagents (e.g., find test files, trace dependency chains, identify external integrations).
   *Why:* Focused discovery keeps long traces out of the coordinator’s context.
   **Check:** Each specialist returns a concise summary with paths and symbols.
2. Give each agent its own scratchpad in an isolated test directory.
   *Why:* Separate files prevent concurrent writes from clobbering findings.
   **Check:** Each record includes a revision, file path, symbol and unresolved question.
3. Build summary injection logic: after Phase 1 exploration, summarise findings and inject the summary into Phase 2 subagent prompts.
   *Why:* A fresh specialist needs an explicit handoff.
   **Check:** The second phase can locate evidence without repeating the first phase.
4. Implement crash recovery: each agent exports structured state (explored paths, key findings, next steps) to a manifest file that the coordinator loads on resume.
   *Why:* Recovery needs a record of which work completed.
   **Check:** After a simulated interruption, restore finished tasks and recheck stale files before continuing.
5. Test context degradation by running an extended exploration session across multiple modules and verify that scratchpad files preserve specific class names and file paths that would otherwise degrade to generic descriptions.
   *Why:* A long run can obscure details that appeared early.
   **Check:** Compare recovered names and paths with the source. Report any mismatches.

[Original topic](https://claudecertificationguide.com/learn/5-context-management/5-4-codebase-exploration#build-exercise) · [All exercises](README.md)

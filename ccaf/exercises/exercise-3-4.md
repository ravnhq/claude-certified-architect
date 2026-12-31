# Exercise 3.4 — Practice Plan Mode vs Direct Execution Decision-Making

**Intermediate · 45 minutes**

[Commands](https://code.claude.com/docs/en/commands) · [Claude Code subagents](https://code.claude.com/docs/en/sub-agents)

1. Identify a complex multi-file task in a codebase (refactoring, migration, or restructuring) and use plan mode to explore dependencies and design an approach.
   *Why:* Planning surfaces hidden dependencies before edits.
   **Check:** The plan names affected files, constraints, checks and unresolved choices.
2. Identify a simple single-file bug and use direct execution to fix it — observe the efficiency gain over planning.
   *Why:* A narrow change with a known test needs little exploration.
   **Check:** Record time and verify the fix with a regression test.
3. Use the hybrid approach: plan mode to design a migration strategy for a library change across multiple files, then switch to direct execution to implement the plan.
   *Why:* Implementation should follow the agreed plan.
   **Check:** Review the diff and test result against the plan.
4. Use the Explore subagent for a verbose codebase discovery task and observe how it keeps the main conversation context clean.
   *Why:* Explore can work in a separate read-only context.
   **Check:** Record a summary with file references and compare context usage.
5. Create a written decision framework: list your criteria for choosing plan mode vs direct execution, with examples for each.
   *Why:* Scope and uncertainty matter more than file count.
   **Check:** Include one ambiguous single-file change and one mechanical multi-file change.

[Original topic](https://claudecertificationguide.com/learn/3-claude-code-config/3-4-plan-mode-execution#build-exercise) · [All exercises](README.md)

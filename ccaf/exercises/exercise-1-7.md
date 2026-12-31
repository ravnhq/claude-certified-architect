# Exercise 1.7 — Implement Session Management Strategies

**Intermediate · 45 minutes**

[CLI reference](https://code.claude.com/docs/en/cli-reference) · [Context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)

1. Create a Claude Code session that analyses a 10-file codebase and name it with --name for later resumption.
   *Why:* Names help locate the intended conversation.
   **Check:** Start claude --name lab-review and record the session ID and baseline revision.
2. Record the key findings from the initial analysis as a structured summary (file names, issues found, recommendations).
   *Why:* A compact handoff supports a fresh investigation.
   **Check:** The summary links each finding to a file and revision.
3. Modify 3 files in the codebase to fix some of the identified issues.
   *Why:* Earlier tool results may no longer describe the files.
   **Check:** Keep a diff showing which findings should change.
4. Resume with claude --resume lab-review. Ask the agent to verify the previous findings against the current files.
   *Why:* Resuming preserves conversation history, which may be stale.
   **Check:** Record whether the agent rereads changed files and corrects outdated claims.
5. Start a fresh session with the structured summary injected into the initial prompt, specifying the 3 changed files for targeted re-analysis.
   *Why:* Starting fresh removes irrelevant history but still requires checking the summary.
   **Check:** The new session checks the changed files before recommending action.
6. Compare both approaches against the diff.
   *Why:* A fresh start is most useful when old context is misleading or expensive to refresh.
   **Check:** Record incorrect findings, repeated reads and time for each approach.

[Original topic](https://claudecertificationguide.com/learn/1-agentic-architecture/1-7-session-state-resumption#build-exercise) · [All exercises](README.md)

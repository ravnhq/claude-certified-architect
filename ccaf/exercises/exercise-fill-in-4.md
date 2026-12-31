# Exercise F4 — Use /compact and /memory Without Losing Critical Facts

**Beginner · 30 minutes**

[Commands](https://code.claude.com/docs/en/commands) · [Memory and rules](https://code.claude.com/docs/en/memory) · [Context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)

1. Run a multi-turn investigation with synthetic order numbers, amounts, dates and line references. Check /context.
   *Why:* Compaction can lose precise values.
   **Check:** Record a separate answer key and measure context use.
2. Save essential case facts in an authorized, case-scoped store outside the conversation.
   *Why:* A project-wide CLAUDE.md can expose unrelated case data to later sessions.
   **Check:** A lookup by case ID returns the correct source, revision and values. No case facts enter shared instructions.
3. Run /compact and reload the stored facts before asking for exact values.
   *Why:* A summary is a convenience. Source records remain authoritative.
   **Check:** Compare answers against the key, including a control run with no reload. Record any differences.
4. Use /memory to edit a project file and save a general testing convention.
   *Why:* Stable team conventions belong in shared project instructions.
   **Check:** Verify the convention in a fresh session with /context all and confirm no transactional facts were saved.
5. Write a short compaction checklist.
   *Why:* Resuming safely requires both storage and retrieval.
   **Check:** Before compaction, persist and verify essential facts. Afterwards, reload the correct case and recheck anything time-sensitive.

[Original topic](https://ravnhq.github.io/claude-certified-architect/guides/en.html) · [All exercises](README.md)

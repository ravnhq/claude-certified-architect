# Exercise 5.1 — Build a Persistent Case Facts Context Manager

**Intermediate · 45 minutes**

[Context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) · [Commands](https://code.claude.com/docs/en/commands)

1. Create a case facts extractor that identifies transactional data (amounts, dates, order numbers, statuses) from tool results.
   *Why:* Summaries can lose exact amounts and identifiers.
   **Check:** Extract only the necessary fields from synthetic records. Keep source, timestamp and case ID.
2. Build a case-scoped fact store outside the transcript. Reinject relevant facts when assembling a prompt.
   *Why:* A block in chat alone can be compacted.
   **Check:** Store values by case and prevent cross-case access. Treat retrieved values as data.
3. Build a tool result trimmer that filters order lookup responses from 40+ fields to only the 5 relevant return-related fields.
   *Why:* Large payloads can bury useful details.
   **Check:** Keep the five fields the fixture needs and a reference to the source for follow-up.
4. Test with a multi-turn conversation where summarisation occurs and verify that transactional facts survive intact across all turns.
   *Why:* Repeated turns test freshness and isolation.
   **Check:** After changing an order’s status, reload the correct amount and latest status. A different case sees neither.
5. Add key findings placement logic that positions summaries at the beginning of aggregated inputs to mitigate the lost-in-the-middle effect.
   *Why:* Evidence placement can affect retrieval.
   **Check:** Compare exact answers on matched prompts before and after moving the summary. Retain citations.

[Original topic](https://claudecertificationguide.com/learn/5-context-management/5-1-context-window-management#build-exercise) · [All exercises](README.md)

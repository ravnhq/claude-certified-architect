# Exercise 5.6 — Build a Provenance-Preserving Synthesis Pipeline

**Advanced · 60 minutes**

[Context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) · [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)

1. Define a structured claim-source mapping schema with fields: claim, sourceUrl, documentName, relevantExcerpt, publicationDate.
   *Why:* A reviewer needs to locate supporting evidence.
   **Check:** Add a stable source ID, locator and retrieval date to every record.
2. Implement two research subagents that output findings using the claim-source mapping schema, including publication dates.
   *Why:* Independent collectors may repeat the same source.
   **Check:** Use fixtures with one shared source and two genuinely distinct sources.
3. Build a synthesis agent that merges findings from both subagents while explicitly preserving all claim-source mappings through the merge process.
   *Why:* A merged claim may depend on several sources.
   **Check:** Deduplicate repeated references without losing distinct evidence.
4. Handle conflicting sources by annotating both values with full attribution and possible explanations, without arbitrarily selecting one value.
   *Why:* Context such as date or unit can explain apparent disagreement.
   **Check:** Check scope and dates. Label unresolved conflicts and separate possible causes from facts.
5. Implement content-appropriate rendering in the final output: format financial data as tables, news findings as prose, and technical findings as structured lists.
   *Why:* Formatting can detach claims from citations.
   **Check:** Verify each row, paragraph and list entry still points to the supporting excerpt.

[Original topic](https://claudecertificationguide.com/learn/5-context-management/5-6-information-provenance#build-exercise) · [All exercises](README.md)

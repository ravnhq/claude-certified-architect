# Exercise 1.2 — Build a Hub-and-Spoke Research Coordinator

**Intermediate · 60 minutes**

[Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) · [Agent SDK subagents](https://code.claude.com/docs/en/agent-sdk/subagents)

1. Build a coordinator that accepts a research question and an explicit coverage checklist.
   *Why:* Coverage requires a reference.
   **Check:** Record the topic, required sections and criterion for adequate support.
2. Split a renewable energy survey into distinct research tasks.
   *Why:* Broad requests can hide omissions.
   **Check:** The plan covers solar, wind, geothermal, tidal, biomass and hydropower with one owner per topic.
3. Delegate search and document analysis to two named specialists.
   *Why:* Ordinary subagents start without the parent transcript. A fork can inherit it.
   **Check:** Each prompt carries the goal, assigned sources, scope and prior findings it needs.
4. Aggregate results from both subagents and evaluate coverage completeness.
   *Why:* A checklist catches gaps in a fluent summary.
   **Check:** Each topic has a source, a partial result or a missing-evidence marker.
5. Retry only uncovered topics with a tighter query and a round limit.
   *Why:* Repeating every task raises cost and duplicates evidence.
   **Check:** An incomplete first pass triggers one targeted follow-up. The coordinator stops at the configured limit.
6. Withhold the hydropower fixture and run the survey again.
   *Why:* A failed search should leave an honest gap.
   **Check:** The report covers five technologies and labels hydropower as missing. Restoring the fixture removes that gap.

[Original topic](https://claudecertificationguide.com/learn/1-agentic-architecture/1-2-orchestration-patterns#build-exercise) · [All exercises](README.md)

# Exercise 1.3 — Implement Context Passing with Structured Metadata

**Intermediate · 50 minutes**

[Agent SDK subagents](https://code.claude.com/docs/en/agent-sdk/subagents) · [SDK permissions](https://code.claude.com/docs/en/agent-sdk/permissions)

1. Configure a TypeScript Agent SDK coordinator with named agents and the Agent tool. If you restrict the tool set, include Agent.
   *Why:* The exam guide uses Task. Current SDK examples use Agent. An allowedTools entry preapproves a call and does not define the available tool set.
   **Check:** Inspect an Agent invocation in the trace. Check tool availability and permissions separately if delegation fails.
2. Define two subagents: a web search agent that returns results with source URLs and titles, and a document analysis agent that returns analysis with page references.
   *Why:* A description tells the coordinator when to delegate. The tools field limits each specialist’s capabilities.
   **Check:** Each AgentDefinition has description, prompt and tools, with lookups confined to the searcher and file reading to the analyst.
3. Design a structured output format that separates content from metadata: each finding includes claim, source_url, document_name, page_number, and confidence.
   *Why:* A factual claim needs evidence a reviewer can locate.
   **Check:** A finding contains the claim, origin and locator, with null for inapplicable fields such as a page number on a web page.
4. Pass both sets of findings to a synthesis agent with source metadata intact.
   *Why:* A summary without locators makes verification difficult.
   **Check:** Inspect the actual delegation prompt for each claim and its origin.
5. Check each statement against its source document or URL.
   *Why:* A citation can be present and still fail to support a claim.
   **Check:** Flag one deliberately mismatched claim and retain the other attributions.
6. Ask the coordinator to delegate independent research tasks together, then wait for both before synthesis.
   *Why:* Only independent work can safely overlap.
   **Check:** Record invocation and completion times. If the calls run sequentially, check for a dependency and compare latency.

[Original topic](https://claudecertificationguide.com/learn/1-agentic-architecture/1-3-subagent-invocation-context#build-exercise) · [All exercises](README.md)

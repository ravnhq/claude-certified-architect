# Exercise 2.3 — Configure Tool Distribution Across a Multi-Agent System

**Intermediate · 45 minutes**

[Agent SDK subagents](https://code.claude.com/docs/en/agent-sdk/subagents) · [Tool definitions](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools) · [Strict tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use) · [Parallel tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use)

1. Assign only the necessary tools to search, analysis and synthesis agents.
   *Why:* A fixed tool count says little about privilege.
   **Check:** For each role, list necessary actions and a disallowed action you can test.
2. Add a scoped verify_fact tool to the synthesis agent that handles simple lookups directly.
   *Why:* A narrowly scoped lookup can avoid a round trip.
   **Check:** The synthesizer can check a known record but cannot run arbitrary searches.
3. In a compatible Messages API request, require extract_metadata by name and disable parallel calls for that turn.
   *Why:* Tool selection guides generation. Application control flow enforces order.
   **Check:** The next step runs only after a successful extraction passes validation. Refusal and truncation leave it blocked.
4. Replace a generic fetch_url tool with a constrained load_document that validates document URLs only.
   *Why:* A narrower interface reduces unnecessary access.
   **Check:** Use approved document IDs and reject unknown IDs before making requests.
5. Test with a query that requires all three agents and verify that no cross-role tool misuse occurs.
   *Why:* A trace confirms the intended separation.
   **Check:** Each agent stays within its tools. A direct attempt to cross roles fails.

[Original topic](https://claudecertificationguide.com/learn/2-tool-design-mcp/2-3-tool-distribution-choice#build-exercise) · [All exercises](README.md)

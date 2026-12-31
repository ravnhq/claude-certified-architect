# Exercise 2.1 — Test Tool Descriptions Against Routing Errors

**Beginner · 30 minutes**

[Tool definitions](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools) · [Agent evaluations](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

1. Create two MCP tools with intentionally ambiguous descriptions (e.g. get_customer: Retrieves customer information and lookup_order: Retrieves order details).
   *Why:* Similar labels create a useful baseline.
   **Check:** Both tools accept realistic fixture inputs and log selection without external effects.
2. Test with 10 queries covering different user intents and log which tool the model selects for each.
   *Why:* Selection accuracy needs a reference answer.
   **Check:** Record expected and actual choices, including queries where clarification is appropriate.
3. Rewrite both descriptions to include: purpose, expected inputs with formats, example queries, edge cases, and explicit boundaries against the other tool.
   *Why:* A model needs to know when each tool applies.
   **Check:** Each description explains purpose, inputs, outputs, boundaries and a counterexample.
4. Re-run the same 10 queries and compare selection accuracy before and after.
   *Why:* Holding the query set fixed isolates the change.
   **Check:** Compare the number of routing errors, then test additional unseen prompts.
5. Review your system prompt for keyword-sensitive instructions that could override the improved descriptions.
   *Why:* Conflicting instructions can distort selection.
   **Check:** Remove any unrelated trigger and retest the cases that still fail.

[Original topic](https://claudecertificationguide.com/learn/2-tool-design-mcp/2-1-tool-schema-design#build-exercise) · [All exercises](README.md)

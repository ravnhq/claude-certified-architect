# Exercise 2.2 — Build Structured Error Responses for All Four Categories

**Intermediate · 45 minutes**

[MCP tool results](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) · [Stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons)

1. Create an MCP tool that queries a mock customer database with simulated failure modes.
   *Why:* A controlled fixture allows deterministic failures.
   **Check:** One query succeeds, one returns no rows and others exercise each error category.
2. Implement four error response types: transient (simulated timeout), validation (invalid input format), business (refund exceeds policy limit), and permission (access denied).
   *Why:* The application chooses these four categories.
   **Check:** Tool execution failures carry isError set to true in MCP. Invalid protocol requests follow the protocol error path.
3. Include structured metadata in each error: errorCategory, isRetryable boolean, and a human-readable description.
   *Why:* Custom metadata belongs in the result content.
   **Check:** Use structuredContent plus a text representation. Translate MCP errors to is_error when constructing Messages API tool_result blocks.
4. Implement a valid empty result response (isError: false, resultCount: 0) clearly distinguished from an access failure.
   *Why:* No records and unavailable records have different meanings.
   **Check:** An empty collection carries no error and the query is recorded as successful.
5. Route each result through a recovery policy.
   *Why:* Access failures require an authorized path.
   **Check:** Bound retries for safe transient calls, fix invalid inputs, refer policy exceptions and use an approved sign-in flow for permission failures. Keep credentials out of chat.

[Original topic](https://claudecertificationguide.com/learn/2-tool-design-mcp/2-2-structured-error-responses#build-exercise) · [All exercises](README.md)

# Exercise 1.5 — Implement Agent SDK Hooks for Normalisation and Policy Enforcement

**Advanced · 60 minutes**

[Hooks](https://code.claude.com/docs/en/hooks)

1. Create an agent with three MCP tools that return data in different formats: Tool A returns Unix timestamps and numeric status codes, Tool B returns ISO 8601 dates and string statuses, Tool C returns DD/MM/YYYY dates and single-character status codes.
   *Why:* Mock formats expose ambiguous conversions.
   **Check:** Use a known timestamp, timezone and code dictionary for each fixture.
2. Normalise successful tool results in PostToolUse using hookSpecificOutput.updatedToolOutput with the original result shape.
   *Why:* Current hooks support updatedToolOutput for built-in and MCP tools. The older updatedMCPToolOutput field is MCP-specific.
   **Check:** The replacement preserves the result envelope and translates known dates and status codes. Failures remain identifiable.
3. Verify the model receives consistent data by testing with queries that require results from all three tools.
   *Why:* Testing the callback alone misses delivery problems.
   **Check:** Check the tool results visible to Claude. Unknown status codes remain explicit, with no invented translation.
4. Block a mock refund above $500 with PreToolUse and return a human-review reason.
   *Why:* PostToolUse runs after execution. The handler must also enforce the limit if the hook fails.
   **Check:** The hook returns permissionDecision set to deny. A $501 fixture produces no execution, and the boundary case of $500 proceeds if otherwise eligible.
5. Require a passing mock compliance check for the same transfer before transfer_funds.
   *Why:* A check for another account or transaction cannot authorize this transfer.
   **Check:** PreToolUse rejects missing or unrelated checks. The underlying handler independently validates the transfer.
6. Test both hooks by attempting to trigger the blocked operations and verify they are prevented before execution.
   *Why:* A refusal in prose alone does not establish enforcement.
   **Check:** An execution counter stays at zero for blocked actions. A valid fixture executes once.

[Original topic](https://claudecertificationguide.com/learn/1-agentic-architecture/1-5-agent-sdk-hooks#build-exercise) · [All exercises](README.md)

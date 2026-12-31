# Exercise 5.3 — Build a Structured Error Propagation System

**Advanced · 50 minutes**

[Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) · [MCP tool results](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)

1. Define an application error record with category, action, sanitized parameters, partial results and recovery options.
   *Why:* The coordinator needs enough context to decide what to do.
   **Check:** The record omits credentials and separates evidence from suggested actions.
2. Distinguish timeouts, authorization failures and valid empty results.
   *Why:* A failed request cannot establish that records are absent.
   **Check:** Simulate each path and confirm only the successful query reports no matches.
3. For an idempotent lookup, allow up to three retries with exponential backoff and jitter.
   *Why:* Bounded retries can recover transient failures without looping forever.
   **Check:** A temporary failure recovers locally. A permanent error stops immediately.
4. Create a coordinator that receives structured errors and decides between retry with modified query, alternative approach, or proceed with partial results.
   *Why:* The coordinator can change strategy when a subagent is blocked.
   **Check:** Replay each outcome and log the chosen fallback with any missing coverage.
5. Add coverage annotations to synthesis output noting which findings are well-supported versus which topic areas have gaps due to unavailable sources.
   *Why:* Partial evidence should remain visible.
   **Check:** Each unsupported topic includes the limitation and a possible next step.

[Original topic](https://claudecertificationguide.com/learn/5-context-management/5-3-error-propagation#build-exercise) · [All exercises](README.md)

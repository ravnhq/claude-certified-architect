# Exercise 1.4 — Build a Prerequisite Gate for Financial Operations

**Advanced · 60 minutes**

[Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) · [Hooks](https://code.claude.com/docs/en/hooks)

1. Implement mock get_customer, lookup_order and process_refund tools with synthetic records.
   *Why:* A lookup alone is insufficient proof of identity.
   **Check:** The fixture separates an authenticated customer ID, verification status, order owner and refundable balance.
2. Check verified customer, order ownership and refund amount in the handler before changing any state.
   *Why:* A session-wide boolean could accidentally authorize a second customer’s order.
   **Check:** Reject an absent verification, a mismatched ID, a different owner and amounts outside the refundable balance.
3. Test the mock handler directly and through the agent.
   *Why:* Relying on the model to attempt an invalid operation makes a fragile test.
   **Check:** Rejected calls leave the balance unchanged. Replaying a valid call with the same operation ID cannot issue a second refund.
4. Prepare a handoff with customer reference, summary, supporting evidence, amount and next action.
   *Why:* A reviewer may lack the chat transcript.
   **Check:** Unknown causes are labeled unknown and the handoff contains only necessary synthetic fields.
5. Try a return, a billing dispute and an account update in one request.
   *Why:* Partial completion is easy to miss.
   **Check:** The handoff lists a status and owner for every outstanding concern.

[Original topic](https://claudecertificationguide.com/learn/1-agentic-architecture/1-4-workflow-enforcement-handoff#build-exercise) · [All exercises](README.md)

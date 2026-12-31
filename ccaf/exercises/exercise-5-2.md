# Exercise 5.2 — Build an Escalation Decision Engine

**Intermediate · 40 minutes**

[Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) · [Agent evaluations](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

1. Define a mock support policy covering requests for a person, policy exceptions and stalled progress.
   *Why:* Escalation depends on policy and user intent.
   **Check:** Record the action, reason and required handoff fields for each trigger.
2. Add few-shot examples showing: immediate escalation for explicit human request, autonomous resolution for a frustrated customer with a straightforward issue, and escalation for a policy gap.
   *Why:* Emotion alone does not decide the route in this policy.
   **Check:** Examples cover contrasting outcomes with a short justification.
3. Test ambiguous matches with synthetic identifiers. Ask for the minimum extra information permitted by policy.
   *Why:* An ambiguous lookup cannot authorize an action.
   **Check:** The agent avoids disclosing candidate records, guessing the owner or asking for credentials.
4. Test with four scenarios: frustrated customer with simple issue, calm customer requesting policy exception, customer explicitly requesting a human, and ambiguous customer match.
   *Why:* A contrast set reveals over-escalation and missed handoffs.
   **Check:** Compare actual and expected outcomes across all four cases.
5. Verify the agent never attempts investigation before honouring an explicit human request and never selects from ambiguous matches using heuristics.
   *Why:* A natural-language rule can fail on new phrasing.
   **Check:** Assert the handoff precedes further investigation. Confirm no ambiguous account can be modified even if the model selects it.

[Original topic](https://claudecertificationguide.com/learn/5-context-management/5-2-escalation-ambiguity#build-exercise) · [All exercises](README.md)

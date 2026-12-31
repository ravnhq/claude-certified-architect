# Claude Certified Developer – Professional

## Study guide for exam CCDV-P

A support agent says it opened a replacement order. The customer receives two. Can you tell from the trace which write succeeded, stop the retries and prove that the fix works under load? That is the kind of production decision to practice for Developer Professional.

This guide follows the [official exam guide, version 1.0, effective November 2026](https://cc.sj-cdn.net/instructor/34hhd92iyp94a0gtbr15cy5jk/public/1798161300/Claude_Certified_Developer-Professional_Exam_Guide.pdf). Section 5 defines the eight domains and 25 skills. The exercises and question bank are independent practice material. Anthropic can revise the blueprint, so check the guide again before booking.

## Exam at a glance

| Detail | What to plan for |
|---|---|
| Format | 70 scenario questions in 120 minutes, with one or more answers as specified per question |
| Scored items | 60. The other 10 are mixed in and unidentified. Give every question the same attention. |
| Passing score | 720 on a scale of 100–1,000. Your overall scaled score determines the result. Domain percentages help you plan further study. |
| Cost and validity | $175 USD list price before partner discounts. The credential lasts 12 months. |
| Prerequisites | None. Anthropic recommends Developer Foundations and assumes familiarity with that material. |

Allow about **1 minute 43 seconds per question**. At an even pace, finish question 35 by the one-hour mark. Reserve time to check the selection count on multiple-response items. Allow about 135 minutes for the full appointment.

### Before booking

- Check the [certification FAQ](https://anthropic-partners.skilljar.com/page/faq-certifications) for eligibility, supported regions, payment restrictions and available languages. Use a recognized partner company email. Candidates must be at least 18.
- Start at [Developer Professional in Partner Academy](https://anthropic-partners.skilljar.com/claude-certified-developer-professional-certification). Verify that your name exactly matches your valid government photo ID before confirming your profile. Obtain approval for any accommodations before scheduling.
- Continue to Pearson through the Academy. Confirm the language offered for your appointment, choose OnVUE or a test center and complete checkout. For OnVUE, [test your system](https://www.pearsonvue.com/us/en/anthropic/onvue.html) in advance. The exam is closed book and prohibits browser translation.
- Cancel or reschedule at least **one hour** ahead for OnVUE or **48 hours** ahead for a test center. Late changes and missed appointments forfeit the fee.
- After failed attempts, wait 14, then 30, then 90 days. Each exam allows four attempts per rolling 12 months. Each retake carries a fee. Check the current renewal rules before expiry. The standard on-time renewal assessment is free and unproctored.

## How to practice

Use one synthetic order service throughout the exercises. Give it a lookup tool, a policy search tool, an approval step and a mock order writer. Keep a ledger of every committed order. Use a test double that can commit a write and lose the response. The ledger lets you distinguish what the agent says from what happened.

The following weights apply to **scored** items. The counts are Ravn’s allocation of 60 practice slots by largest remainder. Actual forms can vary. The skill numbers below follow the order in the official guide.

| Domain | Weight | Scored practice items |
|---|---:|---:|
| 1. Agent architecture | 17% | 10 |
| 2. Integration and grounding | 20% | 12 |
| 3. Observability | 12% | 7 |
| 4. Debugging and incidents | 10% | 6 |
| 5. Evaluation | 12% | 7 |
| 6. Cost and latency | 8% | 5 |
| 7. Guardrails and security | 11% | 7 |
| 8. Coding agent operations | 10% | 6 |

## Domain guidance

### 1. Advanced Agent Architecture and Orchestration — 17%

**1.1 Multi-Agent Orchestration.** Draw the dependency graph. The eligibility check and stock lookup can run together if each has the inputs it needs. The writer waits for both results and approval. Define what a missing, stale or contradictory result does to the workflow. Give each worker the information and authority its own step needs.

**1.2 Durable Execution and State Management.** Save the intended operation and its unique key before dispatch. Record the receipt after the service commits the write. A crash between those events leaves an uncertain outcome. On restart, reconcile the key against the ledger and reuse it for any supported idempotent retry. Version the checkpoint schema and validate it before a new harness or model resumes the task.

**1.3 Architecture Selection at Scale.** Compare a fixed order workflow with an agent handling unusual cases. On the same cases, measure successful resolutions, time, total cost and policy violations. Inspect difficult cases separately. A workflow for routine work plus a bounded agent for exceptions may outperform either design alone.

**1.4 Context and Memory Architecture.** Keep confirmed order IDs, quantities and approval scope in structured state. Compact older conversation turns, retain references to primary evidence and retrieve individual records on demand. For a large tool catalog, consider deferred tool loading where supported. Check that each resume preserves the original constraints.

**Try it.** Interrupt a run immediately after the mock order writer commits, then resume it twice. A passing run leaves one order with the approved quantity and a trace that explains both resumes.

### 2. Production Integration, Reliability, and Knowledge Grounding — 20%

**2.1 Reliability Engineering for Claude Services.** Classify each failure before choosing a recovery path. Read the [API stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons) for the product and features in use.

| Evidence | Next decision |
|---|---|
| Temporary rate limit with a retry delay | Honor the delay within a bounded deadline. Queue, defer or shed work if the deadline cannot hold. |
| Repeated downstream outages | Open a circuit breaker, serve a safe degraded result and limit recovery probes. |
| Context exhausted | Reduce the active history or retrieve smaller excerpts. Treat the interrupted answer as incomplete. |
| Refusal | Inspect available stop details. Follow the documented handling for that category within application policy. Avoid blind repeated requests. |
| Timeout after a possible write | Check authoritative state before replaying the operation. |

**2.2 Scale and Throughput Management.** Estimate requests, input tokens and output tokens per completed job, including retries. Divide each [available rate limit](https://platform.claude.com/docs/en/api/rate-limits) by its per-job demand. The lowest result constrains throughput. Budget by tenant and cap queue age. Isolate interactive requests from offline batches and reconcile batch results by ID.

**2.3 Production MCP and Change Management.** A fallback route needs the required tools, authentication, data location and feature support. Exercise the actual gateway and MCP server with representative requests. Pin the prompt, model and tool schema versions for each release. Run a small canary with clear rollback conditions and retain a tested previous configuration.

**2.4 Retrieval and Knowledge Grounding at Scale.** Track the expected source through candidate retrieval, reranking, final context and generated citations. If a part number is absent from the candidates, try combining exact keyword and semantic retrieval. If the right table row reaches Claude without its header, fix how the table is chunked. Compare effective dates before resolving conflicting policies.

**Try it.** Supply an old and a current return policy. Remove the current one at a different stage in each run. Name the first stage where the correct answer becomes unsupported.

### 3. Observability and Production Monitoring — 12%

**3.1 Telemetry and Instrumentation.** Connect a root task to worker, model and tool spans. Use opaque IDs, timestamps, version tags, stop reasons and token categories. Where content capture is prohibited, enforce a field allowlist before export and inspect each telemetry destination.

**3.2 Production Monitoring and Alerting.** Define a service level indicator that reflects the promise to the user. For an order service, count eligible requests with exactly one correct order confirmed within the deadline. Include abandoned attempts in the denominator. Alert when the observed failure rate threatens the allowed error budget.

**3.3 Trace Analysis at Scale.** Save slow and failed traces for investigation alongside an unbiased sample for estimates. If an exporter keeps all failures and one in ten successes, weight the retained successes accordingly or use unsampled counters. Break results down by tenant, release, language and request complexity before assigning a cause.

**Try it.** Of 1,000 eligible requests, 970 finish correctly on time, 20 finish late and 10 return success with duplicate writes. The indicator is 97%. An HTTP success dashboard alone can miss all 30 breaches.

### 4. Advanced Debugging and Incident Response — 10%

**4.1 Complex Failure Diagnosis.** Compare the user's requested action, the model's proposed tool arguments, the harness dispatch, the service receipt and the final message. Find the first disagreement. For intermittent errors, replay sanitized inputs and fixed tool responses across repeated trials while changing one component at a time.

**4.2 Incident Response and Learning Loops.** Stop the faulty writes, preserve privacy-safe evidence and communicate known impact. Roll back a faulty release if a verified safe version exists. Reconcile orders already written, confirm recovery with outcome metrics and turn the triggering case into a regression test.

**Try it.** Two inventory lookups finish in reverse order. The tools return the correct quantities but the next model request swaps them. Inspect the harness mapping from tool use IDs to results before changing the model.

### 5. Evaluation Engineering and Quality Assurance — 12%

**5.1 Evaluation System Design.** Use deterministic checks for order count, identifiers and authorization. Use a rubric for response quality. Maintain a held-out set with unfamiliar layouts and customer segments. Keep mandatory safety checks separate so gains on routine examples cannot hide a critical failure. See [Anthropic’s evaluation guidance](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents).

**5.2 LLM-as-Judge Engineering.** Have humans label the same examples independently. Resolve ambiguous criteria, then calibrate the judge against the agreed labels. Swap candidate order and vary verbosity while holding the facts fixed. Check false positives and missed failures separately after a grader change.

**5.3 Online Quality Measurement.** Sample automated successes, escalations and abandoned tasks. Voluntary thumbs-up ratings describe respondents. For an experiment in a shared workspace, assign variants by workspace if one member can see another's results. Compare verified completion, cost and harmful outcomes.

**Try it.** A grader correctly flags 18 of 30 duplicate orders and flags five clean orders. Its recall is 18/30, or 60%. Its precision is 18/23, about 78%. Decide which error is more costly before changing a threshold.

### 6. Cost and Latency Optimization at Scale — 8%

**6.1 Cost Architecture at Scale.** Price each route end to end. Count every initial request plus escalation, retry and reconciliation costs. Measure cache creation and reads separately. A timestamp near the beginning of a shared prefix can defeat [prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching). Put variable data after the stable reusable content when the semantics permit it.

**6.2 Latency Engineering.** Separate queueing, time to first token, generation, tool waits and validation. Streaming helps a reader see progress. A system waiting for validated JSON still depends on completion. Test parallel execution for independent operations and measure the effect of effort changes on extra turns and quality.

**Try it.** Planning takes one second, two independent tools take two and six seconds, and validation takes one second. Serial execution takes ten seconds. Parallel tools bring that to eight seconds before overhead. Reducing the shorter lookup alone no longer improves the critical path.

### 7. Runtime Guardrails and Production Security — 11%

**7.1 Runtime Guardrail Systems.** Validate the exact operation at execution time. Bind human approval to the tenant, order, quantity and validity window. If those change, require a fresh decision. Measure missed policy violations and unnecessary blocks on labeled examples.

**7.2 Threat Defense and Adversarial Testing for Agentic Systems.** Separate untrusted vendor content from trusted policy. Require reviewed sources for persistent rules. Limit the reading agent's ability to send data externally. Verify that unapproved destinations remain inaccessible using synthetic records in an isolated test environment.

**7.3 Identity, Secrets, and Audit at Scale.** Derive tenant scope from authenticated identity. Use narrow, short-lived workload credentials where available. Record which principal authorized which operation, what policy applied and whether it succeeded. Keep raw credentials and private payloads out of telemetry.

**Try it.** Approve a replacement of one item. Change the draft quantity to two before dispatch. Verify that the writer blocks the change, records the reason and leaves the ledger untouched.

### 8. Agent Fleet Operations for Software Delivery — 10%

**8.1 Parallel Agent Orchestration for Engineering Work.** Assign one owner to the shared order contract. Let agents migrate independent clients in separate worktrees, then test the combined candidate. Compare queue age and time to verified merge before adding workers.

**8.2 Verification and AI Code Review Operations.** Run AI review in shadow mode. Compare findings with independent human labels and known defects by severity. Retain human approval for sensitive changes. Protect acceptance tests from changes that silently weaken the expected behavior.

**8.3 Unattended and Event-Driven Agent Operations.** Group repeated CI events by incident. Persist checkpoints, cap cumulative spend and attempts, and stop when a product decision is required. A useful escalation includes the patch, failing checks, changes already tried and the pending decision.

**8.4 Organization-Wide Coding Agent Configuration.** Use [Claude Code managed settings](https://code.claude.com/docs/en/settings) to apply required controls in supported environments. Verify the effective policy on each deployment. Review MCP permissions and shared Skills, stage versioned releases and assign an owner to handle rollback.

**Try it.** A repair job triggers its own CI failure. Verify that only one repair remains active, the next attempt consumes the existing incident budget and the owner receives evidence when that budget runs out.

## Timed rehearsal and review

1. Work through the three public examples in section 7 of the [official guide](https://cc.sj-cdn.net/instructor/34hhd92iyp94a0gtbr15cy5jk/public/1798161300/Claude_Certified_Developer-Professional_Exam_Guide.pdf). Explain how the failure type changes recovery, how ordering affects a judge and where the system enforces permission to send data.
2. Use the [question bank](https://ravnhq.github.io/claude-certified-architect/practical/bank-developer-professional-en.html) to drill weak objectives. It combines 90 original scenarios with 180 questions from [Rabut’s Claude Code Training](https://github.com/rabut001/claude-code-training). Explain why each rejected option fails under the stated constraints.
3. Run a full [70-question practice exam](https://ravnhq.github.io/claude-certified-architect/practical/developer-professional-en.html) in 120 minutes. The practice score approximates performance using the number of correct scored answers divided by 60 and multiplied by 1,000. The official 720 threshold is a scaled score and does not imply a particular raw percentage.
4. For every miss or uncertain guess, write down what observation would distinguish the two strongest choices. Reproduce that observation in the test service, then try a different question on the same skill.

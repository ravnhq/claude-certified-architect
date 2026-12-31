# Claude Certified Developer – Foundations

## Study guide for exam CCDV-F

> Based on the [official Developer – Foundations Exam Guide, version 1.1](https://cc.sj-cdn.net/instructor/34hhd92iyp94a0gtbr15cy5jk/public/1798161303/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7.pdf), effective December 7, 2026. Anthropic marks the guide as subject to change, so confirm the current blueprint before scheduling.

This guide follows the December blueprint. Practice building a Claude application, then diagnose it from the actual requests, responses and traces. Give particular attention to integration failures, Claude Code extensions, evaluation design and grounding. These are now explicit skills in the blueprint.

Ravn’s practice bank combines original scenarios with adapted third-party material, including questions from [rabut001/claude-code-training](https://github.com/rabut001/claude-code-training) under the MIT License. These practice questions are independent of Anthropic’s live exam. Use the official guide to check scope and sample items.

## Exam at a glance

| Parameter | Official detail |
|---|---|
| Credential | **Claude Certified Developer – Foundations** |
| Exam code | **CCDV-F** |
| Items | **70** including 60 scored and 10 unidentified unscored items |
| Item format | Scenario-based multiple choice. Follow the number of selections specified in each item |
| Time limit | **120 minutes** |
| Delivery | Proctored, online or at a Pearson VUE test center, per program policy |
| Passing score | **720** on a 100–1,000 scaled score |
| Exam fee | **$125 USD** list; the amount at checkout reflects any partner-tier discount |
| Credential validity | **12 months** from the date the credential is awarded |
| Prerequisites | **None.** No course is required; the credential is awarded on exam performance alone |
| Score report | Pass/fail, scaled score, and percent correct by domain |

Budget about **1 minute 43 seconds per item**. At 35 questions, aim to have at least 60 minutes left. Answer every question because the ten unscored items are mixed into the exam. Allow about 135 minutes for the whole appointment.

Sign in to the [Partner Academy](https://anthropic-partners.skilljar.com/claude-certified-developer-foundations-certification) with your recognized partner email, verify your exam and profile, then continue to Pearson through single sign-on. Select the delivery method, language and time and check the price at Pearson checkout. The [certification FAQ](https://anthropic-partners.skilljar.com/page/faq-certifications) lists eligibility, including a minimum age of 18, and regional restrictions.

### Scoring

The exam is **criterion-referenced**: you are measured against a fixed performance standard, not against other candidates. The 720 cut score came from a formal standard-setting study in which subject-matter experts judged the performance expected of a minimally qualified candidate.

The score report shows percent correct per domain. Those **section percentages do not determine pass or fail** — only the total scaled score does. Use them to direct a retake, not to predict one.

### Policies worth knowing before you register

| Policy | Detail |
|---|---|
| Identification | A valid, unexpired, government-issued photo ID whose name matches your registration exactly. Check your name in Partner Academy before confirming your profile. Allow at least 24 hours for test center updates |
| Attempts | Up to **4 per rolling 12-month period**, per exam; the fee applies to each attempt |
| Retake waits | **14 days** after a first failure, **30 days** after a second, **90 days** after a third |
| Delivery | Pearson VUE, online proctored or at a test center; **closed book** |
| Language | The program lists English and Japanese. Confirm available languages at booking. Browser translation is prohibited |
| Accommodations | Request through Pearson VUE and be approved **before** you schedule |
| Reschedule | Cancel or reschedule up to **one hour before OnVUE** or **48 hours before a test center exam**. Later changes and no-shows forfeit the fee |
| Confidentiality | You must accept a non-disclosure agreement before the exam begins; declining ends the session with no refund |
| Renewal | Review what changed and complete a complimentary **non-proctored** assessment on time; a lapsed credential means retaking the full exam at full fee |

Online proctoring needs Pearson's domains allowed on your network. If your device is locked down, a test center is the safer choice.

## Who the exam is for

The guide describes developers who turn technical requirements into deployed applications. They include software, AI, ML, full-stack, backend and solutions engineers. Typical experience includes

- One to five years of software engineering experience
- At least six months of hands-on work with Claude
- Proficiency in Python and/or TypeScript
- Fluency with REST APIs and CLI tools
- A working understanding of LLM fundamentals, agents, context management, and MCP

These are recommendations. The certification has no required course or prerequisite exam.

## The eight-domain blueprint

| Domain | Weight | Scored practice items | Focus |
|---|---:|---:|---|
| 1. Agents and Workflows | **17%** | 10 | Choose an architecture and runtime, configure SDK hooks and diagnose a stalled agent. |
| 2. Applications and Integration | **20%** | 12 | Build Messages API calls, separate data and instructions, version configuration and recover from integration failures. |
| 3. Claude Code | **8%** | 5 | Operate Claude Code across surfaces and package reusable extensions. |
| 4. Eval, Testing, and Debugging | **10%** | 6 | Calibrate evaluations and locate the first failure in a trace. |
| 5. Model Selection and Optimization | **12%** | 7 | Measure generation behavior, evaluate releases and diagnose usage costs. |
| 6. Prompt and Context Engineering | **15%** | 9 | Manage long sessions, revise prompts, validate structured responses and ground claims. |
| 7. Security and Safety | **8%** | 5 | Defend against untrusted instructions, enforce permissions and protect credentials. |
| 8. Tools and MCP | **10%** | 6 | Design tools and results, connect servers and choose a reusable capability. |

The 24 skills below follow Section 5 of the exam guide. Weights describe the approximate share of **scored** questions. The practice split rounds those weights across 60 scored slots and adds 10 unscored questions. The actual form can vary.

## Domain guidance

### 1. Agents and Workflows — 17%

- **Architecture and Runtime Selection** — Choose the simplest runtime that can meet the audit, isolation and recovery requirements. Fixed paths suit workflows. An agent can discover its next step from feedback.
- **Agent SDK Construction and Hooks** — The Agent SDK manages the loop. The application specifies tool access, hooks, and limits. A required check needs code at the point where it can prevent the action.
- **Agent Pattern Diagnosis** — Read a trace for repeated steps, forgotten decisions and large tool results. Each suggests a different fix to the loop or memory design.

Decide workflow versus agent before you write the first line, because the wrong choice is the most expensive early mistake and the easiest to defend in a demo.

| Choose a workflow when… | Choose an agent when… |
|---|---|
| You can enumerate the exact steps in code | You can state the goal and the tools but not the path |
| Error cost is real and step-level guardrails matter | The path cannot be enumerated in advance |
| Standard observability is required | Non-determinism is acceptable and actions are bounded by the toolset |
| Inputs are well-constrained to a known set | User inputs vary unpredictably in content and structure |

The safe default is the cheapest pattern that survives your inputs: a single API call, then a workflow, then an agent. Promote one tier only when the current one cannot absorb the input variety you actually see. Mismatch the other way and you pay for it — a workflow chosen where an agent was needed collapses on the first input that leaves the coded path, and an agent chosen where a workflow suffices buys nondeterminism you never use.

**Choose who owns the runtime.** Compare three ways to run a tool-using agent.

| Path | Who runs the loop | What you own | Choose when |
|---|---|---|---|
| Raw loop against the Messages API | Your code, every iteration | Full loop, tool execution, context, retries, exit conditions | You need full control or are learning the loop |
| Agent SDK | The SDK, inside your process | Tool execution and the surrounding application | You want the loop, context handling, and tool scaffolding in your own Python or TypeScript environment |
| Claude Managed Agents | Anthropic runs the loop and sandbox | The application layer and a versioned agent definition | Long-running execution in minutes or hours, or you want a managed sandbox and no loop to build |

In the Agent SDK, specify `settingSources` (Python `setting_sources`) when relying on filesystem settings. For Managed Agents, distinguish hosted sessions from self-hosted execution. Check [retention eligibility](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention) for your deployment and agreement before storing transcripts.

**Trace the client tool loop.** In a custom Messages API loop, preserve the assistant content. When the stop reason is `tool_use`, execute authorized client calls and begin the next user message with a matching `tool_result` for each call ID. Bound turns, time and cost. SDKs can automate this loop, and Anthropic executes server tools separately.

**Place the human-in-the-loop gate by worst-case cost.** The question that decides where to insert a checkpoint is: what is the worst outcome if this step runs without a person checking it?

| Insertion point | What it addresses |
|---|---|
| Before a destructive tool call | Irreversible writes, deletes, or sends |
| After a planning step | A wrong plan executed correctly still produces the wrong outcome |
| On unexpected output | Error flags, empty results, or out-of-bound values that retry alone will not fix |

The characteristic failure is a loop that worked in a scratch directory and then edited a production file: validation passed on the file the agent edited, but no checkpoint sat between "validation passed" and "write committed to the live environment." If a tool can take an irreversible action in production, it needs a checkpoint before it runs, registered at design time.

**Pick the memory scope at design time, not under production pressure.** Four scopes trade cost against continuity.

| Scope | What persists | When it fits |
|---|---|---|
| In-context | State in the active conversation, survives turns | Short sessions that fit the window and need no cross-session continuity |
| External storage | State written to a database, read at session start | State that must survive across sessions, users, or agent instances |
| Summarized memory | A condensed prior conversation injected at start | Long-running dialogue where full history would outgrow the budget |
| Stateless | Nothing; each session independent | Self-contained jobs that finish and close out |

Too much in-context state inflates every call because the model re-reads the full history each turn; too little persistent state strips memory across sessions. Measure expected state size — history plus system prompt plus tool schemas — against the window before choosing in-context as the default. Include large real-world tool results in your tests.

Be able to:

- Decide workflow versus agent from the predictability and error cost of the task
- Choose a wiring path — raw loop, Agent SDK, or Managed Agents — on deployment and compliance constraints
- Wire the client tool loop with correct tool-use block pairing and explicit exit conditions
- Place human-in-the-loop checkpoints by the worst-case cost of an unchecked step
- Choose a memory scope that matches whether state must survive the session

**Practice artifact:** take a multi-step task and write three designs for it — a workflow, a single agent, and an orchestrator-worker — then state which you would ship and the constraint that decides it.

### 2. Applications and Integration — 20%

- **Messages API Mechanics** — A Messages request carries the history, content blocks and available tools. The returned stop reason determines whether to display an answer, continue tool use or handle an interruption.
- **Application Boundary and Surface Behavior** — What Claude sees depends on the host application. Make instructions, data boundaries and session ownership explicit at each surface.
- **Configuration and SDLC Integration** — Version prompts, model IDs, extensions and settings with the application. CI must resolve the configuration that you intended to deploy.
- **Integration Resilience** — A successful HTTP status can precede an error in a stream. Track block indexes, message completion and stop reason separately. Route uploaded files by content type.

**Record the constraints.** Write down the task, the required approvals and the deployment constraints. For example, a refund tool may require a supervisor’s approval, a regional endpoint and a per-user authorization check.

**Choose the request shape by who is waiting.** Streaming, concurrency and scheduling are separate choices. An asynchronous client can also stream.

| Shape | When it fits |
|---|---|
| Synchronous (one complete response) | Short responses and backend jobs where no one is waiting |
| Streaming (server-sent events, pieces as the model generates) | Long responses or a user watching, so output appears immediately instead of after a blank-screen wait |
| Asynchronous client (async/await in the SDK) | You need concurrency without blocking your application thread; the request still returns in real time |
| Message Batches API | Bulk offline work at lower rates within a 24-hour processing window. Check for expired and failed requests |

**Read the whole event sequence.** In a [Messages stream](https://platform.claude.com/docs/en/build-with-claude/streaming), accumulate deltas by block index. A `content_block_stop` ends one block. Read the stop reason in `message_delta` and wait for `message_stop` before treating a normal stream as complete. A token limit can truncate output even when transport succeeds. Only dispatch complete, validated client calls on a `tool_use` stop. Handle SSE errors even after HTTP 200. Reconcile any prior side effects before retrying.

**Choose a file block by format.** Check the model and platform against [Files API support](https://platform.claude.com/docs/en/build-with-claude/files). A PDF file ID belongs in a `document` source and a PNG in an `image` source. Reusing an upload saves transfer overhead. The content still consumes context when processed. Check error details for unsupported types, size limits or an inaccessible ID.

**Compare deployments.** The Claude API and cloud platforms can differ in authentication, identifiers, feature support and retirement dates. Test the target platform with the same fixture and record the effective model and configuration.

**Inspect the actual request.** Claude Code, chat surfaces and raw API integrations can supply different instructions, history and tools. Keep fetched text separate from trusted instructions. Verify the session owner before loading previous turns, and send only the history necessary for this request.

**Review effective configuration** in each environment before deployment.

| Surface | What it controls | Where it lives |
|---|---|---|
| CLAUDE.md | Shared Claude Code project instructions | Repo root or .claude/ |
| settings.json | Permission mode, allow and deny rules, hooks | User, project, local, and enterprise levels |
| Model version pin | Which model snapshot the code calls | In code, by full model ID |
| Prompt versioning | Which prompt the code sends | Alongside the code |
| Plugin dependencies | Which packaged capabilities are installed | Versioned and tracked |

**Pin a model ID.** [Model IDs and versions](https://platform.claude.com/docs/en/about-claude/models/model-ids-and-versions) explains why a dateless 4.6-or-later model ID is already pinned. Earlier releases can also have convenience aliases that follow a dated snapshot. Check the platform’s [retirement schedule](https://platform.claude.com/docs/en/about-claude/model-deprecations) and test replacements before an old ID stops working.

Be able to:

- Derive functional and infrastructure requirements from a business problem and a solution architecture
- Choose synchronous, streaming, async-client, or batch request shapes by who is waiting and whether the work is realtime or bulk
- Consume a stream safely and recover from a dropped stream without committing partial tool calls
- Separate trusted instructions from untrusted content and design content boundaries across interfaces
- Configure CLAUDE.md, settings.json, pinned model versions, versioned prompts, and plugin dependencies
- Place configuration at the right scope — user, project, local, or enterprise — and explain which overrides which

**Practice artifact:** write the configuration files for one Claude application — a pinned model ID, a scoped settings.json with a deny rule, a CLAUDE.md held to the rules that change behavior, and a plugin declared as a versioned dependency — and state where each file lives and who can override it.

### 3. Claude Code — 8%

- **Claude Code Operation** — Match the session and permission mode to the task. Distinguish settings enforced by the runtime from instructions loaded into context.
- **Claude Code Customization and Extension** — Rules supply scoped guidance. A Skill supplies a repeatable procedure. Hooks run on matched events. A subagent gets a separate context. Plugins package extensions for reuse.

**Compare operating modes.** In the CLI, resume a known session by ID. For CI use `claude -p` with `--output-format json` for one result or `--output-format stream-json --verbose` for events. A remote session may have different files, credentials and network access from an IDE session on your machine. Test those dependencies explicitly.

**Separate guidance from enforcement.** Check [permissions](https://code.claude.com/docs/en/permissions) and [settings](https://code.claude.com/docs/en/settings) for the effective policy. Managed values take priority, then command-line arguments, local, project and user settings. Permission rules evaluate deny before ask before allow. Plan mode supports read-only investigation. Use a restrictive allowlist and deny unmatched calls for unattended work.

**Distribute the right extension.** Keep shared instructions concise in CLAUDE.md. Put file-specific conventions under `.claude/rules/` with a `paths` filter. A Skill in `.claude/skills/<name>/SKILL.md` can expose a slash command. Package related Skills, hooks and subagents as a plugin to distribute across projects.

Be able to:

- Name the core components and what each carries into a session
- Pick a permission mode from the worst-case cost of an unchecked action
- Place a setting at the right scope and explain the deny-over-allow precedence
- Keep CLAUDE.md to behavior-changing rules and move the rest to rules files or Skills

**Practice artifact:** assemble a settings.json for a trusted local refactor that auto-approves edits, never runs destructive shell commands, and denies reads to `.env.production`, then state where the human gate sits for a change to a deployment config.

### 4. Eval, Testing, and Debugging — 10%

- **Evaluation Design** — Build a representative golden set with human-reviewed labels. Use deterministic graders for exact requirements and a calibrated judge for qualitative ones.
- **Failure-Mode Diagnosis** — Find the first divergence in a trace by checking inputs, retrieval, model output, tool execution and rendering in order.

**Calibrate a judge before trusting it.** For a support assistant, grade required IDs in code and use an explicit rubric for whether the answer resolves the request. Have humans label routine, ambiguous and missing-evidence cases. Tune the rubric on development examples and measure agreement on a separate held-out set. A judge that approves all 100 answers gets 95% agreement if 95 were good, yet catches zero of five failures. Report failure detection alongside overall agreement.

**Diagnose the first wrong step.** For a missing action, compare the visible tools, model request, execution log and final answer. A tool omitted from the request needs a configuration fix. An available tool the model consistently skips calls for better instructions or a clearer description. Re-run the failure and an adjacent passing case after each change.

**Classify failures using the [API error reference](https://platform.claude.com/docs/en/api/errors).** If waiting and retrying the identical request could plausibly work, the failure is retriable; if not, it is terminal. Read the status, error details and retry headers together.

| Status | Class | Handling |
|---|---|---|
| 429 (temporary request or token limit) | Retriable | Honor `retry-after`. Use bounded backoff with jitter |
| 429 (tier spend cap) | Wait for access | In Messages, check `error.details.error_code` for `enforced_spend_limit_reached`. Alert the owner and pause retries |
| 529 (overloaded) | Retriable | Backoff; reflects Anthropic-side load, not a rate-limit signal |
| 5xx server errors, 504 timeout | Often retriable | Respect `x-should-retry: false`, cap attempts and reconcile any side effects first |
| 400 (bad request) | Terminal | No retry; the identical request will fail again — fix or reject the input |
| 401 (auth failure), 403 (forbidden) | Terminal | No retry; a permissions or auth problem that time cannot fix |
| Tool result error | Depends on the cause | Return it to Claude with `is_error: true` so the model can react |
| Refusal (200, stop_reason `refusal`) | Terminal | No retry; the model made a content decision. Raise it and log it |

Retrying a terminal error wastes the retry budget and hides the real problem behind a wall of identical failures. When unsure, the safe default is to treat an error as terminal and raise it: a failure wrongly classed as terminal fails loudly and gets fixed, while one wrongly classed as retriable hammers a service.

**Know what the SDK already retries before you write your own.** The Anthropic client libraries retry transient failures with progressive delays up to a configurable cap. Two retry loops wrapped around the same call multiply attempts against a rate limit rather than capping them, so decide where retry lives: let the SDK handle transient cases and reserve your code for application-specific fallback, or turn the SDK down and own the whole path. Honor `retry-after` when present; treat your own backoff as the fallback when it is not.

**Tool errors must come back to Claude explicitly, never silenced.** Swallowing a tool failure is what manufactures a confident, wrong answer: the model reads an empty result as legitimate data and builds reasoning on it. Surface the failure instead — return it with `is_error: true`, which gives the model the signal to change tack, ask for clarification, or halt. An empty result is never neutral; silence is what turns a tool bug into a plausible-sounding response.

**Use a trace to isolate the origin.** Tests tell you a failure exists; a trace tells you which step produced it. Four test levels each catch a different break: unit tests isolate one function, functional tests check one Claude call's shape, integration tests exercise the handoff between two components, and end-to-end tests run the whole flow. Most silent production breaks live at the integration level, where each side passes its own tests while the handoff between them is broken. A trace turns "the case failed" into "step four raised a KeyError on a field the model did not return," which is the difference between a five-minute fix and a day spent tracing by hand.

Be able to:

- Measure a judge’s agreement with human labels on held-out cases and inspect false approvals
- Sort an error as retriable or terminal from its status code and behavior
- Place retry at one layer and avoid double-retrying the same call
- Return tool errors explicitly so the model can react
- Read a trace to localize a failure between the integration layer and the model output

**Practice artifact:** take a failing end-to-end run, read the trace, name the failing step, and classify the error as retriable or terminal with the handling that follows.

### 5. Model Selection and Optimization — 12%

- **Generation Mechanics and Model Options** — Input, output and reasoning consume token budgets. Adaptive thinking lets supported models allocate reasoning dynamically. Effort influences the tradeoff between quality and resource use.
- **Model Tier Selection and Release Planning** — Model choice depends on observed quality, latency, price and operational constraints. A model migration is a software release.
- **Cost Diagnosis and Optimization** — Separate ordinary input, cache creation, cache reads and output before choosing an optimization. Stable prefixes favor caching. Deferrable work may benefit from batching.

**Tokens are the unit of input, output, and cost.** Claude reads tokens, not characters or words, and the characters-per-token average depends on the tokenizer and differs between model generations. Everything the model processes — prompt, history, tool definitions, tool results, and the response — is counted in tokens, and tokens are what the API bills and the context window measures. Think and budget in tokens, not words.

**Budget for input and output.** Include system instructions, tool definitions, results, documents and conversation history. A request that is too large can fail validation. On supported models, a response that reaches the context limit during generation can stop with `model_context_window_exceeded`. Treat partial output as incomplete and reduce the next request safely.

**Sampling makes generation non-deterministic.** At each step the model produces a probability distribution over possible next tokens and samples from it; settings such as temperature shape that distribution. Because the choice is sampled, the same prompt run twice can return different wording even when both answers are correct. That changes how you test: a test that asserts the exact text of a response will be inconsistent, so assert on the property that must hold — a required field, a value in range, a structure that parses. On the newest Claude models, non-default sampling parameters are not accepted and behavior is steered through prompting; confirm current support at build time.

**Choose by measured constraints.** Check the [model comparison](https://platform.claude.com/docs/en/about-claude/models/overview) and [effort options](https://platform.claude.com/docs/en/build-with-claude/effort) before testing. Start with an available model suited to the task, compare supported effort levels and measure quality, p95 latency and cost on the same inputs. Some models always use adaptive thinking. A legacy manual budget or a sampling parameter may be rejected. Preserve returned thinking blocks unchanged when continuing tool exchanges.

**Routing lets one system use more than one model.** Before building a router, ask whether every request looks the same: if it does, pin one model and stop. The pattern earns its keep only when request types differ — send the bulk to a balanced default and divert the few categories that need a larger or smaller model, keyed off a cheap signal read from the request. The whole point is to pay for capability only on the calls that justify it.

**Manage cost against the tail, not the average.** A cost or latency problem almost always traces to a few measurable levers: model selection, prompt and context size, number of tool calls, and streaming versus batch. Instrument three metrics per call — token usage, latency, and error rate — from the start, so a cost spike becomes a row you can sort instead of a mystery on the invoice. Token distributions are usually skewed, so a cost model built on an average can understate spend by a wide margin.

**Prompt caching reuses work already done on a stable prefix.** The first request writes the prefix to a cache; follow-up requests that send identical content up to a marked breakpoint read from it at a fraction of the cost. The cache matches on an exact prefix, so a single changed character before the breakpoint invalidates it — which is why caching fits stable content such as a long system prompt or a large tool schema and works against anything that must reflect live state. The default lifetime is five minutes, refreshed on each read; a one-hour lifetime is available at additional cost. Caching only applies above a minimum token threshold, so short prompts see no benefit. Place the stable content first and the per-request content last: ordering is the mechanism, not configuration, and putting variable content at the top means the prefix changes every time and the cache never hits.

**Layer breakpoints by change frequency.** Put a checkpoint after shared instructions, another after a less stable reference document and leave the user’s question outside both. For an append-only conversation, a rolling breakpoint can reuse earlier turns. Check the model’s minimum cacheable prefix and lookback window. If a hypothetical write costs 1.25 times ordinary input and a read costs 0.1 times, ten uses within the lifetime cost 1.25 + 9 × 0.1 = 2.15 ordinary prefix charges instead of ten. Use actual model rates in production.

**Batch work that can wait.** Submit independent requests for asynchronous processing at lower rates. Match results by `custom_id` and reconcile expired or failed requests. Repeated prefixes may also earn cache savings, but parallel execution and expiry can limit actual hits.

Be able to:

- Explain tokens, the context window, sampling, and non-determinism and what each means for testing
- Separate model choice from reasoning mode and decide when extended thinking earns its cost
- Select a tier using representative evaluations
- Choose synchronous, streaming, async, or batch by who is waiting
- Use prompt caching and the Batch API to cut cost on stable and latency-tolerant workloads
- Instrument token usage, latency, and error rate per call

**Practice artifact:** build a cost model for one workload that names the model tier, the per-request token budget, the cacheable prefix, and whether each request is realtime or batch, then state which lever you would pull first if the bill tripled.

### 6. Prompt and Context Engineering — 15%

- **Context Management for Long-Running Sessions** — Reduce long histories by removing stale tool output, summarizing completed work, or separating investigations into subagents.
- **Prompt Revision** — Use a failed evaluation case to identify the missing instruction, example or output constraint. Keep stable behavior separate from variable input.
- **Structured Output and Defensive Parsing** — Use output_config.format for a structured final answer and strict tool schemas for arguments. Validate domain rules after checking the stop reason.
- **Grounding and Source Citation** — Choose full context or retrieval by corpus size, freshness and cost. Require evidence for each claim and an explicit missing-answer path.

Context engineering is deciding in advance what enters the context window, what comes back out as a summary, and what never enters at all.

**Four strategies keep a session in budget.** Each loses a different kind of continuity.

| Strategy | What it does | What you lose |
|---|---|---|
| Pruning | Remove stale, verbose tool results while retaining necessary state | Details from the removed output |
| Compaction | Summarize history into a condensed version that preserves key information | Details the summarizer did not capture |
| Clearing | Start a new conversation with empty context | All session context; persist what matters elsewhere |
| Subagent handoff | Delegate a scoped task to an isolated context that returns a summary | Visibility into how the subagent reached its conclusion |

What compaction preserves depends on how you write the summarizer. An under-specified summarizer drops task-critical state — which files were modified, which decision was made at a branch point, which error was resolved — and that loss is one of the most common sources of multi-session agent failure. Context isolation through subagents keeps per-turn cost low and makes long-horizon tasks tractable, but only worth the overhead where context cost is a real constraint; a short workflow does not need it.

**Use the lightest prompting technique that clears the bar.** Start with instruction alone. Add examples when showing the desired shape is easier than specifying it. Add explicit step-by-step reasoning only when the path genuinely determines the answer. Each step costs tokens and latency on every call.

| Mode | When it fits |
|---|---|
| Zero-shot | The task is simple and the output shape is obvious |
| One-shot | A single example pins a structure a description keeps missing |
| Multi-shot (few-shot) | The output has a specific structure, casing, or edge case that needs several examples |

Model capability and prompting mode are the same optimization: a stronger model clears a task zero-shot that a smaller one only passes with a few examples. Run both down at once — start from the cheapest model and the fewest shots that satisfy your eval, then escalate capability or example count only where the eval demands it.

**Ground each answer.** Supply a small, stable corpus directly when it fits the budget. For large or frequently updated collections, retrieve relevant passages with source IDs and version information. Ask for supporting evidence or an explicit “not found.” Check retrieval recall separately from whether a cited passage entails the claim. [Document citations](https://platform.claude.com/docs/en/build-with-claude/citations) and strict JSON output cannot be enabled together in one request. Preserve citation metadata before formatting in a separate step.

**Move output control from the prompt into the API when it must hold.** A JSON-only instruction in the prompt passes the cases you tested and fails on the one you did not. Structured output closes that hole: specify a supported schema in `output_config.format` for a normally completed response. See [structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs). Two forms serve different surfaces — JSON outputs bind the final answer, and strict tool use validates the arguments bound for your tools before your code runs them. The cost is real and worth naming: the first request on a fresh schema is slower while the grammar compiles, an injected format prompt adds input tokens, and a guaranteed schema still does not guarantee success. A refusal or a `max_tokens` cut can return non-matching text, so your code reads `stop_reason` before it treats any response as parseable.

**Treat confident output with skepticism.** A model that produces fluent, confident content can still be wrong, with no error signal. Validate the response against the contract it must hold: parse defensively, check required fields, and do not trust confidence as a proxy for correctness. Validation confirms a value is the right shape; it cannot confirm it is the right value, which is why the eval — not the parser alone — guards the cases you did not think to test.

Be able to:

- Choose among pruning, compaction, clearing, and subagent handoffs by what continuity you can afford to lose
- Write a summarizer that preserves task-critical state
- Pick zero-shot, one-shot, or multi-shot by the cost and quality trade-off
- Diagnose a drifting prompt by the technique it is missing rather than by adding words
- Decide when structured outputs earn their cost over a prompt-level instruction
- Parse defensively and check `stop_reason` rather than trusting confidence

**Practice artifact:** take a classification prompt that returns the wrong shape, write the two-line fix (an output constraint and a covering few-shot example), then rewrite it with a JSON schema and name when the schema is worth its cost.

### 7. Security and Safety — 8%

- **Prompt Injection and Jailbreak Defense** — Treat user input and retrieved content as untrusted. Separate data from instructions and limit the actions any model output can trigger.
- **Deterministic Guardrails and Least Privilege** — Enforce authorization in code and scope underlying identities. A hook can block a proposed action before execution. Logging it afterward only records the outcome.
- **API Key and Credential Handling** — Keep credentials on the server. Separate environments and workspaces, scope access to the intended operation and reserve admin credentials for management.

Treat security as architecture, not as a prompt you add later. A rule that lives only in a prompt is a convention; a control that holds is one the system enforces and produces evidence for.

**Treat user input and retrieved material as untrusted.** A page, ticket or tool response may contain instructions that conflict with the intended task. Delimit the material, specify how to use it and independently authorize access and consequential actions in application code. Include both direct and indirect instructions in your safety tests.

**Jailbreaks and prompt injections are different threats with the same defense.** The two aim at different targets:

| Threat | What it attacks |
|---|---|
| Jailbreak | The model's own safety guardrails — get it to ignore them |
| Prompt injection | Your application's instructions — get it to follow the attacker's instead |

One defense covers both: validate and constrain what reaches the model, and separately cap what the model is permitted to do as a consequence. Guarding the prompt while leaving the action open is the common gap — once the model is steered, the unconstrained action is where the damage lands.

**Least privilege is the control that holds when every other defense fails.** The same injection, run under two identities, lands as two different outcomes: with an identity that can write anywhere and read every secret, it is an incident; with an identity scoped to one output directory and its given input, it is a denied action and a line in the log. So scope every production agent to the narrowest permission set the task needs. The blast radius of a steered agent is bounded by what its identity can touch, which makes the auth configuration itself a target — anything that can rewrite it acts with that identity, so guard that configuration as tightly as the secret.

**Separate inference and administration.** Keep the API key behind an authenticated server. Use distinct workspace credentials for development and production. Restrict admin credentials to administrative operations, monitor usage and rotate credentials. Revoke exposed keys immediately and investigate their use. Editing a file cannot remove the exposure from its history.

**Block before execution.** A synchronous Claude Code [PreToolUse hook](https://code.claude.com/docs/en/hooks) can explicitly deny the call or exit with code 2. Other nonzero exit codes do not generally signal a denial. Test hook failures and enforce authorization at the underlying service. A PostToolUse hook can log a completed call but cannot prevent it.

**Screen at the right point in the path.** Input screening decides whether a request reaches the model. Output screening decides whether a response reaches the user. Action authorization decides whether a side-effecting call may run. One filter at the far end of the path covers exactly one of these, and it sits downstream of the only step that cannot be undone. Choose the failure direction deliberately: a screening service that errors and passes traffic through gives the appearance of protection with none of its function, so where an unscreened request would cause harm, fail closed.

Be able to:

- Treat untrusted content as data and constrain actions regardless of what it says
- Distinguish jailbreak from prompt injection and defend both with the same layered shape
- Scope an identity to the narrowest access the task needs and protect the auth configuration
- Keep secrets out of committed files and rotate them through a store or environment variable
- Place a PreToolUse hook to block and a PostToolUse hook to log, and apply deny-over-allow precedence
- Place input, output, and action controls at the points in the path where each harm occurs

**Practice artifact:** write the minimal secure configuration for an agent that fetches untrusted web pages and writes to one protected path — a hook that blocks writes triggered by untrusted input, a deny rule on sensitive paths, a secret referenced by environment variable, and an audit-log line on every privileged action.

### 8. Tools and MCP — 10%

- **Tool Design and Response Shaping** — Name what a tool accepts and returns. Describe when to call it, provide a clear schema, bound the output and require approval for consequential operations.
- **MCP Server Development and Integration** — MCP servers expose tools, resources and prompts. Choose stdio for a spawned local process or Streamable HTTP for a network service. Configure authentication separately.
- **Capability Mechanism Selection** — Match the mechanism to what is missing. A Skill teaches a procedure, a tool performs an operation and MCP can expose a shared service across clients.

**Identify the executor.** The Messages API returns requests for [client tools](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview) for your code to run. Anthropic runs supported server tools. Validate permissions and parameters before side effects, then return only the fields needed for the next decision.

**Make selection easy.** Specify when each tool applies, which identifiers it expects and what it returns. Test overlapping descriptions on ambiguous requests. If no tool fits, the agent should ask for clarification or explain its limits.

| Failure | Fix |
|---|---|
| Wrong tool selected | Check availability, clarify tool descriptions and test ambiguous requests |
| Malformed tool arguments | Strict tool use with an input schema, validated before your code runs |
| Tool error silenced | Return `is_error: true` so the model can react |
| Over-tooled agent | Remove tools the task does not need; audit the set as you audit permissions |

**Share MCP capabilities.** A server can expose callable tools, resources addressed by URI and prompt templates. Check which capabilities the client supports and which the authenticated caller may access.

**Transport and scope are independent decisions that interact.** Transport is how the client talks to the server; scope is who loads it.

| Transport | When it fits |
|---|---|
| stdio | A local process on the same machine as the client — personal tools and dev servers |
| HTTP | Any server that does not run locally — shared team servers and hosted integrations (recommended) |
| SSE | Legacy; superseded by HTTP, not recommended for new servers |

| Scope | Who loads it | Where it lives |
|---|---|---|
| Local | Only you, one project | `~/.claude.json` under the current project |
| User | You, across all your projects | Personal Claude settings |
| Project | Everyone who clones the repo | `.mcp.json` committed to the repo root |
| Enterprise | All users, admin-controlled | Managed settings that cannot be overridden |

A shared [Claude Code MCP configuration](https://code.claude.com/docs/en/mcp) can specify a stdio command. Each developer needs the executable locally. Interactive sessions normally request project-server approval. Tool search can defer tool definitions until needed.

**Keep credentials out of MCP configuration.** Reference environment variables or use the authentication flow supported by the service. Revoke exposed secrets, rotate them and investigate usage. Check OAuth redirect URIs for each deployment.

**Scope permission rules.** Use `mcp__server__tool` to name one operation. A narrow allow rule leaves other tools subject to their own rules and the active permission mode. Configure the underlying service identity to enforce the same access limits.

**Choose among built-in tools, custom tools, Skills, and MCPs by reuse.** Work down the list and stop at the first fit.

| Approach | When it fits |
|---|---|
| Built-in tool | The platform already provides the capability you need |
| Custom tool, wired directly | One application owns the integration and reuses nothing |
| Skill (SKILL.md) | A reusable instruction set that loads on demand for a recurring task |
| MCP server | The same tool surface must be reachable from more than one client and maintained independently |

Hard-coding logic into a prompt is neither reusable nor maintainable; pasting live data into the context window gives no live access and wastes context; relying on a built-in tool to reach an arbitrary internal API does not work. The failure to recognize is a protocol carried forward out of habit: a shared MCP layer with exactly one client buys integration cost and no reuse, and the mirror-image failure is a developer-facing surface placed in front of users who are not developers.

Be able to:

- Define a tool schema whose description drives correct selection
- Return tool errors explicitly and use strict tool use to validate arguments
- Choose stdio versus HTTP transport and local, user, project, or enterprise scope
- Keep secrets out of committed MCP configuration and pick the right auth pattern
- Target a single MCP tool with a permission rule and use the enabled flag for context cost
- Choose among built-in tools, custom tools, Skills, and MCPs by reuse and maintenance

**Practice artifact:** for one internal REST service, write two designs — a custom tool wired into one application and an MCP server shared across several — and state which you would ship and the reuse signal that decides it.

## The official prep path

The optional [Developer Foundations course](https://anthropic-partners.skilljar.com/path/claude-certified-developer-foundations) covers five modules. Use the blueprint weights and your practice results to prioritize them. Build a working integration as you study.

## What the official sample questions teach

Read the three examples in Section 7 of the official guide. Each asks you to identify the source of an observed failure.

- **Streaming.** Distinguish a block ending from the end of a message. Check why generation stopped before declaring success.
- **Caching.** Place separate breakpoints after stable and occasionally updated prefixes so a unique final question does not prevent reuse.
- **Tool design.** Clarify the expected identifier, show a valid example, ask for missing data and return an actionable error. A failed validation tells you nothing about whether a record exists.

## Ravn practice material

The browser exam at `ccdf/dist/exam_en.html` uses 70 questions across eight domains. Review both missed questions and correct guesses. The practice score is an approximation. Anthropic’s scaled 720 cutoff does not establish a raw percentage required to pass.

## A four-phase preparation plan

### Phase 1: Map your gaps

Copy the eight domains into a scorecard. Rate every domain from 0 to 3:

- **0 — unfamiliar:** you cannot explain the objective
- **1 — conceptual:** you can explain it but have not applied it
- **2 — practiced:** you have built or reviewed it with guidance
- **3 — defensible:** you can choose among alternatives and explain the evidence

Calculate `(3 - rating) × domain weight` for each domain. Use the result to prioritize study time instead of reading every topic equally. For example, a rating of 1 in Domain 4 gives (3 − 1) × 10 = 20 priority points.

### Phase 2: Build one reference application

Build or deeply review one end-to-end Claude application that includes:

- A business requirement turned into functional and infrastructure requirements
- API integration with streaming, a tool, and a batch or cached path
- A pinned model version and a versioned prompt
- A scoped agent loop with a human-in-the-loop checkpoint and a memory scope
- Error handling that sorts retriable from terminal and returns tool errors explicitly
- A security boundary: untrusted content as data, least privilege, a hook, and a secret in an environment variable
- An MCP server or custom tool chosen by reuse
- A trace that localizes a failure between the integration layer and the model
- A golden set with human labels, calibrated judge and regression checks for unsupported answers

One coherent application exposes cross-domain trade-offs better than eight disconnected demos.

### Phase 3: Rehearse decisions

For each major design choice, practice this sequence:

1. State the requirement and constraints.
2. Name two or three viable options.
3. Compare quality, latency, cost, security, and operability.
4. Choose one and explain the evidence that would invalidate it.
5. Describe the fallback and who owns it.

This mirrors the judgment the blueprint rewards.

### Phase 4: Run timed items

Practice mixed-format items under the 120-minute limit. Include multiple-response items and force yourself to verify the requested number of selections. Review misses by failure type, not just topic: overlooked constraint, wrong request shape, misclassified error, misread discriminator, or a control placed at the wrong point in the path. Re-read the three official sample questions and their rationale before the run, because the answer key is the clearest available signal about how items are constructed.

## Exam decision framework

When several options look plausible, prefer the answer that:

1. Solves the stated requirement and respects every explicit constraint.
2. Uses the least complex pattern that meets the need — a single call before a workflow before an agent.
3. Matches the request shape to who is waiting — realtime or batch, streaming or synchronous.
4. Removes unnecessary capability and privilege at the source.
5. Places the control where the harm occurs — input, output, or action.
6. Makes cost, latency, quality, and security trade-offs visible and measured.

Several tie-breakers recur often enough to be worth memorizing:

- **A stated constraint eliminates before a preference chooses.** When a regulation, residency rule, or authorization level appears in the stem, it removes options first; cost and ergonomics only decide among what survives.
- **A rule that must be right every time belongs in deterministic code.** Authorization, schema validation, and deny rules are provable and replayable. Enforce critical checks in the service and use a matching pre-execution hook as an additional layer.
- **Match the mechanism to the data.** Stable reference knowledge is retrieved or cached; a value another system owns is fetched with a tool; a reusable capability across clients is an MCP server.
- **Classify the error before you handle it.** Retriable failures back off with a cap; terminal failures fail fast. A tool error returns to the model with `is_error` set.
- **Pin the version, then gate promotion on the eval.** An alias is a moving target; a full model ID is a fixed snapshot with a rollback.
- **Treat untrusted content as data.** Instructions can arrive through user input or retrieved material, so constrain actions regardless of what the content says.

Avoid answers that rely on a larger model to solve an authorization or schema problem, add monitoring without reducing avoidable risk, optimize one metric while ignoring the stated service level, or introduce agentic complexity without a clear benefit. Be equally wary of answers that silence a tool error, commit a secret to a config file, retry a terminal error, or place a screening check after the irreversible action it was meant to prevent.

## Readiness checklist

You are ready when you can do all of the following without notes:

- Decide workflow versus agent from predictability and error cost, and wire the client tool loop
- Choose a wiring path — raw loop, Agent SDK, or Managed Agents — on deployment and compliance constraints
- Pick synchronous, streaming, async-client, or batch request shapes by who is waiting
- Consume a stream safely and recover from a dropped stream without committing partial tool calls
- Configure CLAUDE.md, settings.json, a pinned model version, and plugin dependencies at the right scope
- Explain tokens, the context window, sampling, and non-determinism and what each means for testing
- Select a tier using representative evaluations, and use caching and batch to cut cost
- Choose among pruning, compaction, clearing, and subagent handoffs by what continuity you can lose
- Diagnose a drifting prompt by the technique it is missing, and decide when structured outputs earn their cost
- Choose an evaluation metric, calibrate a judge with human labels and trace a failure to its origin
- Verify a cited claim against its source and handle a missing answer
- Treat untrusted content as data, apply least privilege, and enforce the boundary with a hook
- Keep secrets out of committed files and choose the right MCP auth pattern
- Choose among built-in tools, custom tools, Skills, and MCPs by reuse
- Complete 70 mixed-format practice items within 120 minutes, verifying the requested number of selections on every multiple-response item

## Resources

### Official — certification program

Confirm the exam version and current booking policies before registering.

- [Claude Certified Developer – Foundations Exam Guide (PDF)](https://cc.sj-cdn.net/instructor/34hhd92iyp94a0gtbr15cy5jk/public/1798161303/Claude_Certified_Developer_-_Foundations_Exam_Guide_Updated_Dec_7.pdf) — the authoritative blueprint, and the source of the eight domains and their sub-skills above
- [All certifications and exam guides](https://anthropic-partners.skilljar.com/page/partner-certifications)
- [Developer prep course path](https://anthropic-partners.skilljar.com/path/claude-certified-developer-foundations)
- [Certification FAQ](https://anthropic-partners.skilljar.com/page/faq-certifications) — eligibility, retakes, validity, proctoring, badging
- [Certification policies](https://anthropic-partners.skilljar.com/page/policies-certifications)
- [Computer and network setup](https://anthropic-partners.skilljar.com/page/computer-and-network-setup) — check this before booking online proctoring

### Official — product documentation

The exam guide directs candidates to the Claude API, models, prompt engineering, Claude Code, Skills, and MCP documentation.

- [Claude API documentation](https://platform.claude.com/docs/en/api/overview)
- [Fast mode](https://platform.claude.com/docs/en/build-with-claude/fast-mode)
- [Vision](https://platform.claude.com/docs/en/build-with-claude/vision)
- [Claude models overview](https://platform.claude.com/docs/en/about-claude/models/overview)
- [Prompt engineering overview](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview)
- [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- [Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows)
- [Tool use](https://platform.claude.com/docs/en/build-with-claude/tool-use/overview)
- [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Claude Code documentation](https://code.claude.com/docs/en/overview)

Review the official exam guide again before registration. It contains the current policies for identification, accommodations, retakes, rescheduling, exam conduct, confidentiality, renewal, support, and appeals — and Anthropic marks it subject to change without notice.

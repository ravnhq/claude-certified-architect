# Claude Certified Associate – Foundations (CCAO-F) Study Guide

This guide follows the **official Version 1.1 blueprint, effective December 7, 2026**. It is for professionals who use Claude as a productivity tool for research, analysis, drafting, planning, and workflow improvement. The exam does **not** expect API development or advanced software engineering.

Use the [official exam guide](https://cc.sj-cdn.net/instructor/34hhd92iyp94a0gtbr15cy5jk/public/1798161305/Claude_Certified_Associate_-_Foundations_Exam_Guide_Updated_Dec_7.pdf) as the authority. Product features and policies change, so verify current behavior in Anthropic's documentation before the exam.

> This independent study aid combines adapted third-party practice material with original Ravn scenarios. Anthropic has not endorsed the questions or answer keys. The six domains below replace the previous seven. Troubleshooting now appears in prompt diagnosis, context management and configuration maintenance.

## Exam at a glance

| Fact | Official value |
|---|---:|
| Exam code | CCAO-F |
| Questions | 70 scenario-based multiple-choice items, including 60 scored and 10 unidentified unscored items |
| Time | 120 minutes |
| Delivery | Proctored online or at a test center |
| Passing score | 720 on a 100–1,000 scale |
| List fee | $99 USD per attempt |
| Validity | 12 months |
| Prerequisites | None |

Answer all 70 questions. Budget about 1 minute 43 seconds each, or 35 questions per hour. Your score report includes the outcome, scaled score and domain percentages. Anthropic equates different exam forms. The practice score is an approximation and cannot predict the raw number of answers needed to pass.

### Blueprint and practice-exam draw

| Domain | Weight | Scored practice items |
|---|---:|---:|
| 1. Task Definition and Prompting | 15% | 9 |
| 2. Output Evaluation and Quality Control | 20% | 12 |
| 3. Capability, Model, and Context Selection | 15% | 9 |
| 4. Workflow Design and Integration | 18% | 11 |
| 5. Configuration and Knowledge Management | 15% | 9 |
| 6. Responsible Use, Data Protection, and Governance | 17% | 10 |
| **Total** | **100%** | **60** |

The simulator rounds the weighted shares by largest remainder and mixes in ten additional questions for pacing. The official percentages are approximate. The 21 numbered skills below follow the guide’s order. Practice decisions across all four AI Fluency competencies. **Delegation** assigns responsibility, **Description** specifies the work, **Discernment** checks the result, and **Diligence** ensures accountability for how the result is used.

## The decision pattern the exam rewards

Across the six domains, practice these five steps.

1. Start from the user's outcome and constraints.
2. Choose the simplest product, model or process that can meet them.
3. Ground important work in relevant evidence.
4. Put human review before a consequential or irreversible action.
5. Measure the result, diagnose misses and improve the step responsible.

Be suspicious of answers that rely on confidence, make a capability claim without evidence, send sensitive data without checking policy, or add complexity before identifying the actual failure.

# Domain 1 — Task Definition and Prompting (15%)

## 1.1 Prompt Construction

An effective prompt is a compact work contract. State the task, relevant context, constraints, intended audience, output format, and success criteria. Delimit source material clearly, identify what may and may not be inferred, and request uncertainty or missing information explicitly.

Use examples when they demonstrate a shape or edge case more efficiently than prose. More words are not automatically better: irrelevant instructions compete with the request.

**Practice:** turn a vague request such as “analyze this report” into a prompt that names the decision, evidence, audience, format, and validation rule.

## 1.2 Task Decomposition and Sequencing

Break complex work at natural verification points. A useful sequence is: understand requirements, gather or organize evidence, perform the analysis, draft the deliverable, then review against criteria. Check intermediate outputs before later stages depend on them.

Decomposition is not ceremony. A simple rewrite rarely needs five stages; a research-backed recommendation usually does.

## 1.3 Prompt Diagnosis and Iteration

Iteration is diagnosis, not repetition. Identify the exact defect—missing evidence, wrong audience, weak structure, excess length, inconsistent tone, or misunderstood constraint—then change the smallest relevant instruction or context and compare again using the same rubric.

“Try again” supplies no new information. Specific feedback such as “retain the three verified findings, remove implementation detail, and put the decision in the first paragraph” does.

### Choose a strategy for the task

| Task | Prompt emphasis |
|---|---|
| Analysis | decision, criteria, evidence, assumptions, trade-offs |
| Research | scope, date, primary sources, citations, conflicting evidence |
| Drafting | audience, purpose, voice, length, required facts |
| Brainstorming | breadth, distinct categories, constraints, defer ranking |

Research needs traceability; brainstorming needs variety before convergence. Do not treat creative possibilities as verified findings.

### Domain 1 checklist

- Can I write a prompt with task, context, constraints, audience, format, and success criteria?
- Can I choose where to split a complex request and what to verify at each stage?
- Can I diagnose a weak result before revising the prompt?
- Can I explain why research and brainstorming require different instructions?

# Domain 2 — Output Evaluation and Quality Control (20%)

## 2.1 Output Evaluation and Fitness for Purpose

Evaluate against a rubric, not against how polished the answer sounds. Check factual accuracy, requirement coverage, relevance, internal consistency, audience fit, and the requested format. Reconcile totals, dates, names, and citations. Decide whether to accept the work, request a targeted revision, or have a qualified person correct it. A response that answers a nearby question fluently is still wrong.

## 2.2 Hallucination Detection and Verification

A hallucination is a claim without adequate support. Warning signs include plausible but untraceable citations, invented quotations, precise numbers with no source, and details that exceed the supplied evidence. Inconsistencies may appear across sections or between prose and tables.

Bias can enter through the prompt, source set, framing, examples, or what is omitted. Ask whose perspective is represented, who could be excluded, and whether a proxy variable changes the result unfairly.

### Validate the evidence

Match evidence to the claim:

- laws and policies → the official text and effective date;
- current business facts → the authoritative system of record;
- calculations → reproduce them from inputs;
- research claims → primary sources, with independent corroboration when stakes are high;
- quotations → the original source and surrounding context.

Search snippets and Claude's citations are leads to inspect, not proof by themselves.

## 2.3 Review Depth and Escalation

Require qualified review for regulated, safety-critical, financial, legal, medical, employment, privacy-sensitive, or otherwise consequential work. Review also belongs where ambiguity is real, evidence conflicts, or the action is difficult to reverse.

Put the gate before publication, sending, payment, access change, or other side effect. A review after the action is an audit, not a safeguard.

## 2.4 Output Adaptation and Format Selection

Separate factual correction from style adaptation. Preserve verified meaning while changing structure, tone, vocabulary, and detail. Compare alternatives against named criteria such as clarity, evidence, actionability, and audience fit.

When summarizing for executives, retain uncertainty, impact, and the decision required. “Shorter” must not mean “less honest.”

### Organize and curate information and select appropriate output formats

Choose the format from the next action:

- **inline response** for a short answer or conversational iteration;
- **table or structured data** for comparison, sorting, or downstream processing;
- **artifact** for substantial, self-contained content that will be edited, reused, presented, or shared.

Anthropic describes artifacts as reusable deliverables that open beside the conversation and can include documents, code, diagrams, dashboards, and small tools. See [What are artifacts?](https://support.claude.com/en/articles/17153992-what-are-artifacts-and-how-do-i-use-them).

For exact calculations, ask for code-executed results and check the input range, units, exclusions, formula and a sample by hand. For an established document format, use a reviewed Skill and check the final exported file.

### Domain 2 checklist

- Can I score an answer against accuracy and completeness separately?
- Can I distinguish unsupported claims, internal inconsistency, and bias?
- Do I know which primary source can verify each claim type?
- Can I place human review before the consequential action?
- Can I select inline, structured, or artifact output from the use case?

# Domain 3 — Capability, Model, and Context Selection (15%)

## 3.1 Capability Selection

- **Chat:** focused questions, drafting, analysis, and iterative dialogue.
- **Projects** keep standing instructions and reference files together for recurring work.
- **Research** follows related searches and returns sources. Enable web search first. For connected sources, start Research on the web or desktop. Mobile Research currently searches the web only. [Research guidance](https://support.claude.com/en/articles/11088861-use-research-on-claude)
- **Connectors** reach current, authorized material. **Skills** package instructions, resources and sometimes scripts for repeatable work. [Skills overview](https://support.claude.com/en/articles/12512176-what-are-skills)
- **Code execution** supports calculations and downloadable files. Inspect source selection and formulas, then verify totals. [File creation and analysis](https://support.claude.com/en/articles/12111783-create-and-edit-files-with-claude)
- **Artifacts** support editing, previewing and reusing a substantial deliverable alongside the conversation.

## 3.2 Model and Effort Selection

Start with the quality threshold, deadline, cost and consequences of a miss. Compare available options on typical and difficult cases. Haiku suits fast routine classification, Sonnet balances speed and capability, and Opus is a candidate for complex synthesis. The [current model catalog](https://platform.claude.com/docs/en/about-claude/models/overview) also lists Fable for demanding reasoning. The catalog and your workspace may offer different choices.

Where effort controls are available, compare higher and lower effort on the same task. Measure the gain in quality against the extra time and cost. Increasing effort cannot supply a missing price list. The blueprint tests judgment and does not require memorizing model prices, window sizes or rate limits.

## 3.3 Context and Memory Management

A [context limit](https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work) constrains the material in one conversation. A usage limit applies across interactions over time. In long chats, automatic summarization can help continue a task. Record decisions in a dated source, summarize the essentials for a handoff and restart if stale details interfere.

[Review memory](https://support.claude.com/en/articles/11817273-use-claude-s-chat-search-and-memory-to-build-on-previous-context) for obsolete facts. Edit or delete incorrect entries and check Project and account memory settings. Deleting a chat may leave a saved memory behind. Deleting a memory does not remove its text from earlier conversations.

| Need | Choice |
|---|---|
| Keep a transcript without using or adding memories | Turn memory off for a new regular chat before the first message. |
| Keep a conversation out of history and memory | Use [incognito](https://support.claude.com/en/articles/12260368-use-incognito-chats) where available. Retention rules still apply. In the new Claude experience, incognito cannot run code or create files. |
| Share approved instructions or reference material reliably | Put them in Project instructions or knowledge, and check access. |

### Domain 3 checklist

- Can I choose a feature, model and effort level for the task, and explain the trade-offs?
- Can I keep a transcript without saving new memories?
- Can I tell a usage limit from a conversation running out of context?

# Domain 4 — Workflow Design and Integration (18%)

## 4.1 End-to-End Deliverable Workflows

Map the current workflow before choosing a feature. Identify the outcome, users, inputs, decisions, constraints, risk, systems of record, review points, and success metrics. Separate work Claude can assist from decisions people must own.

For a vendor recommendation, collect the signed requirements, research missing facts with citations, normalize costs using code and reconcile each total. Present the trade-offs, open questions, next steps and decision owner.

## 4.2 Delegation and Workflow Redesign

Map each step by stakes, reversibility, empathy and judgment. Claude can format a table from approved inputs. A person should check a supplier comparison against the offers before relying on it. Keep the final negotiation and commitment with the responsible buyer. When removing handoffs, preserve the checks those handoffs performed.

## 4.3 Repeatable Workflow Design

Document the approved sources, permissions, procedure, quality checks, exception rules and sign-off. Combine a Project for reference material, a connector for changing inputs and a reviewed Skill for repeated calculations or formatting. Have the next owner reproduce a prior month's report without help. Compare it with the accepted version and investigate any differences.

## 4.4 Capability Communication

Show stakeholders one successful case and one failure. Explain the baseline, sample, measured benefit, required review, residual risks and excluded uses. A pilot that reduces drafting time may still increase verification time. Measure the entire process.

### Domain 4 checklist

- Can I map a process before selecting Claude features?
- Can I identify human-owned decisions and irreversible actions?
- Can I define success with quality, time, cost, and risk measures?
- Can I explain a pilot without hype or false certainty?

# Domain 5 — Configuration and Knowledge Management (15%)

## 5.1 Project Configuration

Use project instructions for stable behavior specific to the work: audience, role, evidence rules, tone, formatting, and escalation. Put authoritative reference material in project knowledge with clear filenames and dates. Anything uploaded may be used across chats in that Project.

Put repeatable procedures in approved Skills. Keep unrelated clients in separate Projects and inspect the account memory setting before assuming isolation. Where the shared memory controls are available, turn off **Use account memory** for a Project that needs separation. Check actual permissions before placing material in shared knowledge.

## 5.2 Connector and Knowledge Management

An uploaded snapshot fits a fixed annual report. For a changing handbook, connect the approved Google Doc and verify the revision. Large Projects can take hours to reflect edits. Check the connected account’s permissions and the actions allowed by the workspace. A prompt naming one folder does not limit the account’s permissions. [Google Workspace connectors](https://support.claude.com/en/articles/10166901-use-google-workspace-connectors)

On paid plans, [retrieval for Projects](https://support.claude.com/en/articles/11473015-retrieval-augmented-generation-rag-for-projects) can bring relevant excerpts into context as knowledge grows. Remove duplicate and superseded sources so the wrong version is less likely to surface.

## 5.3 Persistent-Instruction Design

Put general preferences such as spelling in [account instructions](https://support.claude.com/en/articles/10185728-use-claude-s-personalization-features), client-specific requirements in Project instructions, and this week's deadline in the individual request. Test a normal case and an exception. Resolve conflicts and keep source text distinct from instructions.

## 5.4 Configuration Lifecycle and Degradation

Trace each symptom to a layer. A retired rate suggests a stale source. Another client's terminology suggests remembered context or mixed files. Rounding changes after a Skill release call for a comparison with the prior version. An inconsistent format may reflect conflicting instructions. Change one variable at a time, rerun known cases and notify users of affected outputs. Assign an owner and review date.

### Domain 5 checklist

- Can I distinguish a standing instruction, a reference and a reusable procedure?
- Can I verify the latest revision of connected material?
- Can I test for drift in a Skill, instruction, knowledge source or memory independently?

# Domain 6 — Responsible Use, Data Protection, and Governance (17%)

## 6.1 Use-Case Appropriateness

Classify the proposal as appropriate, appropriate with safeguards, or inappropriate. Document the reason under the [Anthropic Usage Policy](https://www.anthropic.com/legal/aup) and internal rules. Before enabling a third-party Skill or connector, assess its publisher, scripts, data destinations and permissions.

For example, having Claude recommend rejecting an applicant involves a high-risk employment decision. A qualified reviewer must be able to change the recommendation before use, and the person affected must be told that AI contributed. Asking Claude only to word a decision already made by a recruiter is different. Check the precise scope, exclusions and any additional organizational requirements.

## 6.2 Data Protection in Practice

Classify data, confirm authorization and minimize it **before upload**. Remove identifying text and inspect combinations of rare attributes. Check hidden sheets and free-text notes before analysis. If policy requires de-identification, review the transformed file in an approved environment before sharing. Incognito, project access and training settings do not authorize uploading prohibited data.

Compare [consumer](https://privacy.claude.com/en/articles/10023580-is-my-data-used-for-model-training) and [commercial](https://privacy.claude.com/en/articles/7996868-is-my-data-used-for-model-training) terms. Commercial inputs and outputs are excluded from training by default. Explicit feedback can be treated differently. Raw Google connector data and text pasted into a conversation can also have different treatment.

## 6.3 Policy, Ethics, and Diligence

If a clear approval rule is being missed, investigate training and enforcement. If the policy never addressed the tool, pause affected work and have the policy owner define the rule. Report potential exposures through the incident process. Check who may be excluded by biased inputs, what users are told and how people can challenge a decision.

### Domain 6 checklist

- Can I classify a use case by impact, reversibility, and reviewability?
- Can I minimize or anonymize sensitive data before use?
- Do I know where policy, approvals, and incident procedures live?
- Can I analyze fairness and transparency beyond minimum compliance?

# Lessons from the official samples

The December guide illustrates three decisions in Section 7.

1. **Domain 2** — Open original sources to check quoted language and figures. Remove or flag unsupported claims before external delivery.
2. **Domain 5** — If both prices and client terminology drift, inspect knowledge and saved memories independently.
3. **Domain 6** — Where only de-identified data is permitted, inspect narrative comments as well as obvious identifiers before uploading.

# Four-week study plan

## Week 1 — Prompting and products

- Study Domains 1 and 3.
- Rewrite ten real work requests using the prompt contract.
- Perform one task in chat, one in a Project, and one as an artifact; explain why each surface fits.
- Compare a simple task across available model tiers using the same quality rubric.

## Week 2 — Evaluation and governance

- Spend most time on Domains 2 and 6.
- Fact-check five Claude outputs against primary sources.
- Build a review checklist and identify where approval must occur.
- Map your organization's approved tools, data classes, and escalation path.

## Week 3 — Workflows and knowledge

- Study Domains 4 and 5.
- Map one current business process end to end.
- Configure a Project with curated sources, durable instructions, an approved Skill and representative tests. Connect an authorized source and practice reviewing, correcting and deleting test memories.
- Draft a stakeholder update containing measured value, limitations, and residual risk.

## Week 4 — Diagnose failures and rehearse

- Reproduce a failed report and isolate the problem in the prompt, source, Skill version or memory. Re-run the same case after correcting it.
- Complete 70 questions in 120 minutes. Read how many responses each item requests. The simulator scores multiple selections all-or-nothing.
- Review every miss against the source. Practice one weak skill at a time before the next timed attempt.

# Registration and retake policies

- Confirm eligibility and language in the [certification FAQ](https://anthropic-partners.skilljar.com/page/faq-certifications). Candidates need a recognized partner email and must be at least 18. Confirm English or Japanese availability for your appointment.
- Register through [Partner Academy](https://anthropic-partners.skilljar.com/claude-certified-associate-foundations-certification), verify your name against an unexpired government photo ID, then continue to Pearson for scheduling and checkout. Obtain approval for accommodations before scheduling.
- Cancel or reschedule at least **one hour** before an online OnVUE appointment or **48 hours** before a test-center appointment. Missing the deadline or appointment forfeits the fee.
- Allow about 135 minutes including check-in and instructions. The exam is closed book. Translation tools and copying or sharing exam content are prohibited.
- Up to four attempts per exam in a rolling year. Wait 14, 30 and 90 days after successive failures. A fee applies to each attempt.
- Submit result appeals to Pearson within 14 days of the exam. Renew on time with a free, unproctored assessment unless Anthropic requires a full retest. A lapsed credential requires a full paid exam.

# Practice bank and sources

The 822 items include 758 public records from [CertSafari](https://www.certsafari.com/anthropic/claude-certified-associate-foundations) remapped to the current blueprint with targeted corrections, 55 questions from [Amey Thakur’s Claude Certifications](https://github.com/Amey-Thakur/CLAUDE-CERTIFICATIONS) and nine original Ravn scenarios. All 21 skills are represented. Older IDs remain stable for saved practice history, so their prefixes can reflect earlier domains.

Use the bank to rehearse reasoning and locate weak objectives. Do not treat a third-party answer key as authority; when an answer conflicts with the official guide, Anthropic documentation, or a primary source, follow the authoritative source and report the discrepancy.

## Primary references

- [Official CCAO-F Exam Guide, Version 1.1](https://cc.sj-cdn.net/instructor/34hhd92iyp94a0gtbr15cy5jk/public/1798161305/Claude_Certified_Associate_-_Foundations_Exam_Guide_Updated_Dec_7.pdf)
- [Create and manage Claude Projects](https://support.claude.com/en/articles/9519177-how-can-i-create-and-manage-projects)
- [RAG for Projects](https://support.claude.com/en/articles/11473015-retrieval-augmented-generation-rag-for-projects)
- [Artifacts](https://support.claude.com/en/articles/17153992-what-are-artifacts-and-how-do-i-use-them)
- [Anthropic Privacy Center](https://privacy.claude.com/)

**Last reviewed:** December 31, 2026.

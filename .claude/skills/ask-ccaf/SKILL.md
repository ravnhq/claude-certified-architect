---
name: ask-ccaf
description: "Answer questions about Claude Certified Architect – Foundations (CCAR-F) exam scope, task statements, preparation, scoring and booking. Use when writing, checking or grading Architect Foundations practice questions, guides, exercises or mock exams. Other certifications have separate blueprints."
argument-hint: "[topic, task ID such as 1.4, report objective such as B4, or chapter such as ch05]"
---

# Architect Foundations study assistant

Use the repository’s current sources. The chapter labels below are shortcuts into those sources. They differ from the chapter numbers in the study guide.

## Choose the evidence

1. **Exam scope and samples.** Open the [CCAR-F blueprint](../../../ccaf/data/blueprint.json). Its `_source` and `_source_url` identify the edition of the [official PDF](../../../ccaf/sources/architect-foundations-exam-guide.pdf) in this checkout. Use that PDF for exact objectives, scenarios, published sample answers and scope boundaries. Check for a newer edition when asked about changes.
2. **Policies.** Use the [certification FAQ](https://anthropic-partners.skilljar.com/page/faq-certifications) and sections 11–16 of the PDF. Distinguish OnVUE and test center deadlines, list fee and checkout price, and study translations and available exam languages. Verify time-sensitive details before giving booking advice.
3. **Practice and explanations.** Read the relevant section of the [English](../../../ccaf/guide_en.md), [Spanish](../../../ccaf/guide_es.md) or [Portuguese](../../../ccaf/guide_pt.md) study guide. Use the requested language for the answer. The [exercise index](../../../ccaf/exercises/README.md) links a worked task to each objective and four further labs. Each exercise cites product documentation and gives observable checks.
4. **Implementation.** Open the official documentation linked in that exercise for the product, runtime and version in the question. Where the PDF and current behavior differ, explain the exam terminology and the implementation separately. Flag unverified details. Cite the source section or task ID supporting the answer.

## Chapter and topic index

| Shortcut | Topic | Where to look |
|---|---|---|
| ch01 | Audience, format, weights, scenarios | PDF §§1–5, blueprint `_exam` and `domains`, guide introduction |
| ch02 | Loops, coordinator, subagents, hooks, gates and sessions | Tasks 1.1–1.7, study guide Domain 1, labs 1.1–1.7 and F1 |
| ch03 | Tool design, error handling, selection, MCP and file tools | Tasks 2.1–2.5, study guide Domain 2 and labs 2.1–2.5 |
| ch04 | Instruction scope, skills, rules, planning and CI | Tasks 3.1–3.6, study guide Domain 3, labs 3.1–3.6, F2 and F3 |
| ch05 | Prompts, structured extraction, validation, batch and review | Tasks 4.1–4.6, study guide Domain 4 and labs 4.1–4.6 |
| ch06 | Context, escalation, recovery, calibration and provenance | Tasks 5.1–5.6, study guide Domain 5, labs 5.1–5.6 and F4 |
| ch07 | Study plan and four preparation exercises | PDF §§7–8, guide Practical Exercises and Preparation Recommendations |
| ch08 | Published samples, distractors and scoring | PDF §§9–10. Locate the exact stem before giving an answer letter. |
| ch09 | Registration, policies, conduct, renewal and support | Certification FAQ, PDF §§11–16 and guide Exam Format |
| ch10 | Scope boundaries | PDF §17 and guide appendix. Distinguish an explicit exclusion from an unlisted topic. |

For a glossary request, locate the term in the study guide and explain its usage in a matching task. For patterns, compare the relevant labs and show the constraint, decision, trade-off and verification step. For a cheatsheet, use the [localized principles](../../../utils/build_cheatsheet.py) with the current blueprint.

## Resolve identifiers and review answers

- A task ID such as `1.4` means the fourth objective in blueprint domain 1. Read the matching task in PDF §6 and the [corresponding exercise](../../../ccaf/exercises/exercise-1-4.md). Use the Domain section of the guide for numeric IDs because the theory chapters use their own numbering.
- A report ID such as `B4` maps through `objective_subdomains` in [report objectives](../../../ccaf/data/objectives.json). Read the same key in [objective guidance](../../../ccaf/data/objective_guidance.json) for an explanation, example and suggested drill.
- A practice ID beginning with `g` identifies a numbered guide question. For `m`, use the corresponding [English](../../../ccaf/data/mock_en.json), [Spanish](../../../ccaf/data/mock_es.json) or [Portuguese](../../../ccaf/data/mock_pt.json) mock record. Check [task mappings](../../../ccaf/data/objective_map.json). For `f` and `ccarf2612-`, look up the full ID and task in the [supplemental English bank](../../../ccaf/data/imported_en.json). Practice IDs are independent of PDF sample numbers.
- When grading, identify the decisive constraint, justify the selected action and explain why the closest alternative falls short. Report ambiguous or outdated keys with the item ID and source. For new material, write original scenarios and verify every option and rationale. Keep live exam items confidential.
- Overall scaled scores determine the official result. Use section percentages to prioritize practice. Never convert a practice percentage into a guaranteed official result or claim the simulator reproduces a live exam form.

## Common version differences

- [Subagents](https://code.claude.com/docs/en/agent-sdk/subagents) and [permissions](https://code.claude.com/docs/en/agent-sdk/permissions) distinguish the guide’s `Task` terminology, the current `Agent` tool, tool availability and preapproval. Check whether a worker starts fresh or inherits a forked conversation.
- [Skills](https://code.claude.com/docs/en/skills) document preapproval through `allowed-tools` and autocomplete through `argument-hint`. Check explicit restrictions and input validation separately. Consult [memory](https://code.claude.com/docs/en/memory) for import depth and rule loading.
- [Parallel tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use) explains model support for forced choice. [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) distinguish JSON responses and strict tool inputs. Validate facts, authorization and ordering in application code.
- [Message Batches](https://platform.claude.com/docs/en/build-with-claude/batch-processing) can expire with unfinished requests. Check each result and account for recovery time when evaluating a deadline.

# Exercise 4.2 — Build a Few-Shot Enhanced Extraction Prompt

**Intermediate · 45 minutes**

[Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) · [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)

1. Create a base extraction prompt with detailed instructions but no examples and test it against 10 documents with varied structures: tables, narrative paragraphs, mixed formats.
   *Why:* Mixed layouts expose brittle assumptions.
   **Check:** Keep an answer key and reserve separate documents for the final check.
2. Record which fields are consistently empty or inconsistent across document structures.
   *Why:* An empty field may be correct.
   **Check:** Separate missing evidence from missed extraction.
3. Write three varied examples with source snippets, target outputs and brief evidence labels.
   *Why:* Clear examples illustrate the intended boundary.
   **Check:** Cover an absent value, an ambiguous label and a table.
4. Re-run the same 10 documents with the few-shot enhanced prompt and compare: empty field rate, format consistency, and extraction accuracy.
   *Why:* The original set measures regressions. Held-out examples test generalization.
   **Check:** Compare against both sets and count fabricated values separately.
5. Document which structural patterns benefit most from few-shot examples and which require different techniques like schema changes.
   *Why:* A schema controls shape but cannot verify source facts.
   **Check:** For each failure, identify an example, schema change or independent check to test.

[Original topic](https://claudecertificationguide.com/learn/4-prompt-engineering/4-2-few-shot-prompting#build-exercise) · [All exercises](README.md)

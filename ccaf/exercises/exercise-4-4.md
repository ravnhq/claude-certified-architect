# Exercise 4.4 — Build a Validation-Retry Loop for Document Extraction

**Advanced · 60 minutes**

[Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) · [Stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons)

1. Define an extraction tool with calculated_total and stated_total fields, a conflict_detected boolean, and detected_pattern fields for tracking which constructs trigger findings.
   *Why:* Source and computed values may legitimately disagree.
   **Check:** Store both totals with supporting fields and a conflict indicator.
2. Implement validation logic that checks: field completeness, numerical consistency (calculated sum matches stated total), enum validity, and date ordering.
   *Why:* Syntactically valid data can still be inconsistent.
   **Check:** Each failed check names the field, observed value and constraint.
3. Build the retry loop: on validation failure, construct a follow-up message containing the original document, the failed extraction, and the specific validation error.
   *Why:* Precise feedback helps repair recoverable mistakes.
   **Check:** Supply only authorized source data. Stop at a defined retry limit.
4. Test with 5 documents: 2 with fixable errors (misplaced values, wrong totals) and 3 with unfixable errors (absent information) — verify the loop retries only fixable cases.
   *Why:* Repeated extraction cannot supply absent evidence.
   **Check:** Missing fields are marked unknown or routed for review. An unresolved conflict retains both values.
5. Log detected_pattern data for each finding and analyse which patterns are most frequently dismissed to identify prompt refinement priorities.
   *Why:* Repeated dismissals suggest a rule worth inspecting.
   **Check:** Aggregate by pattern and validate proposed changes on a separate set.

[Original topic](https://claudecertificationguide.com/learn/4-prompt-engineering/4-4-validation-retry-loops#build-exercise) · [All exercises](README.md)

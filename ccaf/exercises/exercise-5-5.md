# Exercise 5.5 — Build a Confidence-Calibrated Review Router

**Advanced · 50 minutes**

[Agent evaluations](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

1. Create a mock extraction system that outputs field-level confidence scores for different document types (invoices, receipts, scanned PDFs, international documents).
   *Why:* Different layouts can fail in different ways.
   **Check:** Use labeled, synthetic fixtures with field values and model scores.
2. Implement accuracy tracking broken down by document type and field segment — not just aggregate metrics.
   *Why:* Aggregate accuracy can conceal a weak segment.
   **Check:** Show correct counts and totals by field and document type.
3. Build a calibration module that takes a labelled validation set (ground truth) and produces calibrated confidence thresholds per field type per document type.
   *Why:* A model’s confidence is a hypothesis about correctness.
   **Check:** Estimate observed accuracy by score band. Check thresholds on held-out data and flag sparse groups.
4. Reserve some review capacity for random audits within every segment, including rare document types.
   *Why:* Reviewing only uncertain records hides confident errors.
   **Check:** A fixed seed reproduces the audit sample and every segment has a known sampling rate.
5. Route the remaining review budget by expected harm, uncertainty and required checks.
   *Why:* A high-cost error can merit review despite high confidence.
   **Check:** For a fixed budget, report review load and missed errors by segment, including the audit sample.

[Original topic](https://claudecertificationguide.com/learn/5-context-management/5-5-human-review-calibration#build-exercise) · [All exercises](README.md)

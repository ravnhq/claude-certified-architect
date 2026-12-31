# Exercise 4.6 — Build a Multi-Pass Code Review System

**Advanced · 60 minutes**

[Agent evaluations](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) · [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)

1. Create a single-pass review prompt and run it against a 10-file mock PR — document instances of inconsistent depth, missed issues, and contradictory findings.
   *Why:* A seeded defect list gives an independent reference.
   **Check:** Record baseline precision, recall and latency.
2. Implement per-file local analysis: iterate over each file with a focused review prompt that examines only that file for bugs, security issues, and logic errors.
   *Why:* A smaller scope can improve local focus.
   **Check:** Each finding includes a precise location and evidence.
3. Implement a cross-file integration pass: feed all per-file findings into a separate prompt that checks for data flow inconsistencies, contradictory findings across files, and API contract violations.
   *Why:* Individual files can look correct despite incompatible contracts.
   **Check:** Check both sides of a deliberately mismatched interface.
4. Assign trial confidence scores and simulate routing to direct feedback or human review.
   *Why:* Self-reported confidence can be misleading.
   **Check:** Keep high-impact findings under review until calibration is established.
5. Compare an independent review against adjudicated labels on held-out findings.
   *Why:* Two models can agree and still be wrong.
   **Check:** Measure accuracy by confidence band and compare the proposed routing policy against reviewer capacity.

[Original topic](https://claudecertificationguide.com/learn/4-prompt-engineering/4-6-multi-pass-review#build-exercise) · [All exercises](README.md)

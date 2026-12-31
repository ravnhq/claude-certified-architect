# Exercise 1.6 — Build a Multi-Pass Code Review Pipeline

**Advanced · 60 minutes**

[Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) · [Agent evaluations](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

1. Create a code review agent that accepts a directory path containing at least 10 source files.
   *Why:* Ten files are a test fixture. Context cost depends on their contents.
   **Check:** Plant matched defects in early and late files and a contract mismatch across two files.
2. Implement a single-pass review that processes all files at once and record the results.
   *Why:* A baseline makes improvements measurable.
   **Check:** Log findings, time, tokens, false alarms and missed defects against the answer key.
3. Implement per-file local analysis passes that produce structured feedback for each file individually (bug count, severity, specific line references).
   *Why:* A local pass can concentrate on one unit.
   **Check:** Each finding cites a file, line and observable failure.
4. Implement a cross-file integration pass that checks for data flow issues, API consistency, and pattern usage consistency across all files.
   *Why:* Some failures only appear between units.
   **Check:** The reviewer can inspect both sides of the contract and cites the mismatched fields.
5. Compare results: document which issues the single-pass review caught versus the multi-pass approach, paying special attention to consistency of analysis depth across all files.
   *Why:* An extra pass costs time and tokens.
   **Check:** Compare recall and false alarms per file alongside latency and token use.
6. Repeat after reversing the file order.
   *Why:* A single miss cannot establish the cause.
   **Check:** Report whether errors track position, file content or run-to-run variation.

[Original topic](https://claudecertificationguide.com/learn/1-agentic-architecture/1-6-task-decomposition#build-exercise) · [All exercises](README.md)

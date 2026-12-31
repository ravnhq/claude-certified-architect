# Exercise 3.6 — Set Up a CI/CD Pipeline with Claude Code

**Advanced · 45 minutes**

[Programmatic mode](https://code.claude.com/docs/en/headless) · [CLI reference](https://code.claude.com/docs/en/cli-reference)

1. Run claude -p in an isolated CI job against a synthetic diff. Disable tools and supply the diff as input.
   *Why:* A bounded review needs no credentials for repository writes.
   **Check:** The job terminates without interactive input. Keep untrusted project configuration outside the job.
2. Add --output-format json and --json-schema to produce structured findings with file, line, severity, and message fields.
   *Why:* The CLI returns a JSON envelope around the schema-constrained result.
   **Check:** Require all finding fields and reject unexpected properties at each object level.
3. Validate structured_output before rendering any draft inline comments.
   *Why:* A refusal or failed job may omit the field. A valid shape can cite a nonexistent line.
   **Check:** A missing result fails visibly. Only findings on changed lines appear in the local preview.
4. Document review conventions in a trusted CLAUDE.md and check whether your CI profile loads it.
   *Why:* An isolated review may run without project instructions.
   **Check:** Supply the approved rubric explicitly if the job cannot see it.
5. Set up two separate Claude Code invocations: one for code generation and an independent one for review (no shared session context).
   *Why:* A separate reviewer can assess the diff without the generator’s prior assumptions.
   **Check:** The second invocation sees only the rubric and relevant artifacts.
6. Implement incremental review: store previous findings, include them in the next review run, and instruct Claude to report only new or still-unaddressed issues.
   *Why:* An updated diff can invalidate prior findings.
   **Check:** Match findings against the current revision and suppress resolved items. Keep publication separate from the exercise.

[Original topic](https://claudecertificationguide.com/learn/3-claude-code-config/3-6-cicd-integration#build-exercise) · [All exercises](README.md)

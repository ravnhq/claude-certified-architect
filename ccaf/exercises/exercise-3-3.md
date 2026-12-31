# Exercise 3.3 — Configure Path-Specific Rules with Glob Patterns

**Intermediate · 30 minutes**

[Memory and rules](https://code.claude.com/docs/en/memory) · [Hooks](https://code.claude.com/docs/en/hooks)

1. Create .claude/rules/testing.md with YAML frontmatter paths: [`"**/*.test.ts"`, `"**/*.test.tsx"`, `"**/*.spec.ts"`] and test conventions (naming, assertions, mocking patterns).
   *Why:* Test files can span many packages.
   **Check:** A valid YAML paths list and three relevant conventions appear in the rule.
2. Create .claude/rules/api-conventions.md with paths: [`"src/api/**/*"`, `"**/routes/**/*"`] and API conventions (response shape, validation, error handling).
   *Why:* The API rule can apply to several directories.
   **Check:** The rule contains only API guidance.
3. Create .claude/rules/terraform.md with paths: [`"terraform/**/*"`, `"**/*.tf"`] and infrastructure conventions.
   *Why:* Infrastructure files can share a rule across packages.
   **Check:** Check that the globs match a sample Terraform file.
4. In a new session, have Claude read a matching test outside src/api and inspect the InstructionsLoaded hook events.
   *Why:* An event identifies which file triggered the rule.
   **Check:** The testing rule loads. The API and Terraform rules remain unused.
5. In another fresh session read an API handler, then a test under src/api.
   *Why:* A single file can match more than one rule.
   **Check:** The handler triggers API guidance and the test adds testing guidance. Do not assume the old instructions disappear.
6. Compare the token footprint when all conventions are in root CLAUDE.md versus split into path-specific rules.
   *Why:* Conditional loading can reduce the cost of unrelated instructions.
   **Check:** Compare /context all for the same initial task with each configuration.

[Original topic](https://claudecertificationguide.com/learn/3-claude-code-config/3-3-path-specific-rules#build-exercise) · [All exercises](README.md)

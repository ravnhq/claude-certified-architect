# Exercise 4.3 — Build a Structured Extraction Tool with JSON Schema

**Intermediate · 45 minutes**

[Strict tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use) · [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) · [Parallel tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use)

1. Define extract_document with strict: true and additionalProperties: false. Require invoice vendor, total and currency. Permit null for missing values and add optional details.
   *Why:* Schema constraints apply to shape. Missing information needs a legitimate representation.
   **Check:** An incomplete fixture can be represented without inventing a vendor or amount.
2. Compare tool_choice auto with a request for a direct JSON answer using output_config.format of type json_schema.
   *Why:* Automatic selection can produce text. A JSON response schema is useful when no action is needed.
   **Check:** Inspect block types. Parse complete JSON responses only after checking stop_reason.
3. On a model supporting forced tools, try tool_choice with type any and disable_parallel_tool_use set to true.
   *Why:* This requests exactly one tool without naming it. Unsupported models can reject the configuration.
   **Check:** A successful tool turn contains one call. Model incompatibility, refusal or truncation are separate outcomes.
4. Use type tool, name extract_document and disable_parallel_tool_use set to true on a compatible model.
   *Why:* A named choice selects the tool. Strict mode validates its inputs.
   **Check:** An application check blocks downstream steps unless the requested extraction completes and passes validation.
5. Test three full invoices and two with missing values.
   *Why:* Schema validity alone cannot establish factual accuracy.
   **Check:** Check each value against source evidence. Missing fields use the specified null or omission policy.

[Original topic](https://claudecertificationguide.com/learn/4-prompt-engineering/4-3-structured-output#build-exercise) · [All exercises](README.md)

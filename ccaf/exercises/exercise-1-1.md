# Exercise 1.1 — Build a Multi-Tool Agent Loop

**Intermediate · 45 minutes**

[Stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons) · [Tool definitions](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools) · [Parallel tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use)

1. Set up two client tools. Multiply two bounded whole numbers and look up a price in a mock catalog.
   *Why:* The calculator needs only a fixed operation on validated numbers.
   **Check:** Each tool declares its name, description and input_schema. A malformed input produces a tool error without running arbitrary code.
2. Branch on stop_reason after each Messages API call.
   *Why:* Text can accompany a tool request.
   **Check:** The loop handles tool_use and end_turn separately and reports refusal, truncation or unexpected stops without executing partial inputs.
3. Preserve the complete assistant content. Execute each valid tool_use and send all tool_result blocks together at the start of the next user message.
   *Why:* A turn can contain several tool calls.
   **Check:** Every request ID has a matching tool_use_id, including failed calls marked is_error. Replay a fixture with two calls to verify the pairing.
4. Handle end_turn and extract the final text blocks.
   *Why:* Even a completed turn can contain no usable answer.
   **Check:** A normal response returns the combined text. A blank result takes an explicit no-answer path.
5. Ask for the cost of three notebooks at the catalog price.
   *Why:* The calculation depends on the price lookup.
   **Check:** Check the call trace against a recorded two-turn tool fixture and verify the total. Record if Claude computes the result itself.
6. Stop after 20 iterations as a safety cap for this lab.
   *Why:* A broken integration may repeat a request indefinitely.
   **Check:** A looping test double triggers a distinct failure. A normal run stops on end_turn.

[Original topic](https://claudecertificationguide.com/learn/1-agentic-architecture/1-1-agentic-loops#build-exercise) · [All exercises](README.md)

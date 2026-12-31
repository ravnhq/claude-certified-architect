# Exercise 4.5 — Design a Batch Processing Strategy

**Intermediate · 45 minutes**

[Message Batches](https://platform.claude.com/docs/en/build-with-claude/batch-processing) · [Stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons)

1. List 5 workflows in a hypothetical organisation and categorise each as blocking (synchronous) or latency-tolerant (batch-eligible) with justification.
   *Why:* A delayed result may block another action.
   **Check:** List each deadline and a fallback if processing is late.
2. Define a batch submission for 20 documents using the Message Batches API format with unique custom_id fields for each document.
   *Why:* Batch results can arrive out of order.
   **Check:** Each request includes custom_id and params. Join results to the original records by ID.
3. Simulate succeeded, errored, canceled and expired outcomes. Include a succeeded message stopped at max_tokens.
   *Why:* Request status and response completeness are separate checks.
   **Check:** Retry only eligible records. Increase output budget for truncation where appropriate, repair invalid requests and keep completed records.
4. Plan for a 30-hour deadline with a 24-hour batch expiration window.
   *Why:* Expiration can leave requests unfinished. It cannot guarantee success.
   **Check:** At most six hours remain for queueing, collection and fallback. Reserve recovery time and route urgent work synchronously.
5. Test five fixtures before expanding to twenty.
   *Why:* Batching a broken prompt multiplies errors.
   **Check:** Document quality and cost against the standard rate. Message Batches discounts standard token charges by 50%.

[Original topic](https://claudecertificationguide.com/learn/4-prompt-engineering/4-5-batch-processing#build-exercise) · [All exercises](README.md)

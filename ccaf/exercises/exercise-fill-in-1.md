# Exercise F1 — Compare Alternatives with --fork-session

**Intermediate · 40 minutes**

[CLI reference](https://code.claude.com/docs/en/cli-reference)

1. Investigate a React rendering issue in a named Claude Code session. Record the session ID and baseline revision.
   *Why:* A shared investigation makes the alternatives comparable.
   **Check:** The transcript contains the component map. The test repository remains unchanged.
2. Run claude --resume SESSION_ID --fork-session twice from the original session. Request a Redux proposal in one fork and a Context API proposal in the other.
   *Why:* A fork creates a new session ID. Files on disk remain shared.
   **Check:** Both forks inherit the investigation and each produces a separate plan without editing files.
3. Test the proposals independently in disposable copies of the same revision.
   *Why:* Separate working copies prevent changes from contaminating the comparison.
   **Check:** Run identical checks and record dependency changes, rendering counts and trade-offs.
4. Select the approach that best meets the stated criteria and retain its results.
   *Why:* Discarding a conversation does not undo edits or API costs.
   **Check:** Verify the chosen diff and test output independently of the other copy.
5. Write three rules for choosing a fork, a resume or a fresh session.
   *Why:* The useful distinction is which prior evidence remains relevant.
   **Check:** Fork to compare alternatives, resume a continuing task after rechecking stale results, or start fresh with a verified handoff.

[Original topic](https://ravnhq.github.io/claude-certified-architect/guides/en.html) · [All exercises](README.md)

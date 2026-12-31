# Exercise F3 — Verify the Four-Hop Limit for CLAUDE.md Imports

**Beginner · 30 minutes**

[Memory and rules](https://code.claude.com/docs/en/memory) · [Hooks](https://code.claude.com/docs/en/hooks)

1. Split a large CLAUDE.md using @./standards/coding-style.md, @./standards/testing.md and @README.md.
   *Why:* Imports organize instructions while still consuming context.
   **Check:** Verify each file loads with /context all or an InstructionsLoaded trace.
2. Verify that a relative @path resolves relative to the file containing the import, not the project root.
   *Why:* Nested imports resolve from the file containing the reference.
   **Check:** A package instruction file can import a sibling without referring to the repository root.
3. Create the chain CLAUDE.md → A.md → B.md → C.md → D.md. Give each file a unique marker.
   *Why:* Current Claude Code documents four import hops, which span five files including the root.
   **Check:** Trace the four imports through D.md in a new session.
4. Have D.md import E.md. Restart with the same working directory.
   *Why:* The fifth hop exceeds the documented limit.
   **Check:** E.md has no load event through that chain. Check that no other file imports it.
5. Import E.md directly from CLAUDE.md and start another session.
   *Why:* A shallow graph makes shared instructions easier to audit.
   **Check:** Every required file now appears in the trace. Keep the longest path within four hops.

[Original topic](https://ravnhq.github.io/claude-certified-architect/guides/en.html) · [All exercises](README.md)

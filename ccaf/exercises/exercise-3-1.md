# Exercise 3.1 — Build a Multi-Level CLAUDE.md Configuration

**Beginner · 30 minutes**

[Memory and rules](https://code.claude.com/docs/en/memory)

1. Create a project-level .claude/CLAUDE.md with universal coding standards: naming conventions, error handling patterns, and a code review checklist.
   *Why:* Shared project conventions belong in version control.
   **Check:** A fresh session at the repository root sees the concise project instructions.
2. Add package-specific conventions in packages/api/CLAUDE.md.
   *Why:* A nested file can load on demand.
   **Check:** A session started at the root receives the additional conventions after reading an API file.
3. Add test conventions to .claude/rules/testing.md with a paths list matching test files.
   *Why:* Rules without paths load globally at project startup.
   **Check:** The test rule loads when Claude reads a matching test.
4. Import @./standards/naming.md from .claude/CLAUDE.md.
   *Why:* Imports resolve from the containing file.
   **Check:** The imported file lives at .claude/standards/naming.md and its conventions are available at startup.
5. Compare /context all before and after reading a package file. Use /memory to open instruction files.
   *Why:* Loaded context and editable file locations answer different questions.
   **Check:** Record which project instructions load at launch and which appear on demand.
6. Move a personal preference to ~/.claude/CLAUDE.md in a disposable profile and compare with a second profile.
   *Why:* Personal preferences should stay separate from team instructions.
   **Check:** The second profile retains project conventions without inheriting the personal preference.

[Original topic](https://claudecertificationguide.com/learn/3-claude-code-config/3-1-claude-md-hierarchy#build-exercise) · [All exercises](README.md)

# Exercise 3.2 — Create Custom Commands and Skills

**Intermediate · 30 minutes**

[Skills](https://code.claude.com/docs/en/skills) · [Claude Code subagents](https://code.claude.com/docs/en/sub-agents) · [Tools reference](https://code.claude.com/docs/en/tools-reference)

1. Create /team-review in .claude/skills/team-review/SKILL.md with a review checklist.
   *Why:* Legacy .claude/commands/ files still work. New skills can bundle supporting files.
   **Check:** The checked-in skill appears in a trusted clone with project settings enabled.
2. Create a personal /brainstorm skill at ~/.claude/skills/brainstorm/SKILL.md with context: fork and agent: Explore.
   *Why:* A forked skill can delegate discovery to the built-in read-only Explore agent.
   **Check:** The skill includes a concrete task and requests a short summary with file paths.
3. Set allowed-tools to Read, Grep and Glob. Compare this to disallowed-tools and the agent’s tools list. Check which tools your platform exposes first.
   *Why:* The guide describes restricted access. Current Claude Code uses allowed-tools for preapproval. Use the agent’s tool set and explicit denies for restrictions.
   **Check:** Explain why adding Read to allowed-tools alone cannot prevent writes. Verify the selected agent’s actual capabilities.
4. Set argument-hint to "[area]" and reference $ARGUMENTS in the skill.
   *Why:* The hint appears in autocomplete. Required input still needs validation.
   **Check:** The hint displays while typing. The skill asks for an area when one is missing.
5. Compare /team-review and /brainstorm in two profiles.
   *Why:* Team and personal skills have different scopes.
   **Check:** Both see the checked-in project skill. Only the first has the personal one.
6. Invoke /brainstorm payments on a synthetic repository.
   *Why:* The discovery trace can consume more context than its conclusions.
   **Check:** The parent receives a short report with file references. Intermediate searches stay in the agent’s context.

[Original topic](https://claudecertificationguide.com/learn/3-claude-code-config/3-2-slash-commands-skills#build-exercise) · [All exercises](README.md)

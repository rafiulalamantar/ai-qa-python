# ADR-0005: Keep one set of rules and skills, and lead other AI tools to it

## Status
Accepted by the project owner (29 Dec 2026).

## Context
The framework was built with Claude Code, but it should work with other AI tools and LLMs too. Every tool looks for its rules and skills in
other places. The rules and skills themselves are plain text.

## Decision
- `CLAUDE.md`, `.claude/skills/` and `.claude/agents/` stay the only place for rules, skills and agents.
- `AGENTS.md` (Codex, GitHub Copilot, Cursor and others) and `GEMINI.md` (Gemini CLI) only lead to them.
- The rules that matter most are checked by scripts, which work the same with every LLM.

## Consequences
- **Good:** one change is valid for every tool, and nothing can get out of date.
- **Bad:** in Codex and Gemini CLI, the skills are not in the list of the tool. The user writes "Follow the skill review-srs".
- **Bad:** a limit such as `allowed-tools` may be ignored by another tool, so `git diff` has to be checked after a review.

## Alternatives considered

| Option | Why not |
|---|---|
| Copy the skills for every tool | The copies get out of date without anybody noticing |
| Links from one folder to the other | Links in Git need special rights on Windows |

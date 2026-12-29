# Instructions for AI tools other than Claude Code

This file is only a signpost, so that every AI tool uses the same rules. Don't copy rules or skills into it.

1. **Rules:** read `CLAUDE.md` first and follow it. It is valid for every AI tool, whatever its name says.
2. **Skills:** when the user names a skill, such as `review-srs` or `/review-srs`, read `.claude/skills/<name>/SKILL.md` and follow it.
   When a task matches a skill in the list in `CLAUDE.md`, use that skill too.
   - `$ARGUMENTS` means the text that the user wrote after the name of the skill.
   - `allowed-tools` at the top of a skill is written for Claude Code. If your tool ignores it, keep to what the skill says you may do.
3. **Agents:** the files in `.claude/agents/` describe reviewers that work independently. If your tool can start a separate agent, give it that file.
   If not, ask the user to open a new chat with: "Act as described in `.claude/agents/<name>.md` and review `<file>`". Don't review your own work
   in the same chat and call it independent.
4. **Browser:** `/run-test-cases` needs the Playwright MCP server. The settings are in `.mcp.json`; `README.md` shows how to add them to your tool.
   `mcp__playwright__browser_click` is the tool `browser_click` of that server.

**Stop at the three gates in `CLAUDE.md` and wait for the user:** the SRS lock, the approval of test cases, and the choice of what to automate.
Never edit a review status, a result or a lock by hand. Only the scripts in `scripts/` write them.

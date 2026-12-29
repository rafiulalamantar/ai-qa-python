"""Checks that every AI tool finds the same rules and skills. Run: python -m pytest scripts/test_framework_files.py"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def read(name: str) -> str:
    return (PROJECT_ROOT / name).read_text(encoding="utf-8")


def test_should_list_every_skill_and_agent_in_the_rules():
    """Other AI tools find our skills and agents only through this list."""
    rules = read("CLAUDE.md")
    skills = [file.parent.name for file in (PROJECT_ROOT / ".claude" / "skills").glob("*/SKILL.md")]
    agents = [file.stem for file in (PROJECT_ROOT / ".claude" / "agents").glob("*.md")]
    assert skills and agents
    assert [name for name in skills if f"`/{name}`" not in rules] == []
    assert [name for name in agents if f"`{name}` subagent" not in rules] == []


def test_should_lead_other_ai_tools_to_the_same_rules():
    assert "CLAUDE.md" in read("AGENTS.md")
    assert "@AGENTS.md" in read("GEMINI.md")
    assert "@CLAUDE.md" in read("GEMINI.md")

#!/usr/bin/env python3
"""Offline structural validator for this skill repository."""

from __future__ import annotations

import json
import re
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "lead-research-orchestration"
SKILL = SKILL_DIR / "SKILL.md"


def fail(message: str) -> None:
    raise SystemExit(f"validation failed: {message}")


def main() -> None:
    if not SKILL.is_file():
        fail("SKILL.md is missing")
    text = SKILL.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        fail("SKILL.md must start with YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end < 0:
        fail("frontmatter closing delimiter is missing")
    frontmatter = text[4:end]
    fields = {}
    for line in frontmatter.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line or line.startswith(" "):
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip().strip('"')
    name = fields.get("name")
    description = fields.get("description")
    if name != SKILL_DIR.name:
        fail("frontmatter name must match the skill directory")
    if not name or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
        fail("invalid skill name")
    if not description or len(description) > 1024:
        fail("description is missing or too long")
    if "research" not in description.lower() or "implement" not in description.lower():
        fail("description must communicate the skill's activation scope")
    for relative in [
        "references/feedback-loop.md",
        "evals/prompts.json",
    ]:
        if not (SKILL_DIR / relative).is_file():
            fail(f"missing referenced resource: {relative}")
    evals = json.loads((SKILL_DIR / "evals/prompts.json").read_text(encoding="utf-8"))
    if len(evals) < 3:
        fail("expected at least three evaluation cases")
    for path in ROOT.rglob("*"):
        if path.is_file() and path.suffix in {".pem", ".key", ".p12"}:
            fail(f"secret-like file found: {path.relative_to(ROOT)}")
    for link in re.findall(r"\]\(([^)]+)\)", text):
        if link.startswith(("http://", "https://", "#")):
            continue
        target = (SKILL_DIR / link).resolve()
        if not target.is_file() or ROOT not in target.parents:
            fail(f"broken relative link: {link}")
    with tempfile.TemporaryDirectory() as destination:
        installed = Path(destination) / "lead-research-orchestration"
        installed.mkdir()
        for relative in ("SKILL.md", "references/feedback-loop.md", "evals/prompts.json"):
            target = installed / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((SKILL_DIR / relative).read_bytes())
            if not target.is_file():
                fail(f"install smoke test failed: {relative}")
    print("skill structure, references, evals, and secret-file checks passed")


if __name__ == "__main__":
    main()

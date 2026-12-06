#!/usr/bin/env python3
"""Lint the public skill catalog: frontmatter, skill ids, and brand copy."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Skill ids and paths stay put so existing installs keep working.
EXPECTED_NAMES = {
    "mcp-setup/SKILL.md": "mcp",
    "skill-creator/SKILL.md": "skill-creator",
    "_template/SKILL.md": "example",
}

HARNESS_PATH = re.compile(r"(?:~)?/?\.harness\b")
STANDARD_HARNESS = "Standard Harness"
CODEGRAFF_WRONG = re.compile(r"\bCodegraff\b")
NANOSANS = re.compile(r"\bNanosans\b")
EM_DASHES = re.compile(r"[\u2013\u2014\u2015]")
LONE_HARNESS = re.compile(r"\bHarness\b")
GENERIC_HARNESS = re.compile(r"\bharness\b", re.IGNORECASE)
FRONTMATTER = re.compile(
    r"\A---\r?\n(?P<fm>.*?)\r?\n---(?:\r?\n|$)",
    re.DOTALL,
)


def skill_files() -> list[Path]:
    return sorted(ROOT.glob("*/SKILL.md"))


def markdown_files() -> list[Path]:
    return sorted(p for p in ROOT.rglob("*.md") if ".git" not in p.parts)


def parse_frontmatter(text: str) -> dict[str, str]:
    match = FRONTMATTER.match(text)
    if not match:
        return {}
    fields: dict[str, str] = {}
    for raw in match.group("fm").splitlines():
        if ":" not in raw:
            continue
        key, val = raw.split(":", 1)
        fields[key.strip()] = val.strip().strip("'\"")
    return fields


def brand_issues(path: Path, text: str) -> list[str]:
    issues: list[str] = []
    masked = HARNESS_PATH.sub("", text).replace(STANDARD_HARNESS, "")
    if LONE_HARNESS.search(masked):
        issues.append(f"{path}: lone Harness product name (use Standard Harness, graff, or the CodeGraff app)")
    if GENERIC_HARNESS.search(masked):
        issues.append(f"{path}: leftover harness product wording")
    if CODEGRAFF_WRONG.search(text):
        issues.append(f"{path}: spell it CodeGraff in prose (codegraff stays in ids, paths, and URLs)")
    if NANOSANS.search(text):
        issues.append(f"{path}: do not write Nanosans in user-facing text")
    if EM_DASHES.search(text):
        issues.append(f"{path}: em dash / en dash (use a period or hyphen)")
    return issues


def main() -> int:
    probe = Path("probe.md")
    assert brand_issues(probe, "the harness discovers")
    assert brand_issues(probe, "open Harness.app")
    assert brand_issues(probe, "for Codegraff")
    assert brand_issues(probe, "em dash — here")
    assert not brand_issues(probe, "by Standard Harness; copy into `.harness/skills`")

    errors: list[str] = []
    found = {p.relative_to(ROOT).as_posix() for p in skill_files()}
    expected = set(EXPECTED_NAMES)
    if found != expected:
        errors.append(f"skill paths changed: expected {sorted(expected)}, found {sorted(found)}")

    for rel, name in EXPECTED_NAMES.items():
        path = ROOT / rel
        if not path.is_file():
            errors.append(f"missing {rel}")
            continue
        text = path.read_text(encoding="utf-8")
        fields = parse_frontmatter(text)
        match = FRONTMATTER.match(text)
        if fields.get("name") != name:
            errors.append(f"{rel}: skill id is {fields.get('name')!r}, expected {name!r}")
        if not fields.get("description"):
            errors.append(f"{rel}: frontmatter needs description")
        if match is None or not text[match.end() :].strip():
            errors.append(f"{rel}: body is empty")

    for path in markdown_files():
        errors.extend(brand_issues(path, path.read_text(encoding="utf-8")))

    if errors:
        print("catalog check failed:")
        for item in errors:
            print(f"  {item}")
        return 1
    print(f"ok: {len(EXPECTED_NAMES)} skills, brand copy clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())

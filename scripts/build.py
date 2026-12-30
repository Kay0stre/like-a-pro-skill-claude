#!/usr/bin/env python3
"""Checks the skill, then builds dist/likeapro.skill for claude.ai.

Usage: python3 scripts/build.py [--check]
"""
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "likeapro"
PACKAGE = ROOT / "dist" / "likeapro.skill"

ALLOWED_KEYS = {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}
MAX_DESCRIPTION = 1024  # limit of the format
MAX_LINES = 500  # beyond this, the skill costs too much context


def parse(text):
    """Returns (header, body). The header only has "key: value" lines."""
    match = re.match(r"---\n(.*?)\n---\n(.*)", text, re.DOTALL)
    if not match:
        raise ValueError("missing --- header")
    header = {}
    for line in match[1].splitlines():
        key, sep, value = line.partition(": ")
        if not sep:
            raise ValueError(f"unreadable header line: {line!r}")
        header[key] = value.strip()
    return header, match[2]


def check(text, folder_name):
    """Returns the list of problems, empty if all is well."""
    try:
        header, body = parse(text)
    except ValueError as error:
        return [str(error)]

    problems = []
    name = header.get("name", "")
    description = header.get("description", "")
    if unknown := set(header) - ALLOWED_KEYS:
        problems.append(f"keys not accepted: {', '.join(sorted(unknown))}")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
        problems.append(f"invalid name: {name!r}")
    if name != folder_name:
        problems.append(f"name {name!r} does not match folder {folder_name!r}")
    if not description:
        problems.append("missing description")
    if len(description) > MAX_DESCRIPTION:
        problems.append(f"description too long: {len(description)} characters")
    if "<" in description or ">" in description:
        problems.append("angle brackets not allowed in the description")
    if ": " in description:
        problems.append("a colon followed by a space breaks the YAML header")
    if not body.strip():
        problems.append("the skill is empty")
    if len(text.splitlines()) > MAX_LINES:
        problems.append(f"more than {MAX_LINES} lines")
    return problems


def build(package=PACKAGE):
    package.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(package, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(SKILL.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(SKILL.parent))
    return package


def main():
    problems = check((SKILL / "SKILL.md").read_text(encoding="utf-8"), SKILL.name)
    for problem in problems:
        print(f"ERROR: {problem}", file=sys.stderr)
    if problems:
        return 1
    print("Skill is valid.")
    if "--check" not in sys.argv[1:]:
        print(f"Package built: {build().relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

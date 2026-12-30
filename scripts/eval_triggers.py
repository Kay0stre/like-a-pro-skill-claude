#!/usr/bin/env python3
"""Checks that Claude starts likeapro at the right time, and only then.

Each request in evals/triggers.json goes to a real Claude Code session, in a
temporary folder and without your personal skills and settings. It needs the
`claude` command, logged in. Warning: these sessions use your quota.

Usage: python3 scripts/eval_triggers.py
"""
import json
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "likeapro"
TIMEOUT = 40  # seconds: the skill is chosen at the very start


def skill_called(stream):
    """True if a line of the JSON stream shows a call to the likeapro skill."""
    for line in stream.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue  # last line cut by the timeout
        if event.get("type") != "assistant":
            continue
        for block in event["message"]["content"]:
            if block.get("type") == "tool_use" and block.get("name") == "Skill":
                if block["input"].get("skill", "").split(":")[-1] == "likeapro":
                    return True
    return False


def run(case):
    """Returns whether the skill was called, or None if the session failed."""
    with tempfile.TemporaryDirectory() as folder:
        shutil.copytree(SKILL, Path(folder, ".claude/skills/likeapro"))
        command = [
            "claude", "-p", case["prompt"],
            "--output-format", "stream-json", "--verbose",
            "--no-session-persistence", "--setting-sources", "project", "--strict-mcp-config",
            "--allowedTools", "Skill",
        ]
        try:
            result = subprocess.run(
                command, cwd=folder, stdin=subprocess.DEVNULL,
                capture_output=True, timeout=TIMEOUT,
            )
            output, failed = result.stdout, result.returncode != 0
        except subprocess.TimeoutExpired as error:
            output, failed = error.stdout or b"", not error.stdout
    called = skill_called(output.decode("utf-8", "replace"))
    return None if failed and not called else called


def main():
    if not shutil.which("claude"):
        print("The `claude` command was not found.", file=sys.stderr)
        return 2
    cases = json.loads((ROOT / "evals/triggers.json").read_text(encoding="utf-8"))
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(run, cases))
    good = 0
    for case, called in zip(cases, results):
        ok = called is case["should_trigger"]
        good += ok
        state = {True: "started", False: "not started", None: "session failed"}[called]
        print(f"{'OK   ' if ok else 'FAIL '} {state:<16} {case['prompt']}")
    print(f"\n{good}/{len(cases)} passed")
    return 0 if good == len(cases) else 1


if __name__ == "__main__":
    sys.exit(main())

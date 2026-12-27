#!/usr/bin/env python3
"""Regenerate the standalone installer from the canonical homelab skill."""
import argparse
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/homelab-infrastructure"
INSTALLER = ROOT / "install-agent-stack.sh"
PREFIX = "HOMELAB_SKILL = "


def bundle():
    files = {}
    for path in sorted(SKILL.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink: {path.name}")
        if path.is_file() and "__pycache__" not in path.parts and path.suffix not in {".pyc", ".pyo"}:
            files[path.relative_to(SKILL).as_posix()] = path.read_text(encoding="utf-8")
    if "SKILL.md" not in files:
        raise ValueError("Skill entry point missing")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    lines = INSTALLER.read_text(encoding="utf-8").splitlines(keepends=True)
    matches = [i for i, line in enumerate(lines) if line.startswith(PREFIX)]
    if len(matches) != 1:
        raise SystemExit("Expected one embedded homelab skill declaration")
    i = matches[0]
    expected = bundle()
    if args.check:
        if ast.literal_eval(lines[i][len(PREFIX):]) != expected:
            raise SystemExit("Homelab skill bundle is stale; run scripts/embed-homelab-skill.py")
        print("Embedded homelab skill matches canonical files")
    else:
        lines[i] = PREFIX + repr(expected) + "\n"
        INSTALLER.write_text("".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()

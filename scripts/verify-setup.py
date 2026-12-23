#!/usr/bin/env python3
"""Zero-dependency setup & repo integrity verifier for Orchestration System by Jang."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED_CORE_FILES = (
    "SKILL.md",
    "SETUP.md",
    "orchestration-config.template.md",
    "references/dispatch-contract.md",
    "references/worker-preamble.md",
    "references/runtime-adapters.md",
    "references/provider-notes.md",
)

REQUIRED_CONFIG_SECTIONS = (
    "## Scope",
    "## Runtime",
    "## Models and routing",
    "## Work",
    "## Precedence",
    "## Approval gates",
)

# Fragmented patterns avoid matching self-check literals in leak scanners.
SECRET_PATTERNS = (
    ("private-key", re.compile("-----BEG" + r"IN (?:[A-Z0-9]+ )*PRIVATE KEY-----")),
    ("aws-access-key", re.compile(r"(?:AK" + r"IA|AS" + r"IA)[A-Z0-9]{16}")),
    ("github-token", re.compile(r"gh[pousr]_" + r"[A-Za-z0-9]{20,}|github_" + r"pat_[A-Za-z0-9_]{20,}")),
    ("openai-like-key", re.compile(r"sk-" + r"(?:proj-)?[A-Za-z0-9_-]{20,}")),
    ("google-api-key", re.compile(r"AI" + r"za[A-Za-z0-9_-]{30,}")),
)

# Every template placeholder opens a bullet's value: "- Label: <...>" or "- <...>".
# Web links (<https://...>) and HTML comments in that position are not placeholders.
PLACEHOLDER = re.compile(r"^[ \t]*[-*][ \t]+(?:[^<\n]*:[ \t]*)?(<(?!https?://|!--)[^>\n]+>)", re.M)


def strip_code(text: str) -> str:
    text = re.sub(r"```[\s\S]*?```", "", text)
    return re.sub(r"`[^`\n]+`", "", text)


def check_repo(repo: Path) -> list[str]:
    errors: list[str] = []
    for rel in REQUIRED_CORE_FILES:
        if not (repo / rel).is_file():
            errors.append(f"missing core file: {rel}")

    skill_path = repo / "SKILL.md"
    if skill_path.is_file():
        skill = skill_path.read_text(encoding="utf-8", errors="replace")
        if "## Binding invariants" not in skill:
            errors.append("SKILL.md missing '## Binding invariants' section")
        else:
            inv_block = skill.split("## Binding invariants", 1)[1].split("## Before the first dispatch", 1)[0]
            nums = re.findall(r"^(\d+)\.\s+\*\*", inv_block, re.M)
            if nums != [str(i) for i in range(1, 13)]:
                errors.append(f"SKILL.md expected 12 numbered invariants, got {nums}")
    return errors


def check_secrets(text: str, label: str, errors: list[str]) -> None:
    for name, rx in SECRET_PATTERNS:
        if rx.search(text):
            errors.append(f"{label} contains credential-like pattern ({name})")


def check_config(config_path: Path) -> list[str]:
    errors: list[str] = []
    if not config_path.is_file():
        return [f"missing config file: {config_path}"]

    text = config_path.read_text(encoding="utf-8", errors="replace")
    check_secrets(text, str(config_path.name), errors)

    for section in REQUIRED_CONFIG_SECTIONS:
        if section not in text:
            errors.append(f"{config_path.name} missing required section '{section}'")

    cleaned = strip_code(text)
    placeholders = PLACEHOLDER.findall(cleaned)
    if placeholders:
        errors.append(f"{config_path.name} has unfilled placeholder(s): {placeholders[:5]}")
    return errors


def check_pointer(pointer_path: Path) -> list[str]:
    errors: list[str] = []
    if not pointer_path.is_file():
        return [f"missing pointer file: {pointer_path}"]

    text = pointer_path.read_text(encoding="utf-8", errors="replace")
    check_secrets(text, str(pointer_path.name), errors)
    if "SKILL.md" not in text and "orchestration-system-by-jang" not in text:
        errors.append(f"{pointer_path.name} does not reference SKILL.md or orchestration-system-by-jang")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--config", type=Path, default=None)
    parser.add_argument("--pointer", type=Path, default=None)
    parser.add_argument("--repo-only", action="store_true", help="Verify repository files only (no config required)")
    args = parser.parse_args(argv)

    repo = args.repo.expanduser().resolve()
    errors = check_repo(repo)
    checked: dict[str, object] = {"repo": str(repo), "repo_only": args.repo_only}

    if not args.repo_only:
        config_path = (args.config or (repo / "orchestration-config.md")).expanduser().resolve()
        checked["config"] = str(config_path)
        errors.extend(check_config(config_path))

    if args.pointer is not None:
        pointer_path = args.pointer.expanduser().resolve()
        checked["pointer"] = str(pointer_path)
        errors.extend(check_pointer(pointer_path))

    checked["error_count"] = len(errors)
    checked["errors"] = errors
    status = "VERIFY_OK" if not errors else "VERIFY_FAIL"
    print(f"{status} {json.dumps(checked)}")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())

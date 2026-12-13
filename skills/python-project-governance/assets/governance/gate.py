from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from dataclasses import dataclass

from locations import ROOT, folders

STAGES = ("commit", "push", "ci")


@dataclass(frozen=True)
class Check:
    key: str
    stage: str
    rule: str
    why: str
    argv: tuple[str, ...]


def script(name: str, *args: str) -> tuple[str, ...]:
    return (sys.executable, "-B", f"governance/{name}.py", *args)


catalog: tuple[Check, ...] = (
    Check(
        "paths",
        "commit",
        "Portable tracked paths",
        "Case folding can overwrite a file",
        script("checks", "paths"),
    ),
    Check(
        "artifacts",
        "commit",
        "Keep local state out of Git",
        "A checkout must start clean",
        script("checks", "artifacts"),
    ),
    Check(
        "discovery",
        "commit",
        "Unique test definitions",
        "Python silently replaces an earlier test",
        script("checks", "discovery"),
    ),
    Check(
        "syntax",
        "push",
        "Compile tracked Python",
        "Rarely imported modules can break at startup",
        script("checks", "syntax"),
    ),
)


if folders() or (ROOT / "governance/nodes.json").exists():
    catalog += (
        Check(
            "mandatory",
            "commit",
            "Run every protected case",
            "Partial selection can hide a regression",
            script("mandatory"),
        ),
    )


def validate(checks: tuple[Check, ...]) -> None:
    seen: set[str] = set()
    if not checks:
        raise ValueError("Empty governance catalog")
    for row in checks:
        if not re.fullmatch("[a-z][a-z0-9-]*", row.key) or row.key in seen:
            raise ValueError(f"Invalid or duplicate check {row.key!r}")
        if row.stage not in STAGES or not row.rule.strip() or not row.why.strip():
            raise ValueError(f"Incomplete policy for {row.key}")
        if not row.argv or not all(arg.strip() for arg in row.argv):
            raise ValueError(f"Missing command for {row.key}")
        seen.add(row.key)


def main() -> int:
    validate(catalog)
    parser = argparse.ArgumentParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--list", action="store_true")
    mode.add_argument("--stage", choices=STAGES)
    mode.add_argument("--check", choices=[row.key for row in catalog])
    args = parser.parse_args()
    if args.list:
        for row in catalog:
            stages = ",".join(STAGES[STAGES.index(row.stage) :])
            print(f"{row.key:22} {stages:16} {row.rule}. {row.why}.")
        return 0
    if not __debug__ or os.getenv("PYTHONOPTIMIZE") or os.getenv("PYTEST_ADDOPTS"):
        parser.error("Run without optimization or ambient pytest options")
    selected = [
        row
        for row in catalog
        if (
            row.key == args.check
            if args.check
            else STAGES.index(row.stage) <= STAGES.index(args.stage)
        )
    ]
    if not selected:
        parser.error("No checks selected")
    for row in selected:
        print(f"[{row.key}] {row.rule}. {row.why}.", flush=True)
        if subprocess.run(row.argv, cwd=ROOT).returncode:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

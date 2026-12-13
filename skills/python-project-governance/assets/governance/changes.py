"""Run from a protected checkout with explicit base and head commit IDs."""

import os
import re
import subprocess
import sys
from pathlib import PurePosixPath

IMPLEMENTATION_ROOTS = {"src", "packages", "libs", "tests"}


def category(path: str) -> str:
    p = PurePosixPath(path)
    if (
        p.parts[0] == "governance"
        or ("tests", "governance") in zip(p.parts, p.parts[1:], strict=False)
        or set(p.parts)
        & {
            "lint",
            ".github",
            ".claude",
            ".gitlab",
            ".githooks",
        }
        or p.suffix == ".pth"
        or p.name
        in {
            "conftest.py",
            ".importlinter",
            "Makefile",
            "mypy.ini",
            ".mypy.ini",
            "setup.py",
            "uv.toml",
            "sitecustomize.py",
            "usercustomize.py",
            "governance.py",
            ".importlinter.toml",
            "noxfile.py",
            "Jenkinsfile",
            "pyproject.toml",
            "uv.lock",
            "pytest.ini",
            ".pytest.ini",
            "pytest.toml",
            ".pytest.toml",
            "setup.cfg",
            "tox.ini",
            "ruff.toml",
            ".ruff.toml",
            ".pre-commit-config.yaml",
            "pyrightconfig.json",
            "sgconfig.yml",
            "AGENTS.md",
            "CLAUDE.md",
            ".gitlab-ci.yml",
            ".gitattributes",
            ".gitmodules",
            "CODEOWNERS",
            ".coveragerc",
            ".gitignore",
        }
    ):
        return "G"
    if path == "README.md" or (p.parts[0] == "docs" and p.suffix == ".md"):
        return "N"
    if p.parts[0] in IMPLEMENTATION_ROOTS or path == "app.py":
        return "I"
    return "G"


def classify(base: str, head: str) -> int:
    for rev in (base, head):
        if not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", rev):
            raise ValueError("Expected full commit IDs")
        subprocess.run(["git", "cat-file", "-e", rev + "^{commit}"], check=True)
    data = subprocess.check_output(
        [
            "git",
            "diff",
            "--no-renames",
            "--no-ext-diff",
            "--no-textconv",
            "--ignore-submodules=none",
            "--name-only",
            "-z",
            base,
            head,
            "--",
        ]
    )
    groups: set[str] = set()
    for raw in data.split(b"\0"):
        if raw:
            path = os.fsdecode(raw)
            group = category(path)
            print(group, ascii(path))
            groups.add(group)
    if {"G", "I"} <= groups:
        print("Mixed change requires a scoped owner exception")
        return 3
    if "G" in groups:
        print("Governance review required")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(classify(*sys.argv[1:]))

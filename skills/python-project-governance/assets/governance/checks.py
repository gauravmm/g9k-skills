from __future__ import annotations

import ast
import collections
import os
import subprocess
import sys
import unicodedata
from pathlib import Path


def tracked() -> list[Path]:
    data = subprocess.check_output(["git", "ls-files", "--cached", "-z"])
    files = [Path(os.fsdecode(p)) for p in data.split(b"\0") if p]
    if not files:
        raise SystemExit("Stage the project files before running the gate")
    return files


def check(kind: str, files: list[Path]) -> list[str]:
    errors: list[str] = []
    seen: dict[str, Path] = {}
    for path in files:
        if kind == "paths":
            for part in (path, *path.parents):
                key = unicodedata.normalize("NFC", str(part)).casefold()
                other = seen.setdefault(key, part)
                if other != part:
                    errors.append(f"Checkout collision {other!r} / {part!r}")
        elif kind == "artifacts":
            if (
                set(path.parts)
                & {
                    ".venv",
                    "__pycache__",
                    ".pytest_cache",
                    ".ruff_cache",
                    ".mypy_cache",
                    ".env",
                    ".coverage",
                }
                or path.name.startswith(".coverage.")
                or path.suffix in {".pyc", ".pyo"}
            ):
                errors.append(f"Tracked local state {path!r}")
        elif path.suffix == ".py" and not path.is_symlink():
            if kind == "syntax":
                compile(path.read_bytes(), str(path), "exec")
            elif kind == "discovery" and (
                path.name.startswith("test_") or path.name.endswith("_test.py")
            ):
                tree = ast.parse(path.read_bytes(), str(path))
                for scope in ast.walk(tree):
                    if isinstance(scope, (ast.Module, ast.ClassDef)):
                        names = collections.Counter(
                            item.name
                            for item in scope.body
                            if isinstance(
                                item,
                                (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef),
                            )
                            and item.name.startswith(("test", "Test"))
                        )
                        errors.extend(
                            f"{path} shadows {name}"
                            for name, count in names.items()
                            if count > 1
                        )
    return errors


if __name__ == "__main__":
    kind = sys.argv[1]
    if kind not in ("paths", "artifacts", "syntax", "discovery"):
        raise SystemExit("Unknown check")
    if kind in ("syntax", "discovery"):
        subprocess.run(["git", "diff", "--quiet", "--", "*.py"], check=True)
    failures = check(kind, tracked())
    if failures:
        raise SystemExit("\n".join(failures))

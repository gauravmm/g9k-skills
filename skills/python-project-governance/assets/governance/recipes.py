"""Copy relevant assertions into owner tests and supply real adapters."""

from __future__ import annotations

import ast
import base64
import os
import subprocess
import tempfile
from collections.abc import Callable, Iterable, Mapping
from datetime import date
from pathlib import Path


def unique(names: Iterable[str]) -> None:
    entries = list(names)
    assert entries and all(name.strip() for name in entries)
    assert len(set(entries)) == len(entries), entries


def compatible(required: set[str], available: Iterable[str]) -> None:
    assert required
    missing = required - set(available)
    assert not missing, missing


def authority(actual: Mapping[str, set[str]], allowed: Mapping[str, set[str]]) -> None:
    assert allowed and actual.keys() == allowed.keys()
    for actor, verbs in actual.items():
        assert verbs <= allowed[actor], (actor, verbs - allowed[actor])


def denied(
    attempt: Callable[[], object], effects: list[str], refusal: type[Exception]
) -> None:
    assert refusal is not Exception and not effects
    try:
        attempt()
    except refusal:
        assert not effects, effects
    else:
        raise AssertionError("Forbidden request was accepted")


def replay(
    crash_after_effect: Callable[[str], None],
    restart: Callable[[], Callable[[str], object]],
    effects: list[str],
) -> None:
    assert not effects
    crash_after_effect("retry-1")
    assert len(effects) == 1
    deliver = restart()
    deliver("retry-1")
    assert len(effects) == 1
    deliver("retry-2")
    assert len(effects) == 2


def waiver(owner: str, reason: str, expires: date, today: date) -> None:
    assert owner.strip() and reason.strip()
    assert today < expires, (owner, expires)


def precedence(resolve: Callable[[object], object]) -> None:
    for value in (False, 0, ""):
        actual = resolve(value)
        assert type(actual) is type(value) and actual == value, value


def isolated(create: Callable[[], list[str]]) -> None:
    first = create()
    first.append("private")
    assert "private" not in create()


def private(render: Callable[[str], str]) -> None:
    secret = "PRIVATE-CANARY-4829"
    text = render(secret)
    assert text and secret.casefold() not in text.casefold()
    assert base64.b64encode(secret.encode()).decode() not in text


def fenced(
    render: Callable[[str], str], parse_trusted: Callable[[str], list[str]], attack: str
) -> None:
    assert attack and parse_trusted(attack)
    rendered = render("WITNESS" + attack)
    assert "WITNESS" in rendered and not parse_trusted(rendered)


def limits(pairs: Mapping[str, tuple[int, int]]) -> None:
    assert pairs
    for name, (produced, accepted) in pairs.items():
        assert 0 < produced <= accepted, name


def imports(files: list[Path], forbidden: set[str]) -> None:
    assert files and forbidden and all("." not in name for name in forbidden)
    for path in files:
        for node in ast.walk(ast.parse(path.read_bytes())):
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and not node.level:
                names = [node.module or ""]
            else:
                continue
            for name in names:
                assert name.split(".")[0] not in forbidden, (path, node.lineno, name)


def installed(module: str, python: Path) -> None:
    code = """
import importlib, pathlib, sys, sysconfig
origin = pathlib.Path(importlib.import_module(sys.argv[1]).__file__).resolve()
roots = [pathlib.Path(sysconfig.get_path(key)).resolve() for key in ("purelib", "platlib")]
if not any(origin.is_relative_to(root) for root in roots):
    raise SystemExit(f"unexpected import origin {origin}")
"""
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            [str(python.absolute()), "-I", "-B", "-c", code, module],
            cwd=tmp,
            env={"HOME": tmp, "PATH": os.defpath},
            check=True,
            timeout=30,
        )

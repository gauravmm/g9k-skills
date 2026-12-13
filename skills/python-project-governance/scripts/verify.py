"""Exercise the templates under Git in a disposable checkout."""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def exercise(root: Path) -> None:
    shutil.copytree(ASSETS / "governance", root / "governance")
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("GIT_", "PYTEST_", "PYTHON"))
    }
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)

    def run(*args: str, code: int = 0) -> str:
        result = subprocess.run(args, cwd=root, env=env, capture_output=True, text=True)
        if result.returncode != code:
            raise RuntimeError((args, result.returncode, result.stdout, result.stderr))
        return result.stdout.strip()

    def commit() -> str:
        run("git", "add", "-A")
        run(
            "git",
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=test@example.invalid",
            "commit",
            "-qm",
            "fixture",
        )
        return run("git", "rev-parse", "HEAD")

    run("git", "init", "-q")
    (root / ".gitignore").write_text("__pycache__/\n.pytest_cache/\n")
    base = commit()
    gate = (sys.executable, "governance/gate.py")
    diff = (sys.executable, "-I", "governance/changes.py")
    run(*gate, "--list")
    for stage in ("commit", "push", "ci"):
        run(*gate, "--stage", stage)
    run(*gate, "--check", "unknown", code=2)
    for key, file, text in [
        ("paths", "Governance/case.txt", ""),
        ("artifacts", ".env", ""),
        ("syntax", "broken.py", "return 1"),
        ("discovery", "test_x.py", "def test_a(): pass\ndef test_a(): pass"),
    ]:
        path = root / file
        path.parent.mkdir(exist_ok=True)
        path.write_text(text)
        run("git", "add", "-f", file)
        run(*gate, "--check", key, code=1)
        path.unlink()
        run("git", "add", "-u")
    (root / "governance/owner.txt").write_text("policy")
    policy = commit()
    run(*diff, base, policy, code=2)
    (root / "app.py").write_text("x = 1")
    head = commit()
    run(*diff, policy, head)
    run(*diff, base, head, code=3)
    (root / "src").mkdir()
    (root / "governance/owner.txt").rename(root / "src/moved\nfile")
    run(*diff, head, commit(), code=3)
    if importlib.util.find_spec("pytest") is None:
        print("Install pytest to exercise the optional runner")
        return
    broken = root / "app.py"
    broken.write_text("def bad(:")
    run("git", "add", "app.py")
    broken.write_text("x=1")
    run(*gate, "--check", "syntax", code=1)
    shutil.copyfile(ASSETS / "pytest_hooks.py", root / "conftest.py")
    (root / "pytest.ini").write_text("[pytest]\nmarkers = governance\n")
    folder = root / "governance/tests"
    folder.mkdir()
    module = folder / "test_one.py"
    good = "import pytest\ndef test_one(): pass\n"
    module.write_text(good)
    command = (sys.executable, "governance/mandatory.py")
    node = "governance/tests/test_one.py::test_one"
    (root / "governance/nodes.json").write_text(json.dumps([node]))
    run(sys.executable, "-m", "pytest", "-m", "governance", "-q")
    run(*command, "--preview", "candidate.json")
    if json.loads((root / "candidate.json").read_text()) != [node]:
        raise RuntimeError("Bad inventory")
    run("git", "add", "-A")
    run(*gate, "--stage", "ci")
    run(*command)
    for bad in (
        "pytest.skip()",
        "pytest.xfail()",
        "assert False",
        "pass\ndef test_two(): pass",
    ):
        module.write_text(good.replace("pass", bad))
        run(*command, code=1)
    module.write_text(good)
    sibling = root / "apps/example/tests/governance"
    sibling.mkdir(parents=True)
    twin = sibling / module.name
    twin.write_text(good)
    other = "apps/example/tests/governance/test_one.py::test_one"
    (root / "governance/nodes.json").write_text(json.dumps([other, node]))
    run(*command)
    twin.write_text("class TestMissing:\n    def __init__(self): pass\n" + good)
    run(*command, code=1)
    twin.unlink()
    (root / "governance/nodes.json").write_text(json.dumps([node]))
    (folder / "conftest.py").write_text(
        "def pytest_collection_modifyitems(config, items):\n    config.hook.pytest_deselected(items=[items.pop()])\n"
    )
    module.write_text(good + "def test_other(): pass\n")
    run(*command, code=1)
    (folder / "conftest.py").unlink()
    module.write_text(good)
    (root / "governance/nodes.json").write_text(json.dumps([node, node + "2"]))
    run(*command, code=1)
    run("git", "add", "-A")
    run(*gate, "--stage", "ci", code=1)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        exercise(Path(tmp))
    print("Template checks passed")

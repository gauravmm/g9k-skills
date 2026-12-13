import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def folders() -> list[Path]:
    roots = {ROOT / "governance/tests", ROOT / "tests/governance"}
    data = subprocess.check_output(
        [
            "git",
            "ls-files",
            "-z",
            "--cached",
            "--others",
            "--exclude-standard",
            "--",
            "*.py",
        ],
        cwd=ROOT,
    )
    for raw in data.split(b"\0"):
        parts = Path(os.fsdecode(raw)).parts
        for i in range(len(parts) - 1):
            if parts[i : i + 2] == ("tests", "governance"):
                roots.add(ROOT.joinpath(*parts[: i + 2]))
                break
    return sorted(path for path in roots if path.is_dir())

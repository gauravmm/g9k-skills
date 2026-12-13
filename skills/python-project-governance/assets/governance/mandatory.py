"""Optional pytest runner. Invoke from the checkout root."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import pytest
from locations import folders

INVENTORY = Path("governance/nodes.json")


class Audit:
    def __init__(self) -> None:
        self.collected: list[str] = []
        self.passed: list[str] = []
        self.rejected: list[str] = []

    def pytest_deselected(self, items: list[pytest.Item]) -> None:
        self.rejected.extend(item.nodeid for item in items)

    def pytest_collection_finish(self, session: pytest.Session) -> None:
        self.collected = sorted(item.nodeid for item in session.items)
        self.rejected.extend(
            item.nodeid
            for item in session.items
            if item.get_closest_marker("xfail") is not None
        )

    def pytest_collectreport(self, report: pytest.CollectReport) -> None:
        if report.skipped or report.failed:
            self.rejected.append(report.nodeid)

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        if not report.passed or hasattr(report, "wasxfail"):
            self.rejected.append(report.nodeid)
        elif report.when == "call":
            self.passed.append(report.nodeid)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", type=Path)
    args = parser.parse_args()
    if not __debug__ or os.getenv("PYTEST_ADDOPTS") or os.getenv("PYTEST_PLUGINS"):
        parser.error("Run without optimization or ambient pytest selection")
    files = sorted(
        str(path)
        for folder in folders()
        for path in folder.rglob("*.py")
        if path.name.startswith("test_") or path.name.endswith("_test.py")
    )
    if not files:
        parser.error("No governance test modules")
    sys.path.insert(0, str(Path.cwd()))
    audit = Audit()
    status = pytest.main(
        [
            "-o",
            "addopts=",
            "-p",
            "no:testmon",
            "--strict-markers",
            "--import-mode=importlib",
            "-W",
            "error::pytest.PytestCollectionWarning",
            "--rootdir=.",
            "-q",
            *files,
        ],
        plugins=[audit],
    )
    ids = audit.collected
    if (
        status
        or audit.rejected
        or not ids
        or len(set(ids)) != len(ids)
        or sorted(audit.passed) != ids
    ):
        print("Incomplete governance run", audit.rejected)
        return 1
    missing = set(files) - {str(Path(node.split("::")[0]).resolve()) for node in ids}
    if missing:
        print("Empty governance modules", sorted(missing))
        return 1
    if args.preview:
        with args.preview.open("x", encoding="utf8") as out:
            out.write(json.dumps(ids, indent=2) + "\n")
        return 0
    expected = json.loads(INVENTORY.read_text(encoding="utf8"))
    if expected != ids:
        print(
            "Missing",
            sorted(set(expected) - set(ids)),
            "Added",
            sorted(set(ids) - set(expected)),
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

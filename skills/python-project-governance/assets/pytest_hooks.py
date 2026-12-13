"""Merge into the root conftest.py and register the governance marker."""

from pathlib import Path

import pytest
from governance.locations import folders


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    roots = folders()
    for item in items:
        if any(Path(item.path).resolve().is_relative_to(root) for root in roots):
            item.add_marker("governance")

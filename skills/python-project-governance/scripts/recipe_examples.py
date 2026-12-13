"""Run with the skill's assets directory on the module search path."""

from __future__ import annotations

import tempfile
import unittest
from datetime import date
from pathlib import Path

from governance import recipes as r


class Examples(unittest.TestCase):
    def test_authority(self) -> None:
        roles = {"child": {"read"}}
        r.authority(roles, roles)
        self.assertRaises(AssertionError, r.authority, {"child": {"send"}}, roles)
        attempts: list[str] = []

        def refuse() -> None:
            raise PermissionError

        r.denied(refuse, attempts, PermissionError)
        self.assertRaises(
            AssertionError,
            r.denied,
            lambda: attempts.append("send"),
            attempts,
            PermissionError,
        )

    def test_registration(self) -> None:
        r.unique(["a", "b"])
        r.compatible({"a"}, ["a", "new"])
        self.assertRaises(AssertionError, r.unique, ["a", "a"])
        self.assertRaises(AssertionError, r.compatible, {"a"}, ["new"])

    def test_state(self) -> None:
        r.precedence(lambda x: x)
        with self.assertRaises(AssertionError):
            r.precedence(lambda x: x or "default")
        r.isolated(lambda: [])
        shared: list[str] = []
        self.assertRaises(AssertionError, r.isolated, lambda: shared)
        r.limits({"message": (1, 2)})
        self.assertRaises(AssertionError, r.limits, {"message": (2, 1)})
        expiry = date(2026, 2, 1)
        r.waiver("owner", "vendor", expiry, date(2026, 1, 31))
        self.assertRaises(AssertionError, r.waiver, "owner", "vendor", expiry, expiry)

    def test_records(self) -> None:
        def parse(text: str) -> list[str]:
            return ["event"] if "<event>" in text else []

        r.fenced(lambda x: x.replace("<", "&lt;"), parse, "<event>")
        with self.assertRaises(AssertionError):
            r.fenced(lambda x: x, parse, "<event>")
        r.private(lambda _: "error")
        with self.assertRaises(AssertionError):
            r.private(lambda x: x.lower())

    def test_recovery(self) -> None:
        effects: list[str] = []

        def deliver(key: str) -> None:
            if key not in effects:
                effects.append(key)

        r.replay(effects.append, lambda: deliver, effects)
        effects.clear()
        self.assertRaises(
            AssertionError, r.replay, effects.append, lambda: effects.append, effects
        )

    def test_imports(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.py"
            path.write_text("import permitted")
            r.imports([path], {"restricted"})
            path.write_text("from restricted.api import call as alias")
            self.assertRaises(AssertionError, r.imports, [path], {"restricted"})


if __name__ == "__main__":
    unittest.main()

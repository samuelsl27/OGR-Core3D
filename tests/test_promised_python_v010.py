# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T23; RF-16, RF-17): what is promised to the programs is
written, and is what Python offers."""
from __future__ import annotations

import sys

import _promised
import _rust
from _trees import tree
from ogr3d_core import promised

GOOD = '''"""A module."""
from typing import NamedTuple
__all__ = ["LIMIT", "Pair", "add"]
LIMIT = 3
class Pair(NamedTuple):
    """Two."""
    one: int
    two: int
def add(pair: Pair, more: int = 0) -> int:
    """The sum. Raises
    ``ValueError`` if it is
    too long. It has no units."""
    return sum(pair) + more
def internal():
    pass
'''
LISTED = {"small.LIMIT": "int", "small.Pair": "class(one: int, two: int) of tuple",
          "small.add": "(pair: Pair, more: int = 0) -> int\nRaises ``ValueError`` if it is too long."}


def _found(code: str = GOOD, more: dict | None = None) -> list:
    """What is wrong in a small package, against ``LISTED``."""
    with tree({"small/__init__.py": "from __future__ import annotations\n" + code, **(more or {})}) as root:
        sys.path.insert(0, str(root))
        try:
            offered, wrong = _promised.python("small")
        finally:
            sys.path.remove(str(root))
            for name in [name for name in sys.modules if name.split(".")[0] == "small"]:
                del sys.modules[name]
    return wrong + _promised.compare(LISTED, offered)


class TestPython:
    def test_this_repository(self):
        _rust.engine()
        offered, wrong = _promised.python("ogr3d_engine", "ogr3d_core", "ogr3d_gui")
        found = wrong + _promised.compare(promised.load().python, offered)
        assert not found, "\n".join(found)

    def test_the_list_has_what_the_specification_says(self):
        said = promised.load().python
        for name in ("ogr3d_engine.version", "ogr3d_engine.pieces", "ogr3d_engine.probe_table", "ogr3d_core.__version__",
                     "ogr3d_core.promised.load", "ogr3d_core.checks.licence.problems", "ogr3d_core.checks.links.problems",
                     "ogr3d_core.checks.public.problems", "ogr3d_core.checks.qt.problems", "ogr3d_core.checks.verdict.cli"):
            assert name in said, name

    def test_a_good_one(self):
        assert _found() == []

    def test_something_more(self):
        found = _found(GOOD.replace('"add"]', '"add", "internal"]').replace("def internal():", "def internal() -> None:"))
        assert len(found) == 1 and "small.internal is offered and is not in promised.toml" in found[0], found
        assert "() -> None" in found[0], "it says what to write"

    def test_something_less(self):
        assert _found(GOOD.replace('"LIMIT", ', "")) == ["small.LIMIT is in promised.toml and is not offered"]

    def test_what_has_changed(self):
        for before, after in (("more: int = 0", "more: int = 1"), ("more: int = 0) -> int", "more: int = 0) -> float"),
                              ("too long", "too short"), ("The sum. Raises", "Now it raises"), ("two: int", "two: float"),
                              ("LIMIT = 3", "LIMIT = 'a'"), ("Pair, more", "Pair, *, more")):
            found = _found(GOOD.replace(before, after))
            assert len(found) == 1 and " has changed" in found[0], (after, found)

    def test_a_module_that_does_not_say_what_it_offers(self):
        assert _found(more={"small/other.py": "x = 1\n"}) == ["small.other does not say what it offers: it has no __all__"]
        assert _found(more={"small/other.py": "__all__ = []\n", "small/_inside.py": ""}) == []

    def test_a_function_that_does_not_say_what_it_takes_or_gives(self):
        for before, after in (("pair: Pair", "pair"), (") -> int:", "):")):
            assert "small.add does not say the type of " in _found(GOOD.replace(before, after))[0]

    def test_the_methods_of_a_class_too(self):
        found = _found(GOOD.replace("    two: int\n", "    two: int\n    def swap(self) -> Pair:\n        ...\n"))
        assert len(found) == 1 and "small.Pair.swap is offered" in found[0], found

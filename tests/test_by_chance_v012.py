# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T37 and T46; RF-2, RF-39, RF-42, RF-44, RF-51 to RF-53): 500 projects
that are made with orders given by chance, always the same ones, from Python and with nothing
of the window. To save and open them, to undo them to the beginning and do them again, and to
repeat their script in another folder give the same model, and the same steps. The engine
reads the same in all of them, and gives the same fingerprint."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest.mock
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from pathlib import Path

import _by_chance
from _engine_model import data, differences, engine, fingerprints, python
from _notices import caught
from ogr3d_core import fingerprint, orders, project, written
from ogr3d_core.orders import of_notices, of_program


def _a_hundred(first: int) -> tuple[Counter, list[str]]:
    done = subprocess.run([sys.executable, _by_chance.__file__, str(first), str(first + 100)], capture_output=True,
                          encoding="utf-8", stdin=subprocess.DEVNULL, timeout=300)
    assert done.returncode == 0, done.stderr
    found = json.loads(done.stdout)
    assert not found["wrong"], "\n".join(found["wrong"][:3])
    assert found["window"] == []
    count = Counter(found["count"])
    # they have something of everything
    every = {*orders.common(), *of_program(_by_chance.ANCHORS), *of_notices(lambda model: ())}
    assert count["projects"] == 100 and every <= count.keys(), every - count.keys()
    assert count["steps"] > 500 and count["together"] > 50 and count["files"] > 50, count
    return count, found["models"]


@cache
def _five_hundred() -> tuple[Counter, list[str]]:
    # five processes at once: the runner does not split a file, and one after the other is half a minute
    with ThreadPoolExecutor(5) as several:
        found = list(several.map(_a_hundred, range(0, 500, 100)))
    return sum((count for count, _ in found), Counter()), [one for _, models in found for one in models]


class TestFiveHundred:
    def test_all_of_them(self):
        count, _ = _five_hundred()
        assert count["projects"] == 500

    def test_the_engine_reads_the_same_and_gives_the_same_fingerprint(self):
        _, texts = _five_hundred()
        different = set()
        for number, (text, theirs) in enumerate(zip(texts, engine(texts), strict=True)):
            ours = python(text)
            assert ours == data(theirs), f"{number}:\n{differences(ours, data(theirs))}"
            one = written.read(text).model
            assert fingerprints(theirs) == {name: fingerprint.of(one, kept) for name, kept in one.programs.items()}, number
            different.update(fingerprints(theirs).values())
        # not all of them have something of the program, and those that have are not the same
        assert len(texts) == 500 and len(different) > 250, len(different)


class TestThatItSeesIt:
    """The same check, with something that is not right."""

    def _check(self, number: int) -> None:
        with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder:
            _by_chance.check(number, Path(folder))

    def _with_a_file(self) -> int:
        for number in range(1, 50):
            with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder:
                one, went, count = _by_chance.made(number, Path(folder))
                one.close()
                if number % 3 and count["file.bring"] and went[-1].files and not count["file.change"]:
                    return number
        raise AssertionError("none has a file")

    def test_the_same_number_is_the_same_project(self):
        with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder:
            made = [_by_chance.made(3, Path(folder)) for _ in range(2)]
            for one, _, _ in made:
                one.close()
            assert made[0][1:] == made[1][1:] and len(made[0][1]) > 1

    def test_an_order_that_does_not_say_what_it_took_from_outside(self):
        number = self._with_a_file()
        self._check(number)
        perform = orders.perform

        def without_the_day(*given):
            done, said = perform(*given)
            said.data.pop("day", None)
            return done, said

        with unittest.mock.patch.object(orders, "perform", without_the_day):
            assert "the script" in str(caught(self._check, number, error=AssertionError))

    def test_undoing_that_leaves_something(self):
        with unittest.mock.patch.object(project.Project, "undo", lambda one: ()):
            assert "undone" in str(caught(self._check, 1, error=AssertionError))

    def test_the_window_cannot_be_loaded(self):
        assert caught(_by_chance._NoWindow().find_spec, "PySide6.QtCore", error=ModuleNotFoundError).name == "PySide6.QtCore"
        assert _by_chance._NoWindow().find_spec("json") is None

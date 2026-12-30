# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T14; RF-7): a mistake of the engine itself does not close
the program, and two threads can use the engine at the same time."""
from __future__ import annotations

import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from _rust import ENGINE, engine

SCRIPT = f"""
import sys
sys.path.insert(0, {str(ENGINE / "python")!r})
import ogr3d_engine
from ogr3d_engine import _native
for message in ("the first one", "año 2, «ñ»"):
    try:
        _native.fail_inside(message)
    except Exception as error:
        print(type(error).__name__, error)
    print(ogr3d_engine.probe_table([[1.0], [2.0]]))
"""


class TestFailure:
    def test_it_comes_as_an_ordinary_error_and_the_engine_goes_on(self):
        engine()
        done = subprocess.run([sys.executable, "-X", "utf8", "-c", SCRIPT], capture_output=True, encoding="utf-8",
                              stdin=subprocess.DEVNULL)
        assert done.returncode == 0, done.stderr
        assert done.stdout.splitlines() == [
            "RuntimeError the engine failed inside: the first one", "(2, (3.0,))",
            "RuntimeError the engine failed inside: año 2, «ñ»", "(2, (3.0,))"], done.stdout

    def test_a_wrong_table_is_not_a_failure_of_the_engine(self):
        try:
            engine().probe_table([])
        except ValueError as error:
            assert "failed" not in str(error)
        else:
            raise AssertionError("it took an empty table")


class TestThreads:
    def test_two_at_once_give_the_same_as_one(self):
        probe = engine().probe_table
        some = np.random.default_rng(1)
        tables = [some.normal(size=(200_000, 3)) for _ in range(2)]
        alone = [probe(table) for table in tables]
        together = threading.Barrier(2, timeout=30)

        def many(table):
            together.wait()
            return [probe(table) for _ in range(20)]

        with ThreadPoolExecutor(2) as threads:
            for wanted, said in zip(alone, threads.map(many, tables), strict=True):
                assert said == [wanted] * 20

    def test_two_can_read_the_same_table(self):
        table = np.ones((200_000, 3))
        with ThreadPoolExecutor(2) as threads:
            assert set(threads.map(engine().probe_table, [table] * 20)) == {(200_000, (200_000.0,) * 3)}

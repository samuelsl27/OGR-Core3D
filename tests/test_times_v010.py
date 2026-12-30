# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T33; RF-35): the two times that the specification limits, in the
computer of reference. They run alone, after the rest, and not in GitHub, whose
machines are others."""
from __future__ import annotations

import os
import statistics
import sys
import time
from pathlib import Path

import numpy as np
import pytest
from _rust import engine
from ogr3d_gui import testing

ROOT = Path(__file__).resolve().parents[1]
#: The runner gives these tests a turn of their own, with nothing else running.
SERIAL_LANE = True

OPEN = f"""
import sys
sys.path[:0] = {[str(ROOT / folder) for folder in ("core", "gui", "engine/python")]!r}
from ogr3d_gui.app import Program, run
sys.exit(run(Program("Made Up", "2.0.1", (), {{}}, "Made Up")))
"""


def _median(times: list[float], what: str) -> float:
    """That of all but the first, which finds nothing in memory."""
    print(f"      {what}: {', '.join(f'{one:.4f}' for one in times)} s")
    return statistics.median(times[1:])


class TestTimes:
    def _only_here(self):
        if os.environ.get("GITHUB_ACTIONS"):
            pytest.skip("the times are measured in the computer of reference, and not in GitHub")

    def test_opening_the_window(self):
        self._only_here()
        engine()
        taken = _median([testing.seconds_to_open([sys.executable, "-c", OPEN]) for _ in range(6)], "to open")
        assert taken <= 2.0, taken

    def test_a_million_rows(self):
        self._only_here()
        probe, table, times = engine().probe_table, np.ones((1_000_000, 3)), []
        for _ in range(21):
            before = time.perf_counter()
            probe(table)
            times.append(time.perf_counter() - before)
        assert _median(times, "a million rows") <= 0.020, times


class TestOpening:
    def test_a_program_that_does_not_open_is_told(self):
        try:
            testing.seconds_to_open([sys.executable, "-c", "print('hello')"])
        except RuntimeError as error:
            assert "not drawn" in str(error)
        else:
            raise AssertionError("it said how long it took")

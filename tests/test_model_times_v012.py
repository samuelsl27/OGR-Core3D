# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T49): the six times that the specification limits, with its model of
reference and in its computer. They run alone, after the rest, and not in GitHub, whose
machines are others. The model is made now: its files take 114 MB."""
from __future__ import annotations

import os
import statistics
import subprocess
import tempfile
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path

import _rust
import numpy as np
import pytest
from _programs import ANCHORS
from ogr3d_core import project
from ogr3d_core.project import Project

#: The runner gives these tests a turn of their own, with nothing else running.
SERIAL_LANE = True
#: How many points the terrain has on each side: it is a little more than a million triangles.
SIDE = 708


def _only_here() -> None:
    if os.environ.get("GITHUB_ACTIONS"):
        pytest.skip("the times are measured in the computer of reference, and not in GitHub")


def _height(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """A terrain with slopes of two sizes. It is made up."""
    return 120.0 + 40.0 * np.sin(x / 190.0) * np.cos(y / 230.0) + 1.5 * np.sin(x / 7.0 + y / 11.0)


def _terrain(path: Path) -> None:
    """Its triangles, as an STL in binary: 50 bytes each."""
    x, y = np.meshgrid(np.arange(SIDE) * 1.5, np.arange(SIDE) * 1.5)
    points = np.stack([x, y, _height(x, y)], axis=-1)
    a, b, c, d = points[:-1, :-1], points[:-1, 1:], points[1:, 1:], points[1:, :-1]
    corners = np.concatenate([np.stack([a, b, c], axis=2), np.stack([a, c, d], axis=2)]).reshape(-1, 3, 3)
    normal = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    rows = np.zeros(len(corners), dtype=[("normal", "<f4", 3), ("corners", "<f4", (3, 3)), ("more", "<u2")])
    rows["normal"], rows["corners"] = normal / np.linalg.norm(normal, axis=1)[:, None], corners
    path.write_bytes(bytes(80) + np.uint32(len(rows)).tobytes() + rows.tobytes())


def _cloud(path: Path) -> None:
    """Two million points, 32 bytes each: where they are, and a color."""
    chance = np.random.default_rng(1)
    rows = np.zeros(2_000_000, dtype=[("at", "<f8", 3), ("color", "<u2", 4)])
    x, y = chance.uniform(0.0, 1060.0, (2, len(rows)))
    rows["at"] = np.stack([680000.0 + x, 4160000.0 + y, _height(x, y) + chance.normal(0.0, 0.03, len(rows))], axis=1).round(3)
    rows["color"] = chance.integers(0, 65536, (len(rows), 4))
    path.write_bytes(rows.tobytes())


@contextmanager
def _reference() -> Iterator[tuple[Path, Project]]:
    """200 pieces, 50 materials and 200 rules, with the two files inside."""
    with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as top:
        folder = Path(top)
        _terrain(folder / "terrain.stl")
        _cloud(folder / "cloud.bin")
        with project.new(ANCHORS) as one:
            one.do("project.origin", origin=(680000.0, 4160000.0))
            for name, unit in (("terrain.stl", "m"), ("cloud.bin", "m")):
                one.do("file.bring", path=folder / name, unit=unit)
            for at in range(50):
                one.do("material.add", name=f"Material {at}", unit_weight=17.0 + at / 10, saturated_unit_weight=19.0 + at / 10)
                one.do("material.example_strength", material=f"Material {at}", cohesion=at * 2.0, friction_angle=20.0 + at / 5)
            one.do("piece.add", name="Piece 0", role="terrain", file="terrain.stl")
            for at in range(1, 200):
                one.do("piece.add", name=f"Piece {at}", role="body", material=f"Material {at % 50}")
            for at in range(200):
                one.do("example_anchors.anchor.add", name=f"Anchor {at}", head=(680000.0 + at, 4160000.0, 100.0), steel=f"Material {at % 50}",
                       length=12.0, where={"pieces": [f"Piece {at}"], "dip": (60.0, 90.0), "dip_direction": (350.0, 20.0)})
            model = one.model
            assert [len(model.pieces), len(model.materials), len(one.data["anchors"])] == [200, 50, 200]
            assert [round(file.bytes / 1e6) for file in model.files] == [50, 64]
            yield folder, one


def _taken(work: Callable[[], object], times: int) -> list[float]:
    found = []
    for _ in range(times):
        before = time.perf_counter()
        work()
        found.append(time.perf_counter() - before)
    return found


def _say(what: str, limit: float, taken: float, times: list[float]) -> str | None:
    print(f"      {what}: {taken:.4f} s, of {limit} ({min(times):.4f} to {max(times):.4f})")
    return None if taken <= limit else f"{what}: {taken:.4f} s, and it can be {limit}"


class TestTimes:
    def test_the_six(self):
        _only_here()
        program = _rust.program()
        with _reference() as (folder, one):
            place, wrong = folder / "reference.exa", []

            def look(what: str, limit: float, work: Callable[[], object], times: int = 5) -> None:
                # the first one does not count: it finds nothing in memory
                taken = _taken(work, times + 1)[1:]
                wrong.append(_say(what, limit, statistics.median(taken), taken))

            look("to save it", 2.0, lambda: one.save(place))

            def opened() -> None:
                with project.open(ANCHORS, place) as two:
                    assert two.model == one.model and not two.told

            look("to open it", 1.0, opened)
            look("to read it from the command line", 0.5, lambda: subprocess.run([program, "model", place], check=True, capture_output=True))
            assert one.check().ready
            look("to look at the whole of it", 0.1, one.check, 20)
            copies = [folder / f"cloud {at}.bin" for at in range(6)]
            for at, copy in enumerate(copies):  # each one is another file, for one that is already there is not copied
                copy.write_bytes((folder / "cloud.bin").read_bytes()[:-1] + bytes([at]))
            look("to bring a file of 64 MB", 0.5, lambda: one.do("file.bring", path=copies.pop(), unit="m"))
            given = [order for at in range(50) for order in (
                ("piece.set", {"piece": "Piece 7", "material": f"Material {8 + at % 2}"}), ("material.set", {"material": "Material 9", "unit_weight": 30.0 + at}),
                ("example_anchors.anchor.set", {"anchor": "Anchor 150", "length": 20.0 + at}), ("piece.move", {"piece": "Piece 3", "before": f"Piece {10 + at}"}))]

            def give() -> None:
                order, data = given.pop()
                one.do(order, **data)

            steps = len(one._done)
            for what, work in (("to give an order", give), ("to undo a step", one.undo), ("to do it again", one.redo)):
                taken = _taken(work, 200)
                wrong.append(_say(what, 0.05, max(taken), taken))
            assert len(one._done) == steps + 200 and not given
        assert not any(wrong), "\n".join(filter(None, wrong))

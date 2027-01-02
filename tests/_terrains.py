# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""The formulas that the terrains of the examples come from. They are made up, and only with
sums and products, so that they give the same digits in any computer. Metres."""
from __future__ import annotations

from collections.abc import Callable


def _from_0_to_1(x: float, start: float, end: float) -> float:
    """A step without corners: 3s² - 2s³, where s goes from 0 to 1 between the two."""
    s = min(max((x - start) / (end - start), 0.0), 1.0)
    return s * s * (3.0 - 2.0 * s)


def slope(x: float, y: float) -> float:
    """30 m high in 80 m, which rises a little along it."""
    return 100.0 + 30.0 * _from_0_to_1(x, 680160.0, 680240.0) + 0.02 * (y - 4160300.0)


def cliff(x: float, y: float) -> float:
    """A wall of 40 m in 10 m, over a slope that goes down to a flat place."""
    return 60.0 - 40.0 * _from_0_to_1(x, 20.0, 30.0) - 20.0 * _from_0_to_1(x, 30.0, 110.0) + 0.01 * y


def valley(x: float, y: float) -> float:
    """A slope that gets flat, with the bed of a stream along it."""
    return 20.0 + 120.0 * (1.0 - _from_0_to_1(x, -200.0, 150.0)) + 0.002 * (y - 100.0) * (y - 100.0)


def _written(height: Callable[[float, float], float], x: range, y: range) -> bytes:
    return "".join(f"{one:.1f} {other:.1f} {height(one, other):.2f}\n" for other in y for one in x).encode("ascii")


#: Each file of the examples, as it comes from its formula.
FILES = {
    "ladera.xyz": lambda: _written(slope, range(680100, 680301, 10), range(4160300, 4160451, 10)),
    "escarpe.xyz": lambda: _written(cliff, range(0, 151, 5), range(0, 61, 5)),
    "valle.xyz": lambda: _written(valley, range(-200, 301, 20), range(0, 201, 20)),
}

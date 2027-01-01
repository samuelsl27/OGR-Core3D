# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""The engine that the 3D programs of OpenGeoRock share, compiled from Rust.

Numbers go in and come out as they are, with 64 bits. What a caller gives wrong
is a ``ValueError`` that says what and where, counting from 1. A mistake of the
engine itself is a ``RuntimeError``, and the engine can still be used after it.
"""
from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, NamedTuple

import ogr3d_engine._native as _native  # not "from .": without it, Python would not say what is missing

if TYPE_CHECKING:
    import numpy

__all__ = ["Piece", "model_format", "pieces", "probe_table", "version"]


class Piece(NamedTuple):
    """A piece of the engine: its name, its version and the stamp of the code it
    was compiled from (see ``ogr3d_core.stamp``)."""

    name: str
    version: str
    stamp: str


def version() -> str:
    """The version of the engine, as Rust writes it."""
    return _native.version()


def pieces() -> tuple[Piece, ...]:
    """The pieces it is made of."""
    return tuple(Piece(*piece) for piece in _native.pieces())


def model_format() -> str:
    """What a project can hold, as JSON. It is for ``ogr3d_core``, which reads and
    checks a model with it, as the engine does."""
    return _native.model_format()


def probe_table(table: numpy.ndarray | Sequence[Sequence[float]]) -> tuple[int, tuple[float, ...]]:
    """How many rows ``table`` has, and the sum of each of its columns.

    It is not a calculation of geotechnics, and its numbers have no units: it is
    here to see data go through, until there is a real operation. Raises
    ``ValueError`` if the table is empty, its rows are not all as long, or it has
    something that is not a finite number. While it works, other threads go on."""
    import numpy  # here, so that a window can ask for the version without waiting for it

    if isinstance(table, numpy.ndarray) and table.dtype.kind in "iuf":
        table = table.astype(numpy.float64, copy=False)
    rows, sums = _native.probe_table(table)
    return rows, tuple(sums)

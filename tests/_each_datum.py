# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""Every datum that a project can have, one by one, and the same project with that one
changed: for the tests that look at what each one is for."""
from __future__ import annotations

import contextlib
import copy
import json
import math
from collections.abc import Iterator
from typing import NamedTuple

from ogr3d_core import kinds, written
from ogr3d_core.kinds import Kind
from ogr3d_core.notices import Refused

Way = tuple[str | int, ...]


class Datum(NamedTuple):
    """Where it is, what it is and what it has, which is ``None`` if it is empty."""

    way: Way
    kind: Kind
    value: object

    @property
    def called(self) -> str:
        """Its name, which is the same for all those of a list: ``pieces.*.role``."""
        return ".".join("*" if isinstance(part, int) else part for part in self.way)


def every(said: dict) -> Iterator[Datum]:
    """Each one of a project, as it is in its text, and also those that are empty. A list
    comes too, for it can have more or less."""
    yield from _inside(written.common(), said, (), said)


def _inside(kind: Kind, value: object, way: Way, said: dict) -> Iterator[Datum]:
    if kind.kind == "data" or kind.kind == "is":
        return  # with what is around it
    if kind.kind == "faces" and value is not None:
        yield from _inside(kinds._place("face" if "piece" in value else "rule"), value, way, said)
    elif kind.kind == "record" and value is not None:
        for name, one in kind.fields:
            yield from _inside(one, value.get(name), (*way, name), said)
            if one.kind == "data":
                yield from _inside(kinds.admit(Kind("is"), value["is"], ()), value["data"], (*way, name), said)
    elif kind.kind == "map":
        for name, one in value.items():
            yield from _inside(kind.of, one, (*way, name), said)
    elif kind.kind == "groups":
        for name, one in (value or {}).items():
            yield from _inside(kinds.admit(Kind("is"), said["groups"][name]["is"], ()), one, (*way, name), said)
    else:
        yield Datum(way, kind, value)
        if kind.kind == "list":
            for number, one in enumerate(value or ()):
                yield from _inside(kind.of, one, (*way, number), said)


def changed(said: dict, one: Datum) -> dict | None:
    """The project with another value there, as near as it can be, which a project can have.
    Nothing if there is no other."""
    for value in _others(one.kind, one.value, said):
        with contextlib.suppress(Refused):
            if value is not None:
                kinds.admit(one.kind, value, ())
            elif one.kind.must:
                continue
            new = copy.deepcopy(said)
            at = new
            for part in one.way[:-1]:
                at = at[part]
            at[one.way[-1]] = value
            written.read(json.dumps(new))
            return new
    return None


def _others(kind: Kind, value: object, said: dict) -> Iterator[object]:
    """What could go there and is not what there is."""
    those = {"piece": "pieces", "material": "materials", "file": "files"}
    if kind.kind in those:
        yield from (each["id"] for each in said[those[kind.kind]] if each["id"] != value)
    elif kind.kind == "number":
        yield from (0.25, 1.0, 100.0) if value is None else (math.nextafter(value, way) for way in (math.inf, -math.inf))
    elif kind.kind == "whole":
        yield from (1,) if value is None else (value + 1, value - 1)
    elif kind.kind == "yes_no":
        yield not value
    elif kind.kind == "text":
        yield f"{value or ''}x"
        yield "files/f1_x.xyz"  # where the copy of a file is
    elif kind.kind == "choice":
        yield from (each for each in kind.options if each != value)
    elif kind.kind == "color":
        yield "#010203"
    elif kind.kind == "day":
        yield "2026-12-31"
    elif kind.kind == "sha256":
        yield value[1:] + ("0" if value[0] != "0" else "1")
    elif kind.kind in ("point", "range"):
        size = kind.axes if kind.kind == "point" else 2
        yield [1.0, 2.0, 3.0][:size] if value is None else [*value[:-1], math.nextafter(value[-1], -math.inf)]
    elif kind.kind == "list" and value:
        yield value[:-1]
        yield [*value, value[-1]]
    if value is not None:
        yield None

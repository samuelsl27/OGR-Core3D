# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""The fingerprint of a model for a program: a text that changes if anything changes that
reaches its calculation. With it, it is known whether a result is of the model as it is.

It is the SHA-256 of what counts, each thing with a letter that says what it is:

    n  a number, in its eight bytes        w  a whole number, in eight bytes too
    y  yes        x  no                    t  a text: how many bytes, and those in UTF-8
    l  a list, a point or a range: how many there are, and each one
    r  several data: how many there are, and each one with its name, by the order of them
    p  a piece: its place in the list      -  something that is named and is not there

The bytes of a number go from the lowest to the highest. A material and a file are what
they have, and not where they are. What does not count is left out, and so are what is
empty, what is as it started, and the properties of a material that are of no group of the
program. The engine works it out too, by itself, and the two have to give the same."""
from __future__ import annotations

import hashlib
import struct
from collections.abc import Iterable

from . import kinds, written
from .kinds import Face, Kind
from .model import Model, Program

__all__: list[str] = []  # for this repository only: Project.fingerprint is what is promised

_GONE, _EMPTY = b"-", b"r" + bytes(8)


def of(model: Model, mine: Program) -> str:
    """That of ``model`` for the program that keeps ``mine`` in it."""
    return hashlib.sha256(_Model(model, mine).said()).hexdigest()


class _Model:
    def __init__(self, model: Model, mine: Program) -> None:
        self._model, self._mine = model, mine
        self._places = {one.id: number for number, one in enumerate(model.pieces, 1)}
        self._parts = dict(written.common().fields)
        self._things: dict[str, bytes] = {}

    def said(self) -> bytes:
        # the materials and the files go where they are named
        return self._record([(name, kind) for name, kind in self._parts.items() if name not in ("materials", "files")], self._model)

    def _record(self, fields: Iterable[tuple[str, Kind]], values: object) -> bytes:
        """Those of ``fields`` that count and are not as they started, by their names."""
        found = []
        for name, kind in sorted(fields, key=lambda one: one[0]):
            if _counts(kind) and (one := written.datum(values, name)) not in (None, kind.start) and (said := self._said(kind, one)):
                found.append(_text(name) + said)
        return b"r" + _how_many(found) + b"".join(found)

    def _said(self, kind: Kind, value: object) -> bytes:
        """``value``, in bytes, and none if it is as if it was empty."""
        match kind.kind:
            case "number":
                return _number(value)
            case "whole":
                return b"w" + struct.pack("<q", value)
            case "yes_no":
                return b"y" if value else b"x"
            case "text" | "choice" | "color" | "day" | "sha256":
                return b"t" + _text(value)
            case "point" | "range":
                return _list([_number(one) for one in value])
            case "list":
                return _list([self._said(kind.of, one) for one in value])
            case "piece":
                return b"p" + struct.pack("<Q", self._places[value]) if value in self._places else _GONE
            case "material":
                return self._thing("materials", value)
            case "file":
                return self._thing("files", value)
            case "faces":
                return self._said(kinds._place("face" if isinstance(value, Face) else "rule"), value)
            case "record":
                return self._record(kind.fields, value)
            case "map":  # the programs, and of them only its own
                return self._said(kind.of, self._mine)
            case "data":
                return self._said(self._mine.is_, self._mine.data)
            case "groups":
                those = [(name, self._said(self._model.groups[name].is_, value[name])) for name in sorted(value) if name in self._mine.groups]
                those = [_text(name) + said for name, said in those if said != _EMPTY]
                return b"r" + _how_many(those) + b"".join(those) if those else b""
        raise AssertionError(kind.kind)

    def _thing(self, there: str, identity: str) -> bytes:
        if identity not in self._things:
            one = next((one for one in getattr(self._model, there) if one.id == identity), None)
            self._things[identity] = _GONE if one is None else self._said(self._parts[there].of, one)
        return self._things[identity]


def _counts(kind: Kind) -> bool:
    return kind.counts and (kind.of is None or _counts(kind.of))


def _number(value: float) -> bytes:
    return b"n" + struct.pack("<d", value)


def _text(value: str) -> bytes:
    said = value.encode("utf-8")
    return _how_many(said) + said


def _how_many(those: list[bytes] | bytes) -> bytes:
    return struct.pack("<Q", len(those))


def _list(those: list[bytes]) -> bytes:
    return b"l" + _how_many(those) + b"".join(those)

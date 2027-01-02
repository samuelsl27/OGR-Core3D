# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""What the engine reads of some models, datum by datum, and what Python reads of them, to
compare the two. They are two programs written apart, that only share ``format.json``."""
from __future__ import annotations

import json
import struct
import subprocess
import tempfile
from collections.abc import Iterable
from itertools import zip_longest
from pathlib import Path

import _rust
from ogr3d_core import kinds, written
from ogr3d_core.kinds import Face, Kind, Record
from ogr3d_core.notices import Refused


def engine(models: Iterable[str | bytes], form: dict | None = None) -> list[list[str]]:
    """What the engine says of each one, by lines. ``form`` is what a project can hold, if it
    is not what the engine says."""
    with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as top:
        folder = Path(top, "models")
        folder.mkdir()
        for number, one in enumerate(models):
            (folder / f"{number:06}.json").write_bytes(one if isinstance(one, bytes) else one.encode("utf-8", "surrogatepass"))
        order = [_rust.program("ogr3d-model", "read"), folder]
        if form is not None:
            order.append(Path(top, "format.json"))
            order[-1].write_text(json.dumps(form), encoding="utf-8")
        done = subprocess.run(order, capture_output=True, encoding="utf-8", stdin=subprocess.DEVNULL, timeout=120)
    assert done.returncode == 0, done.stderr
    return [one.removesuffix("\n").split("\n")[1:] for one in f"\n{done.stdout}".split("\n== ")[1:]]


def python(text: str | bytes) -> list[str]:
    """The same lines, from what the core reads: all that the model has."""
    try:
        read = written.read(text)
    except Refused as error:
        return [f"refused: {error}"]
    said = {"format": read.format, "saved_by": Record({"program": read.program, "version": read.version}),
            **{name: kind.value for name, kind in written.common().fields if kind.kind == "fixed"}, **read.model._asdict()}
    return _Lines(read.model.groups).of("", written.common(), Record(said))


class _Lines:
    def __init__(self, groups: Record) -> None:
        self._groups = groups

    def of(self, way: str, kind: Kind, value: object) -> list[str]:
        if value is None:
            return [f"{way} -"]
        if kind.kind in ("list", "point", "range"):
            of = kind.of or kinds.number("length")
            return [f"{way} {len(value)} of them", *(line for at, one in enumerate(value, 1) for line in self.of(f"{way}.{at}", of, one))]
        if kind.kind == "faces":
            kind = kinds._place("face" if isinstance(value, Face) else "rule")
        inside = self._inside(kind, value)
        if inside is None:
            return [f"{way} {_plain(value)}"]
        return [f"{way} each one", *(line for name, one, each in sorted(inside, key=lambda one: one[0])
                                     for line in self.of(f"{way}.{name}", one, each))]

    def _inside(self, kind: Kind, value: object) -> list[tuple[str, Kind, object]] | None:
        """Each thing that is in ``value``, if it has several with their names."""
        if kind.kind == "record":
            return [(name, value.is_ if one.kind == "data" else one, written.datum(value, name)) for name, one in kind.fields]
        if kind.kind == "map":
            return [(name, kind.of, one) for name, one in value.items()]
        if kind.kind == "groups":
            return [(name, self._groups[name].is_, one) for name, one in value.items()]
        if kind.kind == "fixed" and isinstance(value, dict):
            return [(name, kinds.text(), one) for name, one in value.items()]
        if kind.kind == "is":
            return [(name, _A_KIND, one) for name, one in value.fields]
        if kind is _A_KIND:
            says = kinds._SAYS[value.kind].replace("*", "").split()
            several = {"of": _A_KIND, "fields": kinds.Kind("is"), "options": kinds.many(kinds.text()), "start": value}
            return [(name, several.get(name, kinds.text()), value if name == "fields" else getattr(value, name))
                    for name in ("kind", *says, *kinds._ALL_SAY)]
        return None


#: What a datum is, as one more thing to be looked at.
_A_KIND = kinds.Kind("yes_no")


def _plain(value: object) -> str:
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, int):
        return f"w {value}"
    if isinstance(value, float):
        return f"n {struct.pack('>d', value).hex()}"
    return f"t {json.dumps(value, ensure_ascii=False)}"


def data(said: list[str]) -> list[str]:
    """Of what the engine has said, the data of the model."""
    return [line for line in said if line[0] not in "!#"]


def fingerprints(said: list[str]) -> dict[str, str]:
    """And the fingerprint of each program."""
    return dict(line[2:].split(" ") for line in said if line[0] == "#")


def differences(ours: list[str], theirs: list[str]) -> str:
    """Where the two are not the same, the first times: what Python says, and the engine."""
    found = [f"Python: {one}\nengine: {other}" for one, other in zip_longest(ours, theirs, fillvalue="nothing") if one != other]
    return "\n".join([*found[:5], *([f"and {len(found) - 5} more"] if len(found) > 5 else [])])

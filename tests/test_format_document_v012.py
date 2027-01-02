# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T50; RF-34): the document of the format says what ``format.json`` says,
its example can be opened, and its fingerprint comes out following what it explains. The list
of groups has those of the examples."""
from __future__ import annotations

import hashlib
import json
import re
import struct
from collections.abc import Iterator
from pathlib import Path

from _engine_model import engine, fingerprints
from ogr3d_core import examples, fingerprint, form, kinds, written

DOCS = Path(__file__).resolve().parents[1] / "docs"
FORMAT = (DOCS / "formato-del-proyecto.md").read_text(encoding="utf-8")
GROUPS = (DOCS / "grupos-de-propiedades.md").read_text(encoding="utf-8")


def _rows(text: str, heading: str) -> dict[str, list[str]]:
    """The rows of the table that is under a heading, by what there is in their first cell."""
    part = re.search(rf"^#+ {re.escape(heading)}\n(.*?)(?=^#|\Z)", text, re.S | re.M)
    rows = re.findall(r"^\| `([^`]+)` \|(.*)\|$", part[1], re.M) if part else []
    return {name: [cell.strip() for cell in rest.split("|")] for name, rest in rows}


def _records(way: str, kind: dict) -> Iterator[tuple[str, dict]]:
    """Each thing that has several data, by the way to it."""
    if kind["kind"] in ("list", "map"):
        yield from _records(way, kind["of"])
    elif kind["kind"] == "record":
        yield way, kind["fields"]
        for name, one in kind["fields"].items():
            yield from _records(f"{way}.{name}".lstrip("."), one)


def _counts(kind: dict) -> bool:
    return kind["counts"] and ("of" not in kind or _counts(kind["of"]))


def _if_missing(kind: dict) -> str:
    if kind["must"]:
        return "No se abre"
    return "Queda vacío" if kind["start"] in (None, "") else f"`{kind['start']}`"


def _wrong(text: str) -> list[str]:
    """What the document of the format does not say, or says and is not so."""
    said, wrong = form.common(), []
    for way, fields in [*_records("", said["model"]), *(one for name, kind in said["places"].items() for one in _records(name, kind))]:
        rows = _rows(text, f"`{way}`" if way else "Las partes")
        if list(rows) != list(fields):
            wrong.append(f"{way}: {list(rows)}, and it has {list(fields)}")
            continue
        for name, kind in fields.items():
            what, missing, counts = rows[name]
            if missing != _if_missing(kind) or counts != ("Sí" if _counts(kind) else "No"):
                wrong.append(f"{way}.{name}: {missing}, {counts}")
            values = [*kind.get("options", ()), *(kind["value"].values() if isinstance(kind.get("value"), dict) else [kind["value"]] if "value" in kind else ())]
            wrong += [f"{way}.{name}: {one} is missing" for one in values if f"`{one}`" not in what]
    units = {name: row[0] for name, row in _rows(text, "Las magnitudes").items()}
    if units != {name: unit or "Ninguna" for name, unit in said["quantities"].items()}:
        wrong.append(f"quantities: {units}")
    classes = {name: set(re.findall("`([a-z]+)`", row[1])) for name, row in _rows(text, "Las clases de datos").items()}
    if classes != {name: set(says.replace("*", "").split()) for name, says in kinds._SAYS.items()}:
        wrong.append(f"kinds: {classes}")
    return wrong


def _bytes(line: str) -> bytes:
    """A line of the example of the fingerprint, as the document says that it is written."""
    name, letter, rest = re.fullmatch(r' *("[a-z0-9_]+" )?([nwyxtlrp-]) ?(.*)', line).groups()
    text = lambda said: struct.pack("<Q", len(said.encode())) + said.encode()
    what = {"n": lambda: struct.pack("<d", float(rest)), "t": lambda: text(json.loads(rest)), "y": bytes, "x": bytes, "-": bytes}
    return (text(name[1:-2]) if name else b"") + letter.encode() + what.get(letter, lambda: struct.pack("<Q", int(rest)))()


class TestTheFormat:
    def test_it_says_each_datum(self):
        assert not (wrong := _wrong(FORMAT)), "\n".join(wrong)

    def test_what_is_missing_is_told(self):
        for before, after in (("| `saturated_unit_weight` |", "| `other` |"), ("`metric_tonnes`", ""), ("| `mass` | t |", ""), ("| `faces` |", "| `face` |"),
                              ("| `origin` |", "| `gone` |"), ("No se abre | Sí |", "No se abre | No |")):
            assert before in FORMAT and _wrong(FORMAT.replace(before, after, 1)), before

    def test_its_example_is_a_project_as_it_is_written(self):
        text = re.search(r"```json\n(.*?)```", FORMAT, re.S)[1]
        read = written.read(text)
        assert read.model.pieces[1].name == "Suelo" and not read.notices
        assert written.write(read.model, read.program, read.version) == text

    def test_its_fingerprint_comes_out_by_hand(self):
        text = re.search(r"```json\n(.*?)```", FORMAT, re.S)[1]
        by_hand = re.search(r"```text\n(.*?)```", FORMAT, re.S)[1]
        found = hashlib.sha256(b"".join(_bytes(line) for line in by_hand.splitlines())).hexdigest()
        one = written.read(text).model
        assert f"`{found}`" in FORMAT
        assert found == fingerprint.of(one, one.programs["example_slope"]) == fingerprints(*engine([text]))["example_slope"]


class TestTheGroups:
    def _missing(self, text: str) -> list[str]:
        units, missing = form.common()["quantities"], []
        for name, shape in {name: shape for one in examples.ALL for name, shape in one.program.groups.items()}.items():
            rows = _rows(text, f"`{name}`")
            if {each: row[0] for each, row in rows.items()} != {each: units[kind.quantity] or "Ninguna" for each, kind in shape.of.fields}:
                missing.append(name)
        return missing

    def test_those_of_the_examples_are_there(self):
        assert not (missing := self._missing(GROUPS)), missing

    def test_one_that_is_missing_is_told(self):
        assert self._missing(GROUPS.replace("### `example_flow`", "### `example_other`")) == ["example_flow"]
        assert self._missing(GROUPS.replace("| `cohesion` | kPa |", "| `cohesion` | MPa |")) == ["example_strength"]

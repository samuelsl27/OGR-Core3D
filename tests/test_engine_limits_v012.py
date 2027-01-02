# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T45; RF-6, RF-53, RF-57, RF-58): of what an order would not have admitted,
of what a program that is not here keeps and of an earlier version of the format, the engine
says the same as Python. That two things have the same name is only looked at by Python."""
from __future__ import annotations

import json
from collections.abc import Callable

from _engine_model import data, differences, engine, python
from _models import small, version_two
from ogr3d_core import form, model, review, written
from ogr3d_core.notices import Level, Notice

ONE = written.write(small(), "example_slope", "0.1.0")


def _way(one: Notice) -> str:
    # a name is said in one line, whatever it has
    return ", ".join(what if which is None else f"{what} {which}" if isinstance(which, int) else f"{what} «{json.dumps(which, ensure_ascii=False)[1:-1]}»"
                     for what, which in one.where)


def _said(text: str) -> list[str]:
    """What Python says of it, each thing with its name, whether it stops and where."""
    read = written.read(text)
    return sorted(f"{one.name} {str(one.level is Level.STOPS).lower()} {_way(one)}" for one in (*review.impossible(read.model), *read.notices)
                  if one.name != "same_name")


def _same(*texts: str, form: dict | None = None) -> list[list[str]]:
    """What is said of each one, after seeing that the two say it, and read the same."""
    found = []
    for text, theirs in zip(texts, engine(texts, form), strict=True):
        ours = python(text)
        assert ours == data(theirs), f"{text}\n{differences(ours, theirs)}"
        told = sorted(line[2:].split(": ")[0] for line in theirs if line[0] == "!")
        assert told == _said(text), (text, told, _said(text))
        found.append(told)
    return found


def _changed(before: str, after: str) -> str:
    assert ONE.count(before) == 1, before
    return ONE.replace(before, after)


def _with(work: Callable[[dict], object]) -> str:
    said = json.loads(ONE)
    work(said)
    return json.dumps(said)


class TestBeyondItsLimits:
    def test_each_thing_that_python_says(self):
        cases = {
            ('"unit_weight": 19.0', '"unit_weight": -19.0'): ["out_of_limits true materials «Arcilla», unit weight"],
            ('"bytes": 48213', '"bytes": 0'): ["out_of_limits true files «terreno.xyz», bytes"],
            ('"cohesion": 12.0', '"cohesion": -1.0'): ["out_of_limits true materials «Arcilla», groups «example_strength», cohesion"],
            ('"friction_angle": 24.0', '"friction_angle": 90'): ["out_of_limits true materials «Arcilla», groups «example_strength», friction angle"],
            ('"dip": [60.0, 90.0]', '"dip": [90.0, 60.0]'): ["backwards true programs «example_slope», data, supports 1, where, dip"],
            ('"dip": [60.0, 90.0]', '"dip": [-5, 95]'): ["out_of_limits true programs «example_slope», data, supports 1, where, dip"] * 2,
            ('"dip": [60.0, 90.0]', '"dip_direction": [350.0, 10.0]'): [],
            ('"pieces": ["p2"]', '"pieces": ["p2", "p2"]'): ["same_piece_twice true programs «example_slope», data, supports 1, where"],
            ('"pieces": ["p2"]', '"pieces": []'): ["how_many true programs «example_slope», data, supports 1, where, pieces"],
            ('"pieces": ["p2"]', '"pieces": ["p1", "p2", "p1"]'): ["how_many true programs «example_slope», data, supports 1, where, pieces",
                                                                 "same_piece_twice true programs «example_slope», data, supports 1, where"],
            ('"title": "Ladera norte"', '"title": "Ladera\\nnorte"'): ["hidden_letter true project, title"],
            ('"comments": ""', f'"comments": {json.dumps("una\n\totra")}'): [], ('"comments": ""', '"comments": "\\u0007"'): ["hidden_letter true project, comments"],
            ('"author": ""', '"author": "a\u2028b"'): ["hidden_letter true project, author"], ('"author": ""', '"author": "a\u00a0b\u200b"'): [],
            ('"version": "0.1.0"', '"version": "0.1\\n"'): [],  # it is of the file, and not of the model
        }
        said = _same(*(_changed(before, after) for before, after in cases))
        for case, found, expected in zip(cases, said, cases.values(), strict=True):
            assert found == sorted(expected), case

    def test_one_without_a_name(self):
        said = _same(_changed('"name": "Arcilla"', '"name": "  "'), _changed('"name": "Suelo"', f'"name": {json.dumps("\u00a0\u001f")}'), _changed('"name": "Suelo"', '"name": " Suelo "'))
        assert said == [["no_name true materials «m1»"], ["hidden_letter true pieces «p2», name", "no_name true pieces «p2»"], []]

    def test_two_with_the_same_name_are_only_seen_by_python(self):
        text = _changed('"name": "Terreno"', '"name": "SUELO"')
        assert _same(text) == [[]] and [one.name for one in review.impossible(written.read(text).model)] == ["same_name"]


class TestWhatIsNotThere:
    def test_what_names_it(self):
        said = _same(_changed('"pieces": ["p2"]', '"pieces": ["p9"]'), _changed('"material": "m1"}', '"material": "m9"}'),
                     _changed('"file": "f1"}', '"file": "f9"}'), written.write(model.take_out(small(), "p2"), "example_slope", "1"))
        where = "programs «example_slope», data, supports 1, where, pieces 1"
        assert said == [[f"not_there true {where}"], ["not_there true pieces «Suelo», material"], ["not_there true pieces «Terreno», file"],
                        [f"not_there true {where}"]]

    def test_with_its_last_name(self):
        (found,) = engine([written.write(model.take_out(small(), "p2"), "example_slope", "1")])
        assert found[-1].endswith("pieces 1: «Suelo» is not in the project")

    def test_in_a_program_that_nobody_knows(self):
        # the engine knows none: it is told what each thing is next to it
        def other(said: dict) -> None:
            kinds = {"steel": {"kind": "material"}, "from": {"kind": "file"}, "on": {"kind": "list", "of": {"kind": "piece"}}, "at": {"kind": "faces"},
                     "depth": {"kind": "number", "quantity": "length", "above": 0}}
            said["programs"]["example_other"] = {"version": 7, "groups": ["nobody"], "is": {"bolts": {"kind": "list", "of": {"kind": "record", "fields": kinds}}},
                                                 "data": {"bolts": [{"steel": "m5", "from": "f1", "on": ["p1", "p7"]}, {"at": {"piece": "p8", "point": [1, 2, 3]}, "depth": 0}]}}
        where = "programs «example_other», data, bolts"
        assert _same(_with(other)) == [[f"not_there true {where} 1, on 2", f"not_there true {where} 1, steel", f"not_there true {where} 2, at, piece",
                                        f"out_of_limits true {where} 2, depth"]]


class TestEarlierVersions:
    def test_what_is_put_is_said_and_stays_in_the_model(self):
        with version_two():
            said = _same(ONE, ONE.replace('"role": "terrain", ', '"role": "terrain", "hardness": "hard", '),
                         ONE.replace('"role": "', '"hardness": "hard", "role": "'), form=form.common())
            assert said == [["assumed false pieces, hardness"], ["assumed false pieces, hardness"], []]
            (found,) = engine([ONE], form.common())
            assert '.pieces.1.hardness t "soft"' in found and ".materials.1.porosity -" in found
            assert '.assumed.1.what t "pieces.hardness"' in found and ".assumed.1.format w 2" in found

    def test_one_of_the_later_version(self):
        with version_two():
            new = written.write(written.read(ONE).model, "example_slope", "0.2.0")
            assert _same(new, form=form.common()) == [[]]
        assert engine([new]) == [["refused: it is in version 2 of the format, and here they are read up to version 1: it was saved with «example_slope 0.2.0»"]]
        assert python(new)[0].startswith("refused: It is in version 2")

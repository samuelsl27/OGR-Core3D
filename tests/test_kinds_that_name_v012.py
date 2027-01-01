# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T7; RF-29, RF-30, RF-63): the kinds that name something, or that
hold others: a point, a piece, a material, a file, where some faces are, a list and a
record. From any of them it is known which pieces, materials and files it names."""
from __future__ import annotations

import math
from pathlib import Path

import numpy
from _notices import caught, refused
from ogr3d_core import form, kinds, spanish
from ogr3d_core.kinds import Face, Record, Rule

WHERE = (("supports", None),)
SUPPORT = kinds.record({
    "where": kinds.faces(must=True), "length": kinds.number("length", above=0.0), "material": kinds.material(),
    "heads": kinds.many(kinds.point()), "grouted": kinds.yes_no(start=False)})


def _in(kind, value):
    return kinds.admit(kind, value, WHERE)


def _out(kind, value) -> str:
    notice = refused(_in, kind, value)
    return f"{notice.name}: {notice.text()}"


class TestPoint:
    def test_its_coordinates(self):
        assert _in(kinds.point(), (680123.456, 4160789, 52)) == (680123.456, 4160789.0, 52.0)
        assert _in(kinds.point(), numpy.array([1, 2, 3])) == (1.0, 2.0, 3.0)
        for value in ((1, 2), (1, 2, 3, 4), "123", 5, None, {"x": 1, "y": 2, "z": 3}, {1, 2, 3}):
            assert _out(kinds.point(), value).startswith("not_a_point: Supports: "), value
        assert _out(kinds.point(), (1, math.nan, 3)).startswith("not_finite: Supports, y: nan is not")


class TestFaces:
    def test_of_one_piece_or_between_two(self):
        assert _in(kinds.faces(), {"pieces": ["p2"]}) == Rule(("p2",), None, None, None, None)
        assert _in(kinds.faces(), {"pieces": ("p2", "p11")}).pieces == ("p2", "p11")
        for value, name in (([], "how_many"), (["p1", "p2", "p3"], "how_many"), (["p1", "p1"], "same_piece_twice"),
                            ("p1", "not_a_list")):
            assert _out(kinds.faces(), {"pieces": value}).startswith(name), value
        assert "There can be from 1 to 2." in _out(kinds.faces(), {"pieces": []})

    def test_between_which_values(self):
        rule = _in(kinds.faces(), {"pieces": ["p2"], "dip": (60, 90), "dip_direction": (350, 10), "elevation": [-5, 20.5],
                                   "facing": "up"})
        assert rule == Rule(("p2",), (60.0, 90.0), (350.0, 10.0), (-5.0, 20.5), "up")  # 350 to 10 goes through the North
        for name, value, said in (("dip", (90, 60), "backwards"), ("elevation", (1, 0), "backwards"), ("dip", (0, 91), "out_of_limits"),
                                  ("dip_direction", (-10, 10), "out_of_limits"), ("dip", 60, "not_two"), ("dip", (1, 2, 3), "not_two"),
                                  ("facing", "north", "not_an_option"), ("strike", (0, 1), "unknown_field")):
            assert _out(kinds.faces(), {"pieces": ["p2"], name: value}).startswith(f"{said}: "), (name, value)
        assert _in(kinds.faces(), {"pieces": ["p2"], "dip": (0, 0), "dip_direction": (0, 360)}).dip == (0.0, 0.0)

    def test_one_face_is_a_piece_and_a_point(self):
        face = _in(kinds.faces(), {"piece": "p3", "point": (1, 2, 3)})
        assert face == Face("p3", (1.0, 2.0, 3.0))
        for value in ({"piece": "p3"}, {"point": (1, 2, 3)}, {"piece": "p3", "point": (1, 2, 3), "face": 7}, {}, "p3", 7):
            assert _out(kinds.faces(), value), value

    def test_what_has_been_read_can_be_given_back(self):
        for value in ({"pieces": ["p2"], "dip": (60, 90)}, {"piece": "p3", "point": (1, 2, 3)}):
            one = _in(kinds.faces(), value)
            assert _in(kinds.faces(), one) == one
            assert _in(kinds.faces(), kinds.plain(kinds.faces(), one)) == one


class TestListAndRecord:
    def test_a_record(self):
        one = _in(SUPPORT, {"where": {"pieces": ["p2"]}, "length": 12, "material": "m1", "heads": [(0, 0, 0), (1, 1, 1)]})
        assert dict(one) == {"where": Rule(("p2",), None, None, None, None), "length": 12.0, "material": "m1",
                             "heads": ((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), "grouted": False}
        assert _in(SUPPORT, {"where": {"pieces": ["p2"]}})["length"] is None  # empty, and not a zero
        assert _in(SUPPORT, one) == one

    def test_it_says_where_the_wrong_one_is(self):
        supports = kinds.many(SUPPORT)
        good = {"where": {"pieces": ["p2"]}}
        assert _out(supports, [good, {**good, "length": 0}]) == (
            "out_of_limits: Supports 2, length: 0 m is not valid. It can be more than 0 m.")
        assert _out(supports, [{**good, "heads": [(0, 0, 0), (0, 0, "a")]}]).startswith(
            "not_a_number: Supports 1, heads 2, z: «a»")
        assert _out(supports, [{"where": {"pieces": ["p2"], "dip": (0, 91)}}]).startswith("out_of_limits: Supports 1, where, dip: 91°")
        assert _out(supports, [{}]) == "missing_field: Supports 1, where: It is missing. It has to be given."
        assert _out(supports, [{**good, "lenght": 3}]) == (
            "unknown_field: Supports 1: There is no lenght here. It can have: where, length, material, heads, grouted.")
        assert _out(supports, [good, 5]).startswith("not_a_record: Supports 2: 5 ")
        assert _out(supports, good).startswith("not_a_list: Supports: ")

    def test_it_cannot_be_changed(self):
        given = {"where": {"pieces": ["p2"]}, "heads": [[0, 0, 0]]}
        one = _in(SUPPORT, given)
        given["heads"].append([1, 1, 1])
        assert one["heads"] == ((0.0, 0.0, 0.0),)
        assert caught(lambda: one.__setitem__("length", 3.0), error=AttributeError)
        assert isinstance(one, Record) and hash(one) == hash(_in(SUPPORT, one)) and {one: 1}[one] == 1

    def test_how_many(self):
        pair = kinds.many(kinds.whole(), least=2, most=2)
        assert _in(pair, [1, 2]) == (1, 2) and _in(kinds.many(kinds.whole()), []) == ()
        assert _out(pair, [1]) == "how_many: Supports: There are 1. There can be from 2 to 2."

    def test_it_is_written_as_it_goes_in_the_file(self):
        one = _in(SUPPORT, {"where": {"pieces": ["p2"], "facing": "up"}, "length": 12, "heads": [(0, 0, 0)]})
        assert kinds.plain(SUPPORT, one) == {"where": {"pieces": ["p2"], "facing": "up"}, "length": 12.0,
                                             "heads": [[0.0, 0.0, 0.0]], "grouted": False}


class TestNames:
    def test_what_a_datum_names(self):
        load = kinds.record({"on": kinds.faces(), "like": kinds.many(kinds.material()), "from": kinds.file(),
                             "zone": kinds.piece(), "how_many": kinds.whole()})
        said = _in(load, {"on": {"piece": "p7", "point": (0, 0, 0)}, "like": ["m2", "m1", "m2"], "from": "f4", "how_many": 3})
        assert kinds.named(load, said) == {"p7", "m1", "m2", "f4"}
        assert kinds.named(kinds.faces(), _in(kinds.faces(), {"pieces": ["p2", "p1"]})) == {"p1", "p2"}
        assert kinds.named(load, _in(load, {})) == set() and kinds.named(kinds.piece(), None) == set()

    def test_an_identity_is_a_letter_and_a_number(self):
        for kind, good in ((kinds.piece(), "p1"), (kinds.material(), "m12"), (kinds.file(), "f3")):
            assert _in(kind, good) == good
            for value in ("x1", good[0], f"{good[0]}0", f"{good[0]}01", f"{good[0]}1 ", f"{good[0]}1\n", "", 1, None, f"{good[0]}²"):
                assert _out(kind, value).startswith("not_an_identity: "), value

    def test_in_an_order_it_is_the_name(self):
        # who gives the order says how a name is looked for
        seen = []

        def find(what: str, name: object, where: kinds.Where) -> str:
            seen.append((what, name, where))
            return {"Clay": "p2", "Steel": "m1"}[name]

        given = {"where": {"pieces": ["Clay"]}, "material": "Steel"}
        assert kinds.named(SUPPORT, kinds.admit(SUPPORT, given, WHERE, find)) == {"p2", "m1"}
        assert seen == [("piece", "Clay", (*WHERE, ("where", None), ("pieces", 1))), ("material", "Steel", (*WHERE, ("material", None)))]


class TestDescription:
    def test_it_is_written_and_read(self):
        for one in (SUPPORT, kinds.many(SUPPORT, least=1), kinds.point(), kinds.faces(must=True), kinds.file(since=3)):
            assert kinds.read_kind(kinds.write_kind(one), ()) == one

    def test_one_that_a_program_describes_wrong(self):
        for wrong in (lambda: kinds.record({}), lambda: kinds.record({"Dip": kinds.point()}), lambda: kinds.record({"a b": kinds.point()}),
                      lambda: kinds.record({"a": "point"}), lambda: kinds.many(SUPPORT, least=-1), lambda: kinds.many("point"),
                      lambda: kinds.many(SUPPORT, least=1, start=[])):
            assert caught(wrong, error=ValueError)

    def test_each_name_of_the_common_part_has_its_spanish(self):
        names = set()

        def walk(said: dict) -> None:
            for name, one in said.get("fields", {}).items():
                names.add(kinds.label(name))
                walk(one)
            if isinstance(said.get("value"), dict):
                names.update(said["value"])
            if "of" in said:
                walk(said["of"])

        for one in (form.common()["model"], *form.common()["places"].values()):
            walk(one)
        names |= {"x", "y", "z"}
        assert len(names) > 40 and not names - spanish.ES.keys(), names - spanish.ES.keys()
        assert Path(kinds.__file__).is_file()

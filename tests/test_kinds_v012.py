# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T6; RF-33, RF-63): the plain kinds of things that a project holds.
Each one goes in at its limit and not beyond it, and what does not go in says why, and
between which limits it would."""
from __future__ import annotations

import datetime
import math
import struct

import numpy
from _notices import caught, refused
from ogr3d_core import form, kinds
from ogr3d_core.kinds import Kind
from ogr3d_core.notices import Level, Refused

WHERE = (("materials", "Clay"), ("unit weight", None))


def _in(kind: Kind, value: object) -> object:
    return kinds.admit(kind, value, WHERE)


def _out(kind: Kind, value: object) -> str:
    """The name of the notice and what it says, without the place."""
    notice = refused(_in, kind, value)
    assert notice.level is Level.REFUSES and notice.where[:2] == WHERE
    return f"{notice.name}: {notice._replace(where=()).text()}"


class TestNumber:
    def test_at_its_limits_and_beyond(self):
        dip = kinds.number("angle", least=0.0, most=90.0)
        assert _in(dip, 0) == 0.0 and _in(dip, 90.0) == 90.0
        for beyond in (math.nextafter(0.0, -1.0), math.nextafter(90.0, 91.0)):
            assert _out(dip, beyond) == f"out_of_limits: {beyond!r}° is not valid. It can be from 0° to 90°."
        ratio = kinds.number("dimensionless", above=-1.0, below=0.5)
        assert _in(ratio, math.nextafter(-1.0, 0.0)) > -1.0 and _in(ratio, math.nextafter(0.5, 0.0)) < 0.5
        for limit in (-1.0, 0.5):
            assert _out(ratio, limit).endswith("It can be more than -1 and less than 0.5."), limit

    def test_how_its_limits_are_said(self):
        for limits, said in (({}, "any number"), ({"least": 0.0}, "0 kPa or more"), ({"most": 5.0}, "5 kPa or less"),
                             ({"above": 0.0}, "more than 0 kPa"), ({"below": 5.0}, "less than 5 kPa"),
                             ({"above": 0.0, "most": 5.0}, "more than 0 kPa, and 5 kPa or less"),
                             ({"least": 0.0, "below": 5.0}, "0 kPa or more, and less than 5 kPa")):
            assert _out(kinds.number("pressure", **limits), "x").endswith(f" It can be {said}."), limits

    def test_what_is_not_a_complete_number(self):
        weight = kinds.number("unit_weight", least=0.0)
        for value, said in (("1,5", "«1,5»"), ("19.0", "«19.0»"), (None, "None"), (True, "True"), ([19.0], "[19.0]"),
                            (19 + 0j, "(19+0j)")):
            assert _out(weight, value) == (f"not_a_number: {said} is not a number. Write it without quotes, and with a "
                                           "point for the decimals. It can be 0 kN/m³ or more.")
        for value in (math.inf, -math.inf, math.nan, 10**400, 10**5000):
            assert _out(weight, value).startswith("not_finite: "), type(value)

    def test_it_is_said_in_spanish(self):
        said = refused(_in, kinds.number("unit_weight", least=0.0, below=50.0), 60)
        assert said.text("es", {"materials": "materiales", "unit weight": "peso específico"}) == (
            "Materiales «Clay», peso específico: 60 kN/m³ no vale. Puede ser 0 kN/m³ o más, y menos de 50 kN/m³.")

    def test_the_greatest_and_the_smallest_that_fit(self):
        any_one = kinds.number("length")
        for value in (1.7976931348623157e308, -1.7976931348623157e308, 5e-324, 4160789.012):
            assert struct.pack("<d", _in(any_one, value)) == struct.pack("<d", value)

    def test_it_is_always_a_plain_number_and_zero_has_no_sign(self):
        any_one = kinds.number("length")
        for value in (19, numpy.float64(19.0), numpy.int32(19), numpy.float32(19.0)):
            assert type(_in(any_one, value)) is float and _in(any_one, value) == 19.0
        assert math.copysign(1.0, _in(any_one, -0.0)) == 1.0
        assert _out(any_one, numpy.True_).startswith("not_a_number")


class TestWhole:
    def test_at_its_limits_and_beyond(self):
        some = kinds.whole(least=1, most=3)
        assert [_in(some, value) for value in (1, 3, numpy.int64(2))] == [1, 3, 2]
        for value in (0, 4):
            assert _out(some, value) == f"out_of_limits: {value} is not valid. It can be from 1 to 3."
        for value in (1.0, 1.5, "1", True, None, math.inf):
            assert _out(some, value).startswith("not_whole: "), value
        assert _out(kinds.whole(), 0.5) == "not_whole: 0.5 is not a whole number. It can be any whole number."

    def test_the_greatest_that_fits(self):
        # the greatest up to which a number of 64 bits has them all
        assert _in(kinds.whole(), 2**53) == 2**53 and _in(kinds.whole(), -(2**53)) == -(2**53)
        assert _out(kinds.whole(), 2**53 + 1).endswith("It can be from -9007199254740992 to 9007199254740992.")
        assert _out(kinds.whole(least=0), 2**60).endswith("It can be from 0 to 9007199254740992.")


class TestOthers:
    def test_yes_or_no(self):
        assert _in(kinds.yes_no(), True) is True and _in(kinds.yes_no(), numpy.False_) is False
        for value in (0, 1, "yes", None):
            assert _out(kinds.yes_no(), value).startswith("not_yes_no: "), value

    def test_a_text(self):
        one, many = kinds.text(), kinds.text(lines="many")
        for value in ("", "Ladera norte", "a:b*?<>|\"/\\", "año", "año", "斜面 🪨"):
            assert _in(one, value) == value and _in(many, value) == value
        assert _in(many, "one\r\ntwo\n\tthree") == "one\r\ntwo\n\tthree"
        for value in ("one\ntwo", "one\r", "one\ttwo", "one\x00", "one\u2028two", "one\x85"):
            assert _out(one, value).startswith("hidden_letter: "), ascii(value)
        for value in ("one\x00", "one\x1b[0m"):
            assert _out(many, value).startswith("hidden_letter: "), ascii(value)
        assert _out(one, "\ud800").startswith("half_a_letter: ") and _out(many, "a\udfff").startswith("half_a_letter: ")
        for value in (5, None, b"one", ["one"]):
            assert _out(one, value).startswith("not_a_text: "), value

    def test_one_of_several(self):
        role = kinds.choice("layer", "body")
        assert _in(role, "body") == "body"
        assert _out(role, "Body") == "not_an_option: «Body» is not one of the options. It can be: layer, body."
        assert _out(role, 1).startswith("not_an_option: 1 is not")

    def test_a_color(self):
        assert _in(kinds.color(), "#b5835a") == "#b5835a" and _in(kinds.color(), "#B5835A") == "#b5835a"
        for value in ("b5835a", "#b5835", "#b5835a0", "#b5835g", "#b5835a\n", "red", "#١٢٣٤٥٦", 0, None):
            assert _out(kinds.color(), value).startswith("not_a_color: "), value

    def test_a_day(self):
        assert _in(kinds.day(), "2028-02-29") == "2028-02-29"
        assert _in(kinds.day(), datetime.date(2027, 1, 1)) == "2027-01-01"
        for value in ("2027-02-29", "2027-13-01", "2027-1-1", "20270101", "2027-W01-1", "01/01/2027", "0000-01-01",
                      "2027-01-01\n", "٢٠٢٧-01-01", datetime.datetime(2027, 1, 1, 12), 2027, None):
            assert _out(kinds.day(), value).startswith("not_a_day: "), value

    def test_a_long_value_is_cut_when_it_is_said(self):
        assert len(_out(kinds.number("length"), "x" * 5000)) < 250


class TestKind:
    def test_it_is_written_and_read(self):
        for one in (kinds.number("pressure", least=0.0, below=5.0, start=1.0), kinds.whole(most=3, counts=False),
                    kinds.yes_no(start=False), kinds.text(lines="many", must=True), kinds.choice("a", "b", start="b"),
                    kinds.color(), kinds.day(since=2)):
            assert kinds.read_kind(kinds.write_kind(one), WHERE) == one, one
        assert kinds.write_kind(kinds.number("angle", least=0.0)) == {"kind": "number", "quantity": "angle", "least": 0.0}

    def test_all_that_is_in_the_format_is_known(self):
        model = kinds.read_kind(form.common()["model"], (), common=True)
        weight = dict(dict(model.fields)["materials"].of.fields)["unit_weight"]
        assert weight == kinds.number("unit_weight", least=0.0)

    def test_one_that_a_program_describes_wrong(self):
        # it is a mistake of who writes the program, and not of who uses it
        for wrong in (lambda: kinds.number("weight"), lambda: kinds.number("angle", least=1.0, most=0.0),
                      lambda: kinds.number("angle", least=0.0, above=0.0), lambda: kinds.number("angle", most=1.0, below=1.0),
                      lambda: kinds.number("angle", least=0.0, start=-1.0), lambda: kinds.choice(), lambda: kinds.choice("a", "a"),
                      lambda: kinds.choice("a", start="b"), lambda: kinds.text(lines="two"), lambda: kinds.whole(since=0),
                      lambda: kinds.number("angle", least=math.nan)):
            assert not isinstance(caught(wrong, error=ValueError), Refused)

    def test_one_that_is_read_wrong(self):
        for wrong in ({}, {"kind": "numbers"}, {"kind": "number"}, {"kind": "number", "quantity": "weight"}, "number",
                      {"kind": "number", "quantity": "angle", "shown": True}, {"kind": "text", "lines": "one", "least": 1},
                      {"kind": "number", "quantity": "angle", "least": "0"}, {"kind": "choice"}, {"kind": "yes_no", "must": 1},
                      {"kind": "number", "quantity": "angle", "least": 0.0, "start": -1.0}):
            assert refused(kinds.read_kind, wrong, WHERE).name == "unknown_kind", wrong

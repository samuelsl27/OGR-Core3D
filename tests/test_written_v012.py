# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T9 and T10; RF-2 to RF-5, RF-7, RF-33): a model as text, and back.
The same model always gives the same text, and the same text, the same model."""
from __future__ import annotations

import json
import math
import re

from _models import small
from _notices import refused
from ogr3d_core import model, written

#: By hand, from the example of the plan of the specification 002. What does not fit in
#: 120 letters goes in several lines.
SMALL = """{
 "format": 1,
 "saved_by": {"program": "example_slope", "version": "0.1.0"},
 "units": {"length": "m", "force": "kN", "stress": "kPa", "time": "s", "mass": "t", "energy": "kJ", "angle": "deg"},
 "positive": "compression",
 "project": {
  "title": "Ladera norte",
  "author": "",
  "company": "",
  "comments": "",
  "seen_in": "metric_kpa",
  "origin": [680000.0, 4160000.0]
 },
 "last": {"piece": 2, "material": 1, "file": 1},
 "files": [
  {
   "id": "f1",
   "name": "terreno.xyz",
   "inside": "files/f1_terreno.xyz",
   "bytes": 48213,
   "sha256": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
   "day": "2027-01-01",
   "unit": "m",
   "from": [680120.5, 4160310.0],
   "to": [680870.5, 4160990.0]
  }
 ],
 "materials": [
  {
   "id": "m1",
   "name": "Arcilla",
   "color": "#b5835a",
   "unit_weight": 19.0,
   "groups": {"example_drainage": {}, "example_strength": {"cohesion": 12.0, "friction_angle": 24.0}}
  }
 ],
 "pieces": [
  {"id": "p1", "name": "Terreno", "role": "terrain", "file": "f1"},
  {"id": "p2", "name": "Suelo", "role": "layer", "material": "m1"}
 ],
 "gone": [],
 "groups": {
  "example_drainage": {"version": 2, "is": {"drained": {"kind": "yes_no"}}},
  "example_strength": {
   "version": 1,
   "is": {
    "cohesion": {"kind": "number", "quantity": "pressure", "least": 0.0},
    "friction_angle": {"kind": "number", "quantity": "angle", "least": 0.0, "below": 90.0}
   }
  }
 },
 "programs": {
  "example_slope": {
   "version": 1,
   "groups": ["example_drainage", "example_strength"],
   "is": {
    "supports": {
     "kind": "list",
     "of": {"kind": "record", "fields": {"where": {"kind": "faces", "must": true}}},
     "start": []
    }
   },
   "data": {"supports": [{"where": {"pieces": ["p2"], "dip": [60.0, 90.0], "facing": "up"}}]}
  }
 },
 "accepted": [],
 "assumed": []
}
"""


def _write(one: model.Model) -> str:
    return written.write(one, "example_slope", "0.1.0")


class TestWrite:
    def test_it_is_read_by_a_person(self):
        said = _write(small())
        assert said == SMALL, "\n".join(f"{ours!r}\n{theirs!r}" for ours, theirs in zip(said.splitlines(), SMALL.splitlines())
                                        if ours != theirs)

    def test_the_same_model_by_two_ways(self):
        one, other = small(), small(backwards=True)
        assert one == other and list(one.groups) != list(other.groups)
        assert _write(one) == _write(other)

    def test_what_is_empty_is_not_written(self):
        said = json.loads(_write(small()))
        assert "saturated_unit_weight" not in said["materials"][0] and "material" not in said["pieces"][0]
        assert said["materials"][0]["groups"]["example_drainage"] == {}
        empty = written.write(model.empty(), "example_slope", "0.1.0")
        assert "null" not in empty and "null" not in _write(small()) and "origin" not in empty

    def test_only_who_saved_it_changes(self):
        one, other = _write(small()).splitlines(), written.write(small(), "example_rocks", "2.0.0").splitlines()
        assert [ours for ours, theirs in zip(one, other, strict=True) if ours != theirs] == [one[2]]

    def test_a_piece_is_a_line(self):
        # two versions of a project can be compared line by line
        one = small()
        other = model.put(one, one.pieces[1]._replace(name="Limo"))
        assert sum(ours != theirs for ours, theirs in zip(_write(one).splitlines(), _write(other).splitlines(), strict=True)) == 1

    def test_letters_go_as_they_are(self):
        one, title = model.empty(), f'Año «ñ» "a{chr(92)}b" 斜面'
        said = _write(one._replace(project=one.project._replace(title=title, comments="uno\n\tdos")))
        assert "Año «ñ» " in said and "斜面" in said and json.loads(said)["project"]["title"] == title
        assert json.loads(said)["project"]["comments"] == "uno\n\tdos"


def _changed(before: str, after: str) -> str:
    assert SMALL.count(before) == 1, before
    return SMALL.replace(before, after)


def _not_read(text: str | bytes) -> str:
    notice = refused(written.read, text)
    assert notice.text("es") != notice.text() and not re.search(r"\{\w+\}", notice.text("es"))
    return f"{notice.name}: {notice.text()}"


class TestRead:
    def test_it_comes_back_the_same(self):
        for one in (small(), small(backwards=True), model.empty()):
            back = written.read(_write(one))
            assert back.model == one and _write(back.model) == _write(one)
            assert (back.format, back.program, back.version, back.notices) == (1, "example_slope", "0.1.0", ())
        assert written.read(SMALL.encode("utf-8")).model == small()

    def test_a_half_made_one(self):
        # RF-4: with nothing to calculate yet
        one = model.empty()
        one, _ = model.add(one, model.Piece("", "Suelo", "layer", None, None))
        one, _ = model.add(one, model.Material("", "Arcilla", "#b5835a", None, None, model.NO_GROUPS))
        assert written.read(_write(one)).model == one

    def test_numbers_come_back_to_the_last_digit(self):
        one = small()
        for number in (0.1, 5e-324, 1.7976931348623157e308, 1e16, 1e-7, 2 / 3):
            other = model.put(one, one.materials[0]._replace(unit_weight=number))
            assert written.read(_write(other)).model.materials[0].unit_weight == number

    def test_zero_has_no_sign_and_a_whole_number_is_a_number(self):
        for text in ("-0", "-0.0", "0", "0.0", "-0e5"):
            number = written.read(_changed('"unit_weight": 19.0', f'"unit_weight": {text}')).model.materials[0].unit_weight
            assert type(number) is float and number == 0.0 and math.copysign(1.0, number) == 1.0, text
        assert _write(written.read(_changed("19.0", "19")).model) == SMALL

    def test_what_is_empty_can_be_said_to_be(self):
        assert written.read(_changed('"unit_weight": 19.0', '"unit_weight": null')).model.materials[0].unit_weight is None

    def test_an_error_of_writing_says_its_line(self):
        assert _not_read(_changed('"company": "",', '"company": ""')) == (
            "not_well_written: Line 10: It is not well written. "
            "The project is damaged, or has been changed outside the program. Look for an earlier copy.")
        assert _not_read(SMALL[:SMALL.index('"materials"')]).startswith("not_well_written: Line 28: ")
        for text in ("", "{", SMALL + "x", "[" * 200_000):
            assert _not_read(text).startswith("not_well_written: Line "), text[:5]

    def test_a_number_that_does_not_fit(self):
        for text in ("1e999", "-1e999", "NaN", "Infinity", "-Infinity"):
            said = _not_read(_changed("19.0", text))
            assert said.startswith(f"number_not_read: Line 33: {text} is not a number that can be read."), said
        assert _not_read(_changed("48213", "1" * 5000)).startswith("number_not_read: Line 20: 11111")
        # with a mistake of writing after it, or before it, that is what is said
        for text in (_changed("19.0", "1e999").replace('"gone": []', '"gone": ['), _changed("19.0", "1e999")[:-3],
                     _changed("19.0", "1e999").replace("4160310.0", "4160e310.0"), "]1e999", '{"a": 1e999, {'):
            assert _not_read(text).startswith("not_well_written: Line "), _not_read(text)
        # in a text, and not as a number, it is a text
        assert written.read(_changed("Ladera norte", 'NaN 1e999 \\" Infinity')).model.project.title == 'NaN 1e999 " Infinity'

    def test_something_twice(self):
        assert _not_read(_changed('"author": "",', '"author": "",\n  "title": "Otra",')).startswith(
            "written_twice: Line 9: title is written twice.")
        assert _not_read(_changed('"gone": [],', '"gone": [], "pieces": [],')).startswith("written_twice: Line 41: pieces is")
        # the same name in two things is not twice, and a name can be written with its letters escaped
        assert _not_read(_changed('"author": "",', '"author": "", "titl\\u0065": "",')).startswith("written_twice: Line 8: title")

    def test_what_is_not_known(self):
        for before, after, said in (
                ('"author": "",', '"author": "", "site": "Norte",', "unknown_field: Project: There is no site here."),
                ('"gone": [],', '"gone": [], "stages": [],', "unknown_field: There is no stages here."),
                ('"role": "layer"', '"role": "fill"', "not_an_option: Pieces 2, role: «fill» is not"),
                ('"dip": [60.0, 90.0]', '"strike": [0.0, 1.0]', "unknown_field: Programs «example_slope», data, supports 1, where: "),
                ('{"cohesion": 12.0,', '{"c": 12.0,', "unknown_field: Materials 1, groups «example_strength»: There is no c"),
                ('{"kind": "yes_no"}', '{"kind": "maybe"}', "unknown_kind: Groups «example_drainage», is, drained: It is not known"),
                ('"positive": "compression"', '"positive": "tension"', "not_the_same: Positive: «tension» is not what"),
                ('"mass": "t"', '"mass": "kg"', "not_the_same: Units, mass: «kg» is not what it has to be: «t».")):
            assert _not_read(_changed(before, after)).startswith(said), (after, _not_read(_changed(before, after)))

    def test_what_is_of_another_kind_or_is_missing(self):
        for before, after, said in (
                ('"unit_weight": 19.0', '"unit_weight": "19.0"', "not_a_number: Materials 1, unit weight: «19.0»"),
                ('"bytes": 48213', '"bytes": 48213.0', "not_whole: Files 1, bytes: 48213.0"),
                ('"name": "Suelo", ', "", "missing_field: Pieces 2, name: It is missing."),
                ('"id": "p2"', '"id": "2"', "not_an_identity: Pieces 2, id: «2»"),
                ('"material": "m1"}', '"material": "Arcilla"}', "not_an_identity: Pieces 2, material: «Arcilla»"),
                ('"sha256": "0', '"sha256": "G', "not_a_sha256: Files 1, sha256: "),
                ('"groups": {"example_drainage": {}, ', '"groups": {"example_water": {}, ',
                 "group_not_said: Materials 1, groups «example_water»: "),
                ('"piece": 2,', '"piece": 1,', "used_identity: Last, piece: "),
                ('"id": "p2"', '"id": "p1"', "same_identity: Pieces 2, id: p1 is")):
            assert _not_read(_changed(before, after)).startswith(said), (after, _not_read(_changed(before, after)))

    def test_what_a_datum_is_that_nobody_would_write(self):
        # with any of these, what reads the model would stop with a mistake of its own
        def said(is_: object, value: object = None) -> str:
            one = json.loads(SMALL)
            one["programs"]["example_slope"]["is"]["x"] = is_
            if value is not None:
                one["programs"]["example_slope"]["data"]["x"] = value
            return json.dumps(one)

        assert written.read(said({"kind": "point", "axes": 2}, [1, 2])).model.programs["example_slope"].data["x"] == (1.0, 2.0)
        for is_ in ({"kind": "groups"}, {"kind": "map", "of": {"kind": "text"}}, {"kind": "is"}, {"kind": "data"}, {"kind": "sha256"},
                    {"kind": "fixed", "value": "a"}, {"kind": "identity", "letter": "q"}, {"kind": "list", "of": {"kind": "data"}},
                    {"kind": "record", "fields": {"a": {"kind": "map", "of": {"kind": "text"}}}},  # they are only for what all projects have
                    {"kind": "point", "axes": 2.0}, {"kind": "point", "axes": None}, {"kind": "number", "quantity": None},
                    {"kind": "number"}, {"kind": "choice", "options": "abc"}, {"kind": "choice", "options": ["\ud800"]}, {"kind": "choice"},
                    [["kind", "text"]], "text", None, {"kind": ["text"]}, {"kind": "text", "axes": 3}, {"kind": "text", "since": 10**40},
                    {"kind": "whole", "least": -10**40}, {"kind": "whole", "least": 1.0}, {"kind": "list"}, {"kind": "text", "must": None}):
            assert _not_read(said(is_)).startswith("unknown_kind: Programs «example_slope», is, x: "), is_

    def test_one_inside_another_too_many_times(self):
        def deep(times: int) -> str:
            is_, value = {"kind": "text"}, "a"
            for _ in range(times):
                is_, value = {"kind": "list", "of": is_}, [value]
            one = json.loads(SMALL)
            one["programs"]["example_slope"]["is"]["x"] = is_
            one["programs"]["example_slope"]["data"]["x"] = value
            return json.dumps(one)

        # up to 127, which is what the engine reads: the outermost one, programs, the program, is, and x with what it has inside
        assert written.read(deep(122)).model.programs["example_slope"].data["x"] != ()
        for times in (123, 400):
            assert _not_read(deep(times)).startswith("not_well_written: "), times

    def test_an_identity_of_too_many_figures(self):
        for before, number in (('"id": "p2"', "1" * 17), ('"id": "p2"', "1" * 5000), ('"material": "m1"}', "1" * 17)):
            assert _not_read(_changed(before, f'{before[:-2].rstrip("1")}{number}"{before[len(before.rstrip("}")):]}')).startswith("not_an_identity: ")

    def test_a_zero_with_a_sign_is_not_a_whole_number(self):
        for text in ("-0", "-0.0"):
            assert _not_read(_changed('"bytes": 48213', f'"bytes": {text}')).startswith("not_whole: "), text

    def test_what_is_not_a_model(self):
        for text in ("[]", "5", '"a"', "{}", '{"format": "1"}', '{"format": 0}', '{"format": true}', '{"format": null}',
                     '{"type": "FeatureCollection", "features": []}'):
            assert _not_read(text).startswith("not_a_model: "), text
        assert _not_read(SMALL.encode("utf-16")).startswith("not_a_model: ")
        assert _not_read(_changed("Ladera norte", "\\ud800")).startswith("half_a_letter: Project, title: ")

    def test_one_of_a_later_version_says_which_is_needed(self):
        later = _changed('"format": 1', '"format": 2').replace('"gone"', '"something_new"')
        assert _not_read(later) == (
            "later_format: It is in version 2 of the format, and here they are read up to version 1. "
            "It was saved with example_slope 0.1.0: open it with that version or a later one.")
        assert _not_read('{"format": 7}').startswith("later_format: It is in version 7")

# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T11 and T12; RF-8, RF-34, RF-57, RF-58): a project with something that
an order would not have admitted is opened, says what it is and does not let calculate; and
what a program that is not here keeps in it stays as it was, and it is known what it uses."""
from __future__ import annotations

from _models import small
from ogr3d_core import model, review, written
from ogr3d_core.kinds import Record
from ogr3d_core.model import Model
from ogr3d_core.notices import Level, Notice


def _opened(before: str, after: str) -> tuple[Model, tuple[Notice, ...]]:
    """The model of a project in which somebody has changed something by hand."""
    text = written.write(small(), "example_slope", "0.1.0")
    assert text.count(before) == 1, before
    one = written.read(text.replace(before, after)).model
    return one, review.impossible(one)


class TestImpossible:
    def test_a_good_one_has_nothing(self):
        assert review.impossible(small()) == () and review.impossible(model.empty()) == ()

    def test_a_negative_weight(self):
        one, said = _opened('"unit_weight": 19.0', '"unit_weight": -19.0')
        assert one.materials[0].unit_weight == -19.0  # it is not changed: who made it will know what it was
        assert [(notice.name, notice.level, notice.about) for notice in said] == [("out_of_limits", Level.STOPS, ("m1",))]
        assert said[0].text() == "Materials «Arcilla», unit weight: -19 kN/m³ is not valid. It can be 0 kN/m³ or more."
        assert said[0].text("es") == "Materiales «Arcilla», peso específico: -19 kN/m³ no vale. Puede ser 0 kN/m³ o más."

    def test_two_with_the_same_name(self):
        # without counting capitals, the spaces at the sides, nor how a Mac writes an accent
        for name in ("Suelo", " suelo", "SUELO "):
            _, said = _opened('"name": "Terreno"', f'"name": "{name}"')
            assert [(notice.name, notice.level, notice.about) for notice in said] == [("same_name", Level.STOPS, ("p1", "p2"))], name
        one = small()
        one = model.put(model.put(one, one.pieces[0]._replace(name="Año")), one.pieces[1]._replace(name="an\u0303o".title()))
        assert [notice.name for notice in review.impossible(one)] == ["same_name"]
        assert review.impossible(one)[0].text() == "Pieces: There are 2 called Año. Give each one a different name."

    def test_one_of_each_class_can_have_the_same_name(self):
        one = small()
        assert review.impossible(model.put(one, one.materials[0]._replace(name="Suelo"))) == ()

    def test_one_without_a_name(self):
        _, said = _opened('"name": "Arcilla"', '"name": "  "')
        assert [(notice.name, notice.about) for notice in said] == [("no_name", ("m1",))]
        assert said[0].text() == "Materials «m1»: It has no name. Give it one."

    def test_a_piece_that_is_not_there(self):
        for before, after, where, about in (
                ('"pieces": ["p2"]', '"pieces": ["p9"]', "Programs «example_slope», data, supports 1, where, pieces 1: ", ("p9",)),
                ('"material": "m1"}', '"material": "m9"}', "Pieces «Suelo», material: ", ("p2", "m9")),
                ('"file": "f1"}', '"file": "f9"}', "Pieces «Terreno», file: ", ("p1", "f9"))):
            _, said = _opened(before, after)
            assert [(notice.name, notice.level, notice.about) for notice in said] == [("not_there", Level.STOPS, about)], after
            assert said[0].text() == f"{where}{about[-1]} is not in the project. Choose another one, or take this out."

    def test_one_that_was_taken_out_says_its_last_name(self):
        said = review.impossible(model.take_out(small(), "p2"))
        assert [notice.text() for notice in said] == [
            "Programs «example_slope», data, supports 1, where, pieces 1: Suelo is not in the project. "
            "Choose another one, or take this out."]

    def test_other_data(self):
        for before, after, where in (
                ('"bytes": 48213', '"bytes": 0', "Files «terreno.xyz», bytes: 0 is not valid."),
                ('"dip": [60.0, 90.0]', '"dip": [90.0, 60.0]', "Programs «example_slope», data, supports 1, where, dip: 90° is greater"),
                ('"pieces": ["p2"]', '"pieces": ["p2", "p2"]', "Programs «example_slope», data, supports 1, where: It is the same piece"),
                ('"cohesion": 12.0', '"cohesion": -1.0', "Materials «Arcilla», groups «example_strength», cohesion: -1 kPa is not"),
                ('"title": "Ladera norte"', '"title": "Ladera\\nnorte"', "Project, title: It has a line break")):
            one, said = _opened(before, after)
            assert len(said) == 1 and said[0].level is Level.STOPS and said[0].text().startswith(where), (after, said)
            # and it is saved as it was
            assert after in written.write(one, "example_slope", "0.1.0")


class TestStrangers:
    def test_it_is_said_that_they_are_there(self):
        said = review.strangers(small(), programs=(), groups=("example_drainage",))
        assert [(notice.name, notice.level) for notice in said] == [("other_programs", Level.TELLS), ("other_groups", Level.TELLS)]
        assert said[0].text() == ("It has data of another program: example_slope. They are kept as they are, "
                                  "and that program will find them.")
        assert said[1].text().startswith("It has properties of materials that are not used here: example_strength.")
        assert review.strangers(small(), ("example_slope",), ("example_drainage", "example_strength")) == ()

    def test_they_stay_the_same_after_changing_the_model(self):
        one = small()
        text = written.write(one, "example_slope", "0.1.0")
        other = written.read(text).model
        other = model.put(other, other.pieces[0]._replace(name="Ladera"))
        other, _ = model.add(other, model.Piece("", "Roca", "layer", "m1", None))
        other = written.read(written.write(other, "example_rocks", "2.0.0")).model
        assert other.programs == one.programs and other.groups == one.groups
        assert other.materials[0].groups == one.materials[0].groups
        saved = written.write(other, "example_rocks", "2.0.0")
        for part in ('"programs": {', '"groups": {\n'):
            assert text[text.index(part):].split("\n }")[0] == saved[saved.index(part):].split("\n }")[0]

    def test_it_is_known_what_they_use(self):
        one = small()
        assert review.uses(one, "example_slope") == {"p2", "example_drainage", "example_strength"}
        assert review.users(one, "p2") == (((("programs", "example_slope"), ("data", None), ("supports", 1), ("where", None), ("pieces", 1)), ()),)
        assert review.users(one, "m1") == (((("pieces", "Suelo"), ("material", None)), ("p2",)),)
        assert review.users(one, "f1") == (((("pieces", "Terreno"), ("file", None)), ("p1",)),)
        assert review.users(one, "p1") == ()

    def test_a_group_is_kept_once_in_each_material(self):
        # RF-34: whoever asks for it reads the same value
        one = small()
        assert isinstance(one.materials[0].groups, Record) and one.materials[0].groups["example_strength"]["cohesion"] == 12.0
        assert one.groups["example_strength"].version == 1 and one.groups["example_drainage"].version == 2

# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T18; RF-27, RF-28, RF-32, RF-34, RF-35): materials are added, copied,
changed and taken out, a copy takes with it what nobody knows, and it is said which unit
weight counts above and below the water."""
from __future__ import annotations

from _models import small
from _notices import refused
from ogr3d_core import model, project, review
from ogr3d_core.addon import Addon
from ogr3d_core.model import Material, weights
from ogr3d_core.notices import Level
from ogr_core.materials.palette import MATERIAL_PALETTE

PROGRAM = Addon("example_slope", "0.1.0", ".exs")


def _open() -> project.Project:
    return project.Project(PROGRAM, small())


def _named(one: project.Project, name: str) -> Material:
    return next(each for each in one.model.materials if each.name == name)


class TestAdd:
    def test_one_has_only_what_is_given(self):
        with project.new(PROGRAM) as one:
            assert one.do("material.add", name=" Arcilla ") == ()
            one.do("material.add", name="Arena", color="#AABBCC", unit_weight=18, saturated_unit_weight=20.5)
            assert one.model.materials == (
                Material("m1", "Arcilla", MATERIAL_PALETTE[0], None, None, model.NO_GROUPS),
                Material("m2", "Arena", "#aabbcc", 18.0, 20.5, model.NO_GROUPS))

    def test_each_one_has_its_color(self):
        with project.new(PROGRAM) as one:
            for number in range(len(MATERIAL_PALETTE)):
                one.do("material.add", name=f"M{number}")
            assert [each.color for each in one.model.materials] == list(MATERIAL_PALETTE)
            one.do("material.remove", material="M3")
            one.do("material.add", name="Otro")  # the one that was left free
            assert _named(one, "Otro").color == MATERIAL_PALETTE[3]
            one.do("material.add", name="Uno más", color=None)
            assert _named(one, "Uno más").color in MATERIAL_PALETTE

    def test_what_cannot_be(self):
        with _open() as one:
            before = one.model
            for data, name in (({}, "missing_field"), ({"name": None}, "missing_field"), ({"name": " "}, "name_empty"),
                               ({"name": "ARCILLA"}, "name_taken"), ({"name": "A", "unit_weight": -1}, "out_of_limits"),
                               ({"name": "A", "unit_weight": "19"}, "not_a_number"), ({"name": "A", "color": "red"}, "not_a_color"),
                               ({"name": "A", "cohesion": 5}, "unknown_field")):
                assert refused(one.do, "material.add", **data).name == name, data
            assert one.model is before

    def test_an_identity_is_not_used_again(self):
        # RF-60. Another one with the name of one that is gone does not get back what used it
        with _open() as one:
            one.do("material.remove", material="Arcilla")
            one.do("material.add", name="Arcilla")
            assert _named(one, "Arcilla").id == "m2" and one.model.pieces[1].material == "m1"
            assert [said.name for said in review.impossible(one.model)] == ["not_there"]


class TestCopy:
    def test_with_the_groups_that_are_not_known(self):
        with _open() as one:
            one.do("material.copy", material="arcilla", name="Arcilla gris")
            first, second = one.model.materials
            assert second == first._replace(id="m2", name="Arcilla gris", color=second.color) and second.color != first.color
            assert second.groups["example_strength"]["cohesion"] == 12.0 and "example_drainage" in second.groups
            one.do("material.set", material="Arcilla gris", unit_weight=17.0)
            assert one.model.materials[0] == first  # each one is on its own

    def test_it_needs_another_name(self):
        with _open() as one:
            assert refused(one.do, "material.copy", material="Arcilla", name="arcilla").name == "name_taken"
            assert refused(one.do, "material.copy", material="Arcilla").name == "missing_field"
            assert refused(one.do, "material.copy", name="A").name == "missing_field"


class TestSet:
    def test_only_what_is_given_changes(self):
        with _open() as one:
            before = one.model.materials[0]
            one.do("material.set", material="Arcilla", saturated_unit_weight=20.5)
            assert one.model.materials[0] == before._replace(saturated_unit_weight=20.5)
            one.do("material.set", material="Arcilla", unit_weight=None)  # it is left empty, and it is not a zero
            assert one.model.materials[0] == before._replace(unit_weight=None, saturated_unit_weight=20.5)
            one.do("material.set", material="Arcilla", color="#000000", unit_weight=0)
            assert one.model.materials[0][2:4] == ("#000000", 0.0)

    def test_another_name_lets_go_of_nothing(self):
        with _open() as one:
            one.do("material.set", material="Arcilla", name="Arcilla firme")
            assert one.model.pieces == small().pieces and review.impossible(one.model) == () and one.model.gone == ()
            one.do("material.set", material="Arcilla firme", name="ARCILLA FIRME")  # its own, written in another way
            assert one.model.materials[0].name == "ARCILLA FIRME"

    def test_it_cannot_be_left_without_a_name(self):
        with _open() as one:
            for name in (None, "", "  "):
                assert refused(one.do, "material.set", material="Arcilla", name=name).name == "name_empty", name

    def test_without_a_color_it_gets_one(self):
        with _open() as one:
            one.do("material.set", material="Arcilla", color=None)
            assert one.model.materials[0].color == MATERIAL_PALETTE[0]


class TestRemove:
    def test_it_is_said_who_is_left_without_it(self):
        with _open() as one:
            said, = one.do("material.remove", material="Arcilla")
            assert one.model.materials == () and one.model.gone == (model.Gone("m1", "Arcilla"),)
            assert (said.name, said.level, set(said.about)) == ("left_without", Level.WARNS, {"m1", "p2"})
            assert said.text() == ("Materials «Arcilla»: It was being used, and now it is missing in: Pieces «Suelo», material. "
                                   "Choose what goes in its place, or undo it.")
            assert said.text("es") == ("Materiales «Arcilla»: Se estaba usando, y ahora falta en: Piezas «Suelo», material. "
                                       "Elige qué va en su lugar, o deshazlo.")
            one.undo()
            assert one.model == small()

    def test_one_that_nobody_uses_leaves_nothing(self):
        with _open() as one:
            one.do("material.add", name="Arena")
            assert one.do("material.remove", material="Arena") == () and one.model.gone == ()
            assert one.model == small()._replace(last=one.model.last)

    def test_when_it_is_not_named_any_more_it_is_forgotten(self):
        with _open() as one:
            one.do("material.remove", material="Arcilla")
            one.do("piece.set", piece="Suelo", material=None)
            assert one.model.gone == ()

    def test_of_many_the_first_ones(self):
        with _open() as one:
            for number in range(30):
                one.do("piece.add", name=f"Capa {number}", role="layer", material="Arcilla")
            said, = one.do("material.remove", material="Arcilla")
            assert said.text().startswith("Materials «Arcilla»: It was being used, and now it is missing in: "
                                          "Pieces «Suelo», material; Pieces «Capa 0», material; ")
            assert "; and 19 more. Choose" in said.text()
            assert "«Capa 10»" in said.text() and "«Capa 11»" not in said.text() and len(said.about) == 32


class TestWeights:
    def test_the_four_cases(self):
        clay = small().materials[0]
        for given, expected in (((None, None), (None, None)), ((19.0, None), (19.0, 19.0)), ((19.0, 20.5), (19.0, 20.5)),
                                ((None, 20.5), (None, 20.5)), ((0.0, None), (0.0, 0.0))):
            found = weights(clay._replace(unit_weight=given[0], saturated_unit_weight=given[1]))
            assert found == expected == (found.above, found.below), given

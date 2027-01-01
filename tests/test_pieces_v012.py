# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T19; RF-24, RF-25, RF-27, RF-28, RF-60): the list of pieces, in its
order and with its eight roles. To move one or to call it something else lets go of
nothing, and when one that is used is taken out, it is said then who is left without it."""
from __future__ import annotations

from _models import small
from _notices import refused
from ogr3d_core import model, project, review
from ogr3d_core.addon import Addon
from ogr3d_core.model import Piece

PROGRAM = Addon("example_slope", "0.1.0", ".exs")
ROLES = ("terrain", "boundary", "excavation", "zone", "cut", "body", "layer", "water")


def _open() -> project.Project:
    return project.Project(PROGRAM, small())


def _names(one: project.Project) -> list[str]:
    return [each.name for each in one.model.pieces]


class TestAdd:
    def test_the_eight_roles_and_no_other_one(self):
        with project.new(PROGRAM) as one:
            for role in ROLES:
                one.do("piece.add", name=role, role=role)
            assert one.model.pieces == tuple(Piece(f"p{at}", role, role, None, None) for at, role in enumerate(ROLES, 1))
            for role in ("stage", "Layer", "", 5):
                said = refused(one.do, "piece.add", name="Otra", role=role)
                assert said.name == "not_an_option" and ", ".join(ROLES) in said.text(), role
            assert refused(one.do, "piece.add", name="Otra").name == "missing_field"

    def test_with_its_material_and_its_file(self):
        with _open() as one:
            one.do("piece.add", name="Relleno", role="layer", material="arcilla", file="Terreno.XYZ")
            assert one.model.pieces[-1] == Piece("p3", "Relleno", "layer", "m1", "f1")
            assert refused(one.do, "piece.add", name="A", role="layer", material="Suelo").text() == (
                "Order «piece.add», material: There is none called Suelo. There are: Arcilla.")
            assert refused(one.do, "piece.add", name="A", role="layer", file="m1").name == "no_such"

    def test_a_name_that_is_taken(self):
        with _open() as one:
            assert refused(one.do, "piece.add", name=" suelo", role="layer").name == "name_taken"
            one.do("piece.add", name="Arcilla", role="layer")  # a piece can be called like a material
            assert one.model.pieces[-1].id == "p3"


class TestSet:
    def test_only_what_is_given_changes(self):
        with _open() as one:
            one.do("piece.set", piece="Suelo", role="body")
            assert one.model.pieces[1] == Piece("p2", "Suelo", "body", "m1", None)
            one.do("piece.set", piece="Suelo", material=None, file="terreno.xyz")
            assert one.model.pieces[1] == Piece("p2", "Suelo", "body", None, "f1")
            assert refused(one.do, "piece.set", piece="Suelo", role=None).name == "missing_field"
            assert refused(one.do, "piece.set", piece="Suelo", name="terreno").name == "name_taken"

    def test_another_name_lets_go_of_nothing(self):
        # RF-27: also in the data of a program that is not here
        with _open() as one:
            before = review.users(one.model, "p2")
            one.do("piece.set", piece="Suelo", name="Roca")
            assert review.users(one.model, "p2") == before and len(before) == 1
            assert one.model.programs == small().programs and review.impossible(one.model) == ()


class TestMove:
    def test_before_another_one_or_to_the_end(self):
        with _open() as one:
            one.do("piece.add", name="Agua", role="water")
            one.do("piece.move", piece="Agua", before="Terreno")
            assert _names(one) == ["Agua", "Terreno", "Suelo"]
            one.do("piece.move", piece="Agua", before="Suelo")
            assert _names(one) == ["Terreno", "Agua", "Suelo"]
            one.do("piece.move", piece="Terreno")
            assert _names(one) == ["Agua", "Suelo", "Terreno"]
            assert [each.id for each in one.model.pieces] == ["p3", "p2", "p1"]
            assert one.model.programs == small().programs and review.impossible(one.model) == ()

    def test_to_where_it_was_is_not_a_step(self):
        with _open() as one:
            for data in ({"piece": "Suelo"}, {"piece": "Suelo", "before": "Suelo"}, {"piece": "Terreno", "before": "Suelo"}):
                one.do("piece.move", **data)
                assert one.undo() == (), data

    def test_not_by_a_number(self):
        with _open() as one:
            assert refused(one.do, "piece.move", piece="Suelo", before=0).name == "not_a_text"


class TestRemove:
    def test_it_is_said_who_is_left_without_it(self):
        # RF-28: here, the data of a program that is not here
        with _open() as one:
            said, = one.do("piece.remove", piece="suelo")
            assert said.text() == ("Pieces «Suelo»: It was being used, and now it is missing in: Programs «example_slope», data, "
                                   "supports 1, where, pieces 1. Choose what goes in its place, or undo it.")
            assert _names(one) == ["Terreno"] and one.model.gone == (model.Gone("p2", "Suelo"),)
            assert one.model.programs == small().programs  # its data are as they were
            assert "Suelo" in review.impossible(one.model)[0].text()

    def test_with_the_last_name_it_had(self):
        with _open() as one:
            one.do("piece.set", piece="Suelo", name="Roca")
            assert "«Roca»" in one.do("piece.remove", piece="Roca")[0].text() and one.model.gone[0].name == "Roca"

    def test_another_one_with_its_name_is_another_one(self):
        with _open() as one:
            one.do("piece.remove", piece="Suelo")
            one.do("piece.add", name="Suelo", role="layer")
            assert one.model.pieces[-1].id == "p3" and review.users(one.model, "p3") == () and one.model.gone[0].id == "p2"

    def test_one_that_nobody_uses(self):
        with _open() as one:
            assert one.do("piece.remove", piece="Terreno") == () and one.model.gone == ()
            assert one.undo() == ("piece.remove",) and one.model == small()

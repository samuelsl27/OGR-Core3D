# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T34; RF-8, RF-12, RF-31, RF-57 to RF-59): two programs work on the same
project. Each one keeps what is of the other, and is not stopped by it."""
from __future__ import annotations

import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path

from _notices import refused
from _programs import ANCHORS, ROCKS
from ogr3d_core import kinds, model, project, review
from ogr3d_core.addon import Shape
from ogr3d_core.kinds import Record
from ogr3d_core.notices import Level

HEAD = (680010.0, 4160020.0, 5.0)


@contextmanager
def _of_anchors() -> Iterator[project.Project]:
    """One of the first program, saved, and that can be calculated."""
    with tempfile.TemporaryDirectory(prefix="ogr3d_test_") as folder, project.new(ANCHORS) as one:
        one.do("material.add", name="Arcilla", unit_weight=19)
        one.do("material.add", name="Acero", unit_weight=78.5)
        one.do("material.example_strength", material="Arcilla", cohesion=12, friction_angle=24)
        one.do("piece.add", name="Suelo", role="layer", material="Arcilla")
        one.do("piece.add", name="Muro", role="cut")
        one.do("example_anchors.anchor.add", name="A1", head=HEAD, where={"pieces": ["Muro"]}, steel="Acero", length=12)
        one.save(Path(folder, "shared"))
        yield one


def _mine(made: model.Model, program: str, group: str) -> tuple:
    """What is of a program, and that it is not touched by the other one."""
    return (made.programs.get(program), made.groups.get(group), [(one.id, one.groups.get(group)) for one in made.materials if group in one.groups])


class TestOneAfterTheOther:
    def test_nothing_is_lost(self):
        with _of_anchors() as one:
            path, first = one.path, _mine(one.model, "example_anchors", "example_strength")
            with project.open(ROCKS, path) as two:
                assert [said.name for said in two.told] == ["other_programs", "other_groups"]
                assert two.model == one.model and two.data == Record({"blocks": ()})
                two.do("material.add", name="Caliza", unit_weight=26)
                two.do("material.example_rock", material="Caliza", gsi=55)
                two.do("material.example_rock", material="Arcilla", gsi=20)
                two.do("example_rocks.block.add", piece="Muro", volume=2.5)
                two.do("piece.set", piece="Muro", name="Muro viejo")
                assert two.save() == ()
                assert two.path == path and path.name == "shared.exa"  # RF-59: in the same file, with the extension it had
                assert [each.name for each in path.parent.iterdir()] == ["shared.exa"]
                second = _mine(two.model, "example_rocks", "example_rock")
                assert _mine(two.model, "example_anchors", "example_strength") == first
            with project.open(ANCHORS, path) as three:
                assert three.model == two.model and [said.name for said in three.told] == ["other_programs", "other_groups"]
                assert three.data == one.data and three.check().ready
                three.do("example_anchors.anchor.set", anchor="A1", length=9)
                three.do("material.example_strength", material="Arcilla", cohesion=10)
                three.save()
            with project.open(ROCKS, path) as four:
                assert _mine(four.model, "example_rocks", "example_rock") == second and four.model == three.model
                assert four.data["blocks"][0]["piece"] == "p2"

    def test_it_is_not_there_until_it_puts_something(self):
        with _of_anchors() as one, project.open(ROCKS, one.path) as two:
            two.do("project.set", title="Otra")
            two.save()
            with project.open(ANCHORS, one.path) as three:
                assert set(three.model.programs) == {"example_anchors"} and three.told == ()

    def test_a_new_one_has_the_extension_of_its_program(self):
        with _of_anchors() as one, project.open(ROCKS, one.path) as two:
            # RF-12: and one that is saved with another name keeps the one it had, or can have that of this program
            two.save(one.path.parent / "other")
            assert two.path.name == "other.exa"
            two.save(one.path.parent / "mine.exr")
            assert two.path.name == "mine.exr"
            with project.new(ROCKS) as three:
                three.save(one.path.parent / "new")
                assert three.path.name == "new.exr"

    def test_what_the_other_one_uses_is_known(self):
        # RF-58: from what it left written
        with _of_anchors() as one, project.open(ROCKS, one.path) as two:
            assert review.uses(two.model, "example_anchors") == {"p2", "m2", "unit_weight", "example_strength"}
            said, = two.do("piece.remove", piece="Muro")
            assert said.name == "left_without" and "Programs «example_anchors», data, anchors 1, where, pieces 1" in said.text()
            # and a material that only the other one uses is not one too many
            assert "unused_material" not in [each.name for each in two.check().notices]


class TestWhatIsWrongInTheOther:
    def test_it_warns_and_does_not_stop(self):
        with _of_anchors() as one:
            with project.open(ROCKS, one.path) as two:
                two.do("piece.remove", piece="Muro")
                found = two.check()
                assert found.ready
                said, = found.notices
                assert (said.name, said.level) == ("wrong_in_another", Level.WARNS) and said.about == ("p2",)
                assert said.text() == ("Programs «example_anchors», data, anchors 1, where, pieces 1: Muro is not in the project. "
                                       "It does not get to this calculation. It is put right with the program that it is of.")
                assert said.text("es") == ("Programas «example_anchors», datos, anchors 1, where, piezas 1: Muro no está en el proyecto. "
                                           "No llega a este cálculo. Se arregla con el programa al que pertenece.")
                two.save()
            with project.open(ANCHORS, one.path) as three:  # and its own program is stopped, until it is put right
                assert [each.name for each in three.told] == ["not_there"] and not three.check().ready
                three.do("example_anchors.anchor.set", anchor="A1", where={"pieces": ["Suelo"]})
                assert three.check().ready

    def test_it_is_told_when_it_is_opened(self):
        with _of_anchors() as one:
            one.do("piece.remove", piece="Muro")
            one.save()
            with project.open(ROCKS, one.path) as two:
                assert [(each.name, each.level) for each in two.told][0] == ("wrong_in_another", Level.WARNS)

    def test_a_value_that_cannot_be(self):
        # in its data, and in a group that this program does not know
        with _of_anchors() as one:
            made = one.model
            clay, kept = made.materials[0], made.programs["example_anchors"]
            bad = Record({"example_strength": Record({"cohesion": -3.0, "friction_angle": 24.0})})
            data = kinds.admit(kept.is_, {"anchors": [{**dict(kept.data["anchors"][0]), "length": -1.0}]}, (), beyond=[])
            made = model.put(made, clay._replace(groups=bad))._replace(programs=Record({"example_anchors": kept._replace(data=data)}))
            two = project.Project(ROCKS, made)
            said, = two.check().notices
            assert two.check().ready and said.name == "wrong_in_another"
            assert said.text() == ("It happens in 2 places: Programs «example_anchors», data, anchors 1, length: -1 m is not valid; "
                                   "Materials «Arcilla», groups «example_strength», cohesion: -3 kPa is not valid. "
                                   "It does not get to this calculation. It is put right with the program that it is of.")
            three = project.Project(ANCHORS, made)
            assert {each.name for each in three.check().notices if each.level is Level.STOPS} == {"out_of_limits"}
            assert "wrong_in_another" not in [each.name for each in three.check().notices]
            # if the program has that group, it does get to its calculation
            four = project.Project(replace(ROCKS, groups={**ROCKS.groups, **ANCHORS.groups}), made)
            assert not four.check().ready and sorted(each.name for each in four.check().notices) == ["out_of_limits", "wrong_in_another"]

    def test_it_can_be_accepted(self):
        with _of_anchors() as one, project.open(ROCKS, one.path) as two:
            two.do("piece.remove", piece="Muro")
            two.do("notice.accept", notice="wrong_in_another")
            assert two.check().notices == () and len(two.check().accepted) == 1
            # which is not seen by the one that it stops
            assert [each.name for each in project.Project(ANCHORS, two.model).check().notices] == ["not_there"]
            two.do("material.remove", material="Acero")
            assert [each.name for each in two.check().notices] == ["wrong_in_another"]

    def test_what_is_of_all_of_them_goes_on_stopping(self):
        with _of_anchors() as one, project.open(ROCKS, one.path) as two:
            two.do("material.remove", material="Arcilla")
            assert not two.check().ready and "not_there" in [each.name for each in two.check().notices]


class TestTwoGroupsWithTheSameName:
    def test_it_is_seen(self):
        other = replace(ROCKS, groups={"example_strength": Shape(kinds.record({"cohesion": kinds.number("pressure")}))})
        with _of_anchors() as one:
            said = refused(project.open, other, one.path)
            assert said.name == "another_shape" and said.where == (("groups", "example_strength"),)
            # and the same one in both is a single one
            same = replace(ROCKS, groups={**ROCKS.groups, **ANCHORS.groups})
            with project.open(same, one.path) as two:
                assert [each.name for each in two.told] == ["other_programs"]
                two.do("material.example_strength", material="Arcilla", cohesion=15)
                two.save()
            with project.open(ANCHORS, one.path) as three:
                assert three.model.materials[0].groups["example_strength"]["cohesion"] == 15.0

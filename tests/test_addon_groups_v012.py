# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T33; RF-34, RF-46, RF-49): the properties that a program adds to the
materials, which of them it needs, and its own notices."""
from __future__ import annotations

import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path

from _notices import caught, refused
from _programs import ANCHORS, LOOSE, STRENGTH
from ogr3d_core import kinds, model, project
from ogr3d_core.addon import Addon, Shape
from ogr3d_core.kinds import Record
from ogr3d_core.notices import Level, Wording

HEAD = (10.0, 20.0, 5.0)


@contextmanager
def _with_ground(program: Addon = ANCHORS) -> Iterator[project.Project]:
    with project.new(program) as one:
        one.do("material.add", name="Arcilla", unit_weight=19)
        one.do("piece.add", name="Suelo", role="layer", material="Arcilla")
        yield one


def _names(one: project.Project) -> list[str]:
    return [said.name for said in one.check().notices]


class TestGroups:
    def test_its_properties_are_given_with_an_order(self):
        with _with_ground() as one:
            assert one.do("material.example_strength", material="Arcilla", cohesion=12, friction_angle=24) == ()
            clay, = one.model.materials
            assert clay.groups == Record({"example_strength": Record({"cohesion": 12.0, "friction_angle": 24.0})})
            assert one.model.groups == Record({"example_strength": model.Group(1, STRENGTH)})
            # only what is given changes
            one.do("material.example_strength", material="arcilla", cohesion=0)
            assert one.model.materials[0].groups["example_strength"] == Record({"cohesion": 0.0, "friction_angle": 24.0})
            assert one.undo() == ("material.example_strength",) and one.model.materials == (clay,)

    def test_what_nobody_has_written_is_empty(self):
        # RF-33: and it is never a zero
        with _with_ground() as one:
            one.do("material.example_strength", material="Arcilla", cohesion=12)
            assert one.model.materials[0].groups["example_strength"]["friction_angle"] is None
            # when all of them are empty there is no group
            one.do("material.example_strength", material="Arcilla", cohesion=None)
            assert one.model.materials[0].groups == model.NO_GROUPS and one.model.groups == Record({})
            # and to empty what was empty is nothing
            one.do("material.example_strength", material="Arcilla", friction_angle=None)
            assert one.undo() == ("material.example_strength",) and one.model.materials[0].groups["example_strength"]["cohesion"] == 12.0

    def test_what_is_given_is_looked_at(self):
        with _with_ground() as one:
            for data, name, where in (({"cohesion": -1}, "out_of_limits", ("cohesion", None)), ({"friction_angle": 90}, "out_of_limits", ("friction angle", None)),
                                      ({"cohesion": "12"}, "not_a_number", ("cohesion", None)), ({"dilatancy": 3}, "unknown_field", None)):
                said = refused(one.do, "material.example_strength", material="Arcilla", **data)
                assert said.name == name and said.where == (("order", "material.example_strength"), *([where] if where else []))
            assert refused(one.do, "material.example_strength", cohesion=3).name == "missing_field"
            assert refused(one.do, "material.example_strength", material="Roca", cohesion=3).name == "no_such"

    def test_they_go_with_the_material(self):
        with tempfile.TemporaryDirectory(prefix="ogr3d_test_") as folder, _with_ground() as one:
            one.do("material.example_strength", material="Arcilla", cohesion=12.345678901234567)
            one.do("material.copy", material="Arcilla", name="Limo")
            clay, silt = one.model.materials
            assert silt.groups == clay.groups
            one.save(Path(folder, "a"))
            with project.open(ANCHORS, one.path) as two:
                assert two.model == one.model and two.told == ()
            # what a group has is written while a material has it
            one.do("material.remove", material="Limo")
            assert "example_strength" in one.model.groups
            one.do("material.remove", material="Arcilla")
            assert one.model.groups == Record({})
            one.undo()
            assert "example_strength" in one.model.groups

    def test_a_group_of_another_program_stays(self):
        other = Addon("example_rocks", "0.1.0", ".exr", groups={"example_rock": Shape(kinds.record({"gsi": kinds.number("dimensionless")}))})
        with _with_ground() as one:
            one.do("material.example_strength", material="Arcilla", cohesion=12)
            two = project.Project(other, one.model)
            two.do("material.example_rock", material="Arcilla", gsi=45)
            assert refused(two.do, "material.example_strength", material="Arcilla", cohesion=3).name == "no_such_order"
            assert set(two.model.groups) == {"example_strength", "example_rock"}
            two.do("material.example_rock", material="Arcilla", gsi=None)
            assert two.model == one.model

    def test_the_same_value_is_for_both(self):
        # RF-34
        other = Addon("example_rocks", "0.1.0", ".exr", groups={"example_strength": Shape(STRENGTH)}, needs=("example_strength.cohesion",))
        with _with_ground() as one:
            one.do("material.example_strength", material="Arcilla", cohesion=12)
            two = project.Project(other, one.model)
            assert _names(two) == []
            two.do("material.example_strength", material="Arcilla", cohesion=15, friction_angle=30)
            assert _names(project.Project(ANCHORS, two.model)) == [] and len(two.model.materials[0].groups) == 1


class TestNeeds:
    def test_without_one_it_is_not_calculated(self):
        with _with_ground() as one:
            said, = one.check().notices
            assert said.text().startswith("Materials «Arcilla», groups «example_strength»: It has no value, and it is needed to calculate.")
            one.do("material.example_strength", material="Arcilla", cohesion=12)
            said, = one.check().notices
            assert said.text().startswith("Materials «Arcilla», groups «example_strength», friction angle: It has no value")
            one.do("material.set", material="Arcilla", unit_weight=None)
            said, = one.check().notices
            assert said.text().startswith("2 properties have no value, and are needed to calculate: «Arcilla», unit weight; ")
            one.do("material.set", material="Arcilla", unit_weight=19)
            one.do("material.example_strength", material="Arcilla", friction_angle=0)  # which is not empty
            assert one.check().ready

    def test_only_one_property_of_a_group(self):
        with _with_ground(replace(ANCHORS, needs=("example_strength.cohesion",))) as one:
            one.do("material.set", material="Arcilla", unit_weight=None)
            said, = one.check().notices
            assert said.where == (("materials", "Arcilla"), ("groups", "example_strength"), ("cohesion", None))
            one.do("material.example_strength", material="Arcilla", friction_angle=24)
            assert _names(one) == ["empty_property"]
            one.do("material.example_strength", material="Arcilla", cohesion=12, friction_angle=None)
            assert one.check().ready

    def test_they_are_those_of_the_program_that_is_open(self):
        # and not those of an earlier version of it, which left written the groups that it used
        with tempfile.TemporaryDirectory(prefix="ogr3d_test_") as folder, _with_ground(replace(ANCHORS, needs=(), groups={})) as one:
            one.do("example_anchors.method", method="refined")
            assert one.check().ready and one.model.programs["example_anchors"].groups == ()
            one.save(Path(folder, "a"))
            with project.open(ANCHORS, one.path) as two:
                assert _names(two) == ["empty_property"]
                assert two.model.programs["example_anchors"].groups == ("example_strength",)  # and now they are written
                two.do("example_anchors.method", method="simple")
                assert two.model.programs["example_anchors"].groups == ("example_strength",)


class TestItsNotices:
    def test_they_are_told_with_the_others(self):
        with _with_ground() as one:
            one.do("material.example_strength", material="Arcilla", cohesion=0, friction_angle=24)
            one.do("material.set", material="Arcilla", unit_weight=0)
            one.do("example_anchors.anchor.add", name="A1", head=HEAD, length=2)
            steel, loose, zero = sorted(one.check().notices, key=lambda said: said.name)
            assert (steel.name, steel.text()) == ("example_anchors.loose", "Anchors 1: Its length is 2 m. Look whether it is enough.")
            assert (loose.name, loose.level) == ("example_anchors.no_steel", Level.STOPS) and not one.check().ready
            assert zero.name == "zero_weight"
            assert one.check().notices[0] is not zero and one.check().notices[0].level is Level.STOPS  # what stops it goes first
            one.do("example_anchors.anchor.set", anchor="A1", steel="Arcilla")
            assert one.check().ready

    def test_those_of_a_class_are_one(self):
        with _with_ground() as one:
            one.do("material.example_strength", material="Arcilla", cohesion=0, friction_angle=24)
            for name in ("A1", "A2", "A3"):
                one.do("example_anchors.anchor.add", name=name, head=HEAD, length=2, steel="Arcilla")
            said, = one.check().notices
            assert said.text() == "3 anchors are short: 1; 2; 3. Look whether it is enough."
            spanish = {"{count} anchors are short: {places}.": "{count} anclajes son cortos: {places}.",
                       "Look whether it is enough.": "Mira si basta."}
            assert said.text("es", spanish) == "3 anclajes son cortos: 1; 2; 3. Mira si basta."

    def test_they_can_be_accepted(self):
        with _with_ground() as one:
            one.do("material.example_strength", material="Arcilla", cohesion=0, friction_angle=24)
            for name, length in (("A1", 2), ("A2", 2.5)):
                one.do("example_anchors.anchor.add", name=name, head=HEAD, length=length, steel="Arcilla")
            one.do("notice.accept", notice="example_anchors.loose")
            kept, = one.model.accepted
            assert [(about.id, about.with_) for about in kept.about] == [("example_anchors", "anchors, length = 2 m"),
                                                                        ("example_anchors", "anchors, length = 2.5 m")]
            assert one.check().notices == () and [said.name for said in one.check().accepted] == ["example_anchors.loose"]
            # the second one is now the first one, and it is the same
            one.do("example_anchors.anchor.remove", anchor="A1")
            assert one.check().notices == ()
            one.do("example_anchors.anchor.set", anchor="A2", length=2)
            assert one.check().notices == ()
            one.do("example_anchors.anchor.set", anchor="A2", length=1)
            assert _names(one) == ["example_anchors.loose"]

    def test_a_mistake_of_the_program_is_seen(self):
        # one that is called as a common one, or that is of a level that is not told here
        for wrong in (LOOSE._replace(name="loose"), LOOSE._replace(name="zero_weight"), LOOSE._replace(name="example_rocks.loose"),
                      LOOSE._replace(level=Level.TELLS), LOOSE._replace(level=Level.REFUSES)):
            with _with_ground(replace(ANCHORS, check=lambda one, data, wrong=wrong: [wrong.notice(length=1)])) as one:
                assert isinstance(caught(one.check, error=ValueError), ValueError)
        assert Wording("example_anchors.loose", *LOOSE[1:]) == LOOSE


class TestWhatItSaysOfItself:
    def test_a_mistake_is_seen_at_once(self):
        def of(**fields: kinds.Kind) -> dict[str, Shape]:
            return {"example_strength": Shape(kinds.record(fields))}

        for wrong in ({"groups": {"Strength": Shape(STRENGTH)}}, {"groups": {"example_strength": STRENGTH}},
                      {"groups": of(cohesion=kinds.number("pressure", start=0.0))}, {"groups": of(cohesion=kinds.number("pressure", must=True))},
                      {"groups": of(material=kinds.text())}, {"groups": of(**{"lambda": kinds.number("dimensionless")})},
                      {"groups": of(where=kinds.faces())}, {"groups": of(where=kinds.many(kinds.piece()))},
                      {"groups": of(at=kinds.record({"at": kinds.point()}))}, {"groups": {"set": Shape(STRENGTH)}},
                      {"needs": ("cohesion",)}, {"needs": ("example_strength.dilatancy",)}, {"needs": ("example_rock",)}):
            caught(Addon, **{"name": "example_rocks", "version": "1", "extension": ".exr", "groups": {"example_strength": Shape(STRENGTH)}, **wrong},
                   error=ValueError)
        envelope = kinds.many(kinds.record({"normal": kinds.number("pressure", must=True), "shear": kinds.number("pressure", must=True)}))
        Addon("example_rocks", "1", ".exr", groups=of(envelope=envelope), needs=("unit_weight", "saturated_unit_weight", "example_strength.envelope"))

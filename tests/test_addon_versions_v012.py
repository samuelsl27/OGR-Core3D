# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T33; RF-7, RF-34, RF-58): what a program keeps has its own version. That of
an earlier one is converted, and that of a later one is not opened."""
from __future__ import annotations

import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path
from unittest import mock

from _notices import refused
from _programs import ANCHORS, STRENGTH
from ogr3d_core import addon, kinds, project
from ogr3d_core.addon import Addon, Shape
from ogr3d_core.kinds import Record
from ogr3d_core.model import Assumed, Group

HEAD = (680010.0, 4160020.0, 5.0)

#: In its version 2, a length is two, there is a diameter, and a speed that starts with something.
_TWO = kinds.record({"name": kinds.text(must=True), "head": kinds.point(must=True), "where": kinds.faces(), "steel": kinds.material(),
                     "free": kinds.number("length"), "fixed": kinds.number("length"), "diameter": kinds.number("length", since=2)})
DATA_TWO = kinds.record({"method": kinds.choice("simple", "refined", start="simple"), "anchors": kinds.many(_TWO, start=()),
                         "steps": kinds.whole(least=1, start=50, since=2)})


def _to_two(version: int, data: dict) -> dict:
    assert version == 1
    return {**data, "anchors": [{**{name: value for name, value in one.items() if name != "length"}, "free": one.get("length"), "fixed": 0}
                                for one in data["anchors"]]}


#: And the cohesion is called in another way.
STRENGTH_TWO = kinds.record({"undrained": kinds.number("pressure", least=0.0), "friction_angle": kinds.number("angle", least=0.0, below=90.0),
                             "dilatancy": kinds.number("angle", since=2)})


def _strength_to_two(version: int, values: dict) -> dict:
    return {"undrained" if name == "cohesion" else name: value for name, value in values.items()}


LATER = Addon("example_anchors", "0.2.0", ".exa", data=Shape(DATA_TWO, 2, _to_two))
LATER_GROUP = replace(ANCHORS, version="0.2.0", groups={"example_strength": Shape(STRENGTH_TWO, 2, _strength_to_two)}, needs=())


@contextmanager
def _saved(program: Addon = ANCHORS) -> Iterator[Path]:
    """A project saved by ``program``, with an anchor and two materials."""
    with tempfile.TemporaryDirectory(prefix="ogr3d_test_") as folder, project.new(program) as one:
        for name, cohesion in (("Arcilla", 12), ("Limo", 5)):
            one.do("material.add", name=name, unit_weight=19)
            one.do("material.example_strength", material=name, **{"cohesion": cohesion} if program is ANCHORS else {})
        one.do("piece.add", name="Suelo", role="layer", material="Arcilla")
        one.do("example_anchors.anchor.add", name="A1", head=HEAD, where={"pieces": ["Suelo"]}, length=12)
        one.save(Path(folder, "a"))
        yield one.path


def _refuses(program: Addon, path: Path):
    """Why it is not opened, and nothing is left behind."""
    held, temporary = path.read_bytes(), path.parent / "temporary"
    temporary.mkdir(exist_ok=True)
    with mock.patch.object(tempfile, "tempdir", str(temporary)):
        said = refused(project.open, program, path)
    assert not list(temporary.iterdir()) and path.read_bytes() == held
    return said


class TestItsData:
    def test_those_of_an_earlier_version_are_converted(self):
        with _saved() as path, project.open(LATER, path) as one:
            anchor, = one.data["anchors"]
            assert (anchor["free"], anchor["fixed"], anchor["diameter"]) == (12.0, 0.0, None) and anchor["where"].pieces == ("p1",)
            assert one.model.programs["example_anchors"][:3] == (2, (), DATA_TWO)
            # RF-6: it is said what has been put, and it stays written
            groups, passed, put = sorted(one.told, key=lambda said: said.name != "other_groups")
            assert passed.text() == ("Programs «example_anchors»: It was in version 1, and here it has been put in version 2. When it is saved, "
                                     "what only reads earlier ones will not open it. To keep it also as it is, save it with another name.")
            assert put.text() == ("Programs «example_anchors», data, steps: The project was of an earlier version and did not say it. "
                                  "It has been put as 50. Look whether it is right.")
            assert one.data["steps"] == 50 and one.model.assumed == (Assumed(1, "programs.example_anchors.data.steps", "50"),)
            assert one.undo() == ()  # it is how the project is from the beginning
            one.save()
            with project.open(LATER, path) as two:
                assert two.model == one.model and [said.name for said in two.told] == ["other_groups"]
            said = _refuses(ANCHORS, path)
            assert said.name == "later_shape" and said.text() == (
                "Programs «example_anchors»: It is in version 2, and this program reads up to version 1. Open it with a later version of the program.")

    def test_without_a_conversion_what_is_new_is_put(self):
        more = kinds.record({**dict(ANCHORS.data.of.fields), "steps": kinds.whole(start=50, since=2)})
        with _saved() as path, project.open(replace(ANCHORS, data=Shape(more, 2)), path) as one:
            assert one.data["steps"] == 50 and one.data["anchors"][0]["length"] == 12.0
            assert [said.name for said in one.told] == ["converted", "assumed"]

    def test_what_was_impossible_goes_on(self):
        # an earlier version admitted a length that this one does not
        shorter = kinds.record({"method": kinds.choice("simple", "refined", start="simple"), "anchors": kinds.many(kinds.record({
            **dict(dict(ANCHORS.data.of.fields)["anchors"].of.fields), "length": kinds.number("length", most=10.0)}), start=())})
        with _saved() as path, project.open(replace(ANCHORS, data=Shape(shorter, 2), needs=()), path) as one:
            assert "out_of_limits" in [said.name for said in one.told] and not one.check().ready
            one.do("example_anchors.anchor.set", anchor="A1", length=9)
            assert "out_of_limits" not in [said.name for said in one.check().notices]

    def test_what_cannot_be_converted_is_said(self):
        # the project has been changed outside, or the program has a mistake
        def wrong(version: int, data: dict) -> dict:
            return {"anchors": data["bolts"]}

        with _saved() as path:
            said = _refuses(replace(LATER, data=Shape(DATA_TWO, 2, wrong)), path)
            assert said.name == "not_converted" and said.text() == (
                "Programs «example_anchors»: It is in version 1, and it could not be put in version 2. It was saved with example_anchors 0.1.0: "
                "open it with that one, or look for an earlier copy.")
            assert _refuses(replace(LATER, data=Shape(DATA_TWO, 2, lambda version, data: {"bolts": []})), path).name == "unknown_field"

    def test_a_version_that_cannot_be(self):
        # written by hand
        with _saved() as path, project.open(ANCHORS, path) as one:
            kept = one.model.programs["example_anchors"]
            for version in (0, -1):
                made = one.model._replace(programs=Record({"example_anchors": kept._replace(version=version)}))
                for program in (ANCHORS, LATER, Addon("example_anchors", "0.0.1", ".exa")):
                    said = refused(addon.fitted, program, made, "x 1")
                    assert (said.name, said.where) == ("out_of_limits", (("programs", "example_anchors"), ("version", None)))

    def test_a_program_that_did_not_keep_anything_yet(self):
        with _saved() as path:
            assert _refuses(Addon("example_anchors", "0.0.1", ".exa"), path).name == "later_shape"

    def test_the_same_version_and_not_the_same(self):
        other = kinds.record({"method": kinds.choice("simple", "refined", "other", start="simple"), "anchors": dict(ANCHORS.data.of.fields)["anchors"]})
        with _saved() as path:
            said = _refuses(replace(ANCHORS, data=Shape(other)), path)
            assert said.name == "another_shape" and said.text() == (
                "Programs «example_anchors»: It is called like something of this program, in the same version, and it is not the same. "
                "It was saved with example_anchors 0.1.0: open it with that one.")


class TestItsGroups:
    def test_those_of_an_earlier_version_are_converted(self):
        with _saved() as path, project.open(LATER_GROUP, path) as one:
            assert [each.groups["example_strength"] for each in one.model.materials] == [
                Record({"undrained": value, "friction_angle": None, "dilatancy": None}) for value in (12.0, 5.0)]
            assert one.model.groups == Record({"example_strength": Group(2, STRENGTH_TWO)})
            said, = one.told  # a property that it did not have is empty, and nothing has been put: RF-33
            assert said.name == "converted" and said.where == (("groups", "example_strength"),) and one.model.assumed == ()
            one.save()
            assert _refuses(ANCHORS, path).where == (("groups", "example_strength"),)
            with project.open(LATER_GROUP, path) as two:
                assert two.told == () and two.model == one.model

    def test_what_is_put_inside_a_property(self):
        # a property starts empty, and not each thing of one that somebody has written
        def envelope(**more: kinds.Kind) -> kinds.Kind:
            return kinds.record({"envelope": kinds.many(kinds.record({"normal": kinds.number("pressure", must=True), **more}))})

        first = Addon("example_rocks", "0.1.0", ".exr", groups={"example_rock": Shape(envelope())})
        second = replace(first, groups={"example_rock": Shape(envelope(shear=kinds.number("pressure", start=0.0, since=2)), 2)})
        with tempfile.TemporaryDirectory(prefix="ogr3d_test_") as folder, project.new(first) as one:
            one.do("material.add", name="Roca")
            one.do("material.example_rock", material="Roca", envelope=[{"normal": 1}, {"normal": 2}])
            one.save(Path(folder, "a"))
            with project.open(second, one.path) as two:
                assert [dict(each) for each in two.model.materials[0].groups["example_rock"]["envelope"]] == [
                    {"normal": 1.0, "shear": 0.0}, {"normal": 2.0, "shear": 0.0}]
                assert [said.name for said in two.told] == ["converted", "assumed"]
                assert two.model.assumed == (Assumed(1, "groups.example_rock.envelope.shear", "0.0"),)

    def test_the_same_name_with_other_contents(self):
        other = Addon("example_rocks", "0.1.0", ".exr", groups={"example_strength": Shape(kinds.record({"gsi": kinds.number("dimensionless")}))})
        with _saved() as path:
            said = _refuses(other, path)
            assert said.name == "another_shape" and said.text("es") == (
                "Grupos «example_strength»: Se llama igual que algo de este programa, en la misma versión, y no es lo mismo. "
                "Se guardó con example_anchors 0.1.0: ábrelo con ese.")

    def test_one_that_no_material_has(self):
        # it is not even looked at: the project does not have it
        with _saved() as path, project.open(Addon("example_rocks", "0.1.0", ".exr", groups={"example_rock": Shape(STRENGTH, 7)}), path) as one:
            assert "example_rock" not in one.model.groups

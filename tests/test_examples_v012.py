# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T39 to T42; RF-54): there is a project of each kind of calculation, made
with its script. Done again it gives the same model, which is the same once it is saved and
opened; and each one has what it is there to try."""
from __future__ import annotations

import contextlib
import io
import runpy
import shutil
import tempfile
import unittest.mock
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import _terrains
from _notices import caught
from ogr3d_core import examples, project
from ogr3d_core.checks.licence import LINES
from ogr3d_core.examples import Example
from ogr3d_core.kinds import Face, Rule
from ogr3d_core.model import Model

MADE = Path(examples.__file__).with_name("made")
LICENCE = "".join(f"# {line}\n" for line in LINES)


@contextmanager
def _open(one: Example) -> Iterator[project.Project]:
    with project.open(one.program, one.project) as opened:
        yield opened


def _again(one: Example, folder: Path) -> project.Project:
    """What its script leaves, done in ``folder`` with the files it comes from."""
    for path in MADE.iterdir():
        if path.suffix == ".xyz":
            shutil.copy(path, folder)
    shutil.copy(one.script, folder)
    with contextlib.redirect_stderr(io.StringIO()):
        return runpy.run_path(str(folder / one.script.name))["one"]


def _copies(one: project.Project) -> dict[str, bytes]:
    return {each.name: one.copy_of(each.name).read_bytes() for each in one.model.files}


def _the(name: str) -> Model:
    one = next(one for one in examples.ALL if one.name == name)
    with _open(one) as opened:
        return opened.model


def _names(model: Model, role: str) -> list[str]:
    return [one.name for one in model.pieces if one.role == role]


def _weights(model: Model) -> dict[str, tuple[float | None, float | None]]:
    return {one.name: (one.unit_weight, one.saturated_unit_weight) for one in model.materials}


class TestEachOne:
    def test_its_script_makes_it_again(self):
        assert len({one.name for one in examples.ALL}) == len(examples.ALL) >= 1
        for one in examples.ALL:
            with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder, _open(one) as kept:
                made = _again(one, Path(folder))
                assert made.model == kept.model, one.name
                # what it has saved is called the same, and is the same
                with project.open(one.program, Path(folder) / one.project.name) as again:
                    assert again.model == kept.model and _copies(again) == _copies(kept), one.name
                    # and once more
                    again.save(Path(folder) / "other")
                    with project.open(one.program, again.path) as third:
                        assert third.model == kept.model and _copies(third) == _copies(kept), one.name

    def test_its_script_is_the_one_that_it_gives(self):
        for one in examples.ALL:
            with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder:
                given = _again(one, Path(folder)).script()
            stem, ending = one.project.stem, one.project.suffix
            assert one.script.read_text(encoding="utf-8") == LICENCE + given.replace(f'"{stem} (2){ending}"', f'"{one.project.name}"'), one.name

    def test_it_can_be_calculated_and_there_is_nothing_to_say(self):
        for one in examples.ALL:
            with _open(one) as opened:
                assert opened.told == () and opened.check() == ((), ()), one.name
                assert list(opened.model.programs) == [one.program.name] and one.project.suffix == one.program.extension

    def test_its_terrains_come_from_a_formula(self):
        said = {path.name: path.read_bytes() for path in MADE.glob("*.xyz")}
        assert said == {name: make() for name, make in _terrains.FILES.items()}
        used = {}
        for one in examples.ALL:
            with _open(one) as opened:
                used |= _copies(opened)
        assert used == said

    def test_there_is_nothing_else_there(self):
        kept = {path for one in examples.ALL for path in (one.project, one.script)}
        assert {path for path in MADE.iterdir() if path.is_file()} == kept | set(MADE.glob("*.xyz"))

    def test_a_script_that_does_not_make_it(self):
        one, perform = examples.ALL[0], project.orders.perform

        def heavier(order, model, data, desk):
            return perform(order, model, {**data, "unit_weight": 1.0} if "unit_weight" in data else data, desk)

        with unittest.mock.patch.object(project.orders, "perform", heavier):
            assert one.name in str(caught(self.test_its_script_makes_it_again, error=AssertionError))


class TestSlopeStability:
    def test_what_it_has(self):
        one = _the("slope_stability")
        assert [(each.role, each.file) for each in one.pieces if each.file] == [("terrain", "f1")] and len(one.files) == 1
        assert len(_names(one, "layer")) == 3 and len(_names(one, "boundary")) == len(_names(one, "water")) == 1
        # of one weight and of two
        assert {(dry is None, wet is None) for dry, wet in _weights(one).values()} == {(False, True), (False, False)}
        # large coordinates, with the origin that the first ones put
        file = one.files[0]
        assert one.project.origin == (680000.0, 4160000.0) and file.from_ == (680100.0, 4160300.0) and file.to == (680300.0, 4160450.0)
        assert all(each.groups["example_strength"]["cohesion"] is not None for each in one.materials)


class TestRockfall:
    def test_what_it_has(self):
        one = _the("rockfall")
        assert [each.role for each in one.pieces] == ["terrain", "zone", "zone"] and one.pieces[0].file == "f1"
        assert _weights(one) == {each.name: (None, None) for each in one.materials} and len(one.materials) == 2
        assert {each.material for each in one.pieces if each.role == "zone"} == {each.id for each in one.materials}
        assert all(list(each.groups) == ["example_bounce"] for each in one.materials)
        # near zero, and so without an origin
        assert one.project.origin is None

    def test_where_the_rocks_come_from_and_how_many(self):
        one = _the("rockfall")
        sources = one.programs["example_rockfall"].data["sources"]
        assert [each["rocks"] for each in sources] == [200, 50]
        # on the terrain of its formula
        assert all(abs(z - _terrains.cliff(x, y)) < 0.01 for each in sources for x, y, z in each["line"])


class TestRunout:
    def test_what_it_has(self):
        one = _the("runout")
        assert [(each.name, each.role, each.file) for each in one.pieces] == [("Terreno", "terrain", "f1"), ("Masa", "body", None)]
        mass = one.pieces[1]
        assert one.programs["example_runout"].data["moving"] == mass.id and mass.material == one.materials[0].id
        assert one.files[0].from_ == (-200.0, 0.0) and one.project.origin is None

    def test_its_group_is_of_nobody_else(self):
        groups = {one.name: set(one.program.groups) for one in examples.ALL}
        mine = groups.pop("runout")
        assert mine == {"example_flow"} == set(_the("runout").groups) and groups
        assert not any(mine & those for those in groups.values()), groups


class TestStressStrain:
    def test_what_it_has(self):
        one = _the("stress_strain")
        assert [each.role for each in one.pieces] == ["layer", "layer", "body"] and one.files == ()
        assert len({each.material for each in one.pieces}) == 3

    def test_supports_by_a_rule_and_a_load_on_a_loose_face(self):
        one = _the("stress_strain")
        data, named = one.programs["example_stress"].data, {each.id: each.name for each in one.pieces}
        assert data["supports"] and all(type(each["where"]) is Rule for each in data["supports"])
        load = data["loads"][0]
        assert type(load["where"]) is Face and named[load["where"].piece] == "Zapata" and load["pressure"] > 0

    def test_its_strength_is_that_of_the_first_one(self):
        slope, stress = _the("slope_stability"), _the("stress_strain")
        assert stress.groups["example_strength"] == slope.groups["example_strength"]
        clay, same = ({each.name: each.groups.get("example_strength") for each in one.materials}["Arcilla"] for one in (slope, stress))
        assert clay == same and clay["cohesion"] == 12.0
        # besides one of its own, which the first one does not have
        assert set(stress.groups) - set(slope.groups) == {"example_stiffness"}

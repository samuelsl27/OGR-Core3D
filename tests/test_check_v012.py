# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T29; RF-31, RF-46, RF-47): a model is checked, and with any of what stops
it from being calculated it says that it is not ready. Each one has here its case, and another
one almost the same that has nothing."""
from __future__ import annotations

import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from _models import small
from _packed import remade
from ogr3d_core import kinds, model, project
from ogr3d_core.addon import Addon
from ogr3d_core.kinds import Record
from ogr3d_core.model import Model
from ogr3d_core.notices import Level, Notice

PROGRAM = Addon("example_slope", "0.1.0", ".exs")


@contextmanager
def _good() -> Iterator[project.Project]:
    """A project with a bit of everything and that is ready, and its two files are in it."""
    with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder, project.new(PROGRAM) as one:
        for name in ("a.xyz", "b.xyz"):
            Path(folder, name).write_text(f"{name} 1 2 3")
            one.do("file.bring", path=Path(folder, name), unit="m")
        one.do("material.add", name="Arcilla", unit_weight=19.0, saturated_unit_weight=20.5)
        one.do("piece.add", name="Terreno", role="terrain", file="a.xyz")
        one.do("piece.add", name="Suelo", role="layer", material="Arcilla")
        yield one


def _stops(one: project.Project) -> tuple[Notice, ...]:
    found = one.check()
    stops = tuple(said for said in found.notices if said.level is Level.STOPS)
    assert found.ready is not bool(stops)
    return stops


def _of(made: Model) -> tuple[Notice, ...]:
    """What stops a model that is given already made. Its file is not there, and is not looked at."""
    one = project.Project(PROGRAM, made._replace(files=(), pieces=tuple(each._replace(file=None) for each in made.pieces)))
    return _stops(one)


def _with(made: Model, **weights: float | None) -> Model:
    return model.put(made, made.materials[0]._replace(**weights))


class TestReady:
    def test_a_good_one(self):
        with _good() as one:
            assert _stops(one) == () and one.check().ready
        assert _of(small()) == ()

    def test_one_with_nothing_in_it(self):
        with project.new(PROGRAM) as one:
            assert one.check().ready and one.check().notices == ()

    def test_it_changes_nothing(self):
        with _good() as one:
            before = one.model
            one.check()
            assert one.model is before and one.undo() == ("piece.add",)


class TestWithoutMaterial:
    def test_a_layer_and_a_body_need_one(self):
        with _good() as one:
            for role in ("layer", "body"):
                one.do("piece.set", piece="Suelo", role=role, material=None)
                said, = _stops(one)
                assert (said.name, said.about) == ("no_material", ("p2",)), role
                assert said.text() == "Pieces «Suelo»: It has no material. Choose one: every layer and every body needs it."
                assert said.text("es") == "Piezas «Suelo»: No tiene material. Elige uno: toda capa y todo cuerpo lo necesita."

    def test_the_other_roles_are_told_by_who_uses_them(self):
        with _good() as one:
            for role in ("terrain", "boundary", "excavation", "zone", "cut", "water"):
                one.do("piece.set", piece="Suelo", role=role, material=None)
                assert _stops(one) == (), role

    def test_one_that_has_been_left_without_it_says_which_one_it_was(self):
        with _good() as one:
            one.do("material.remove", material="Arcilla")
            said, = _stops(one)  # and it is not said twice
            assert (said.name, said.about) == ("not_there", ("p2", "m1"))
            assert said.text() == "Pieces «Suelo», material: Arcilla is not in the project. Choose another one, or take this out."


class TestEmptyProperty:
    def test_one_that_the_program_needs(self):
        # the one of the tests needs the unit weight and the strength
        said, = _of(_with(small(), unit_weight=None))
        assert (said.name, said.about) == ("empty_property", ("m1",))
        assert said.text() == ("Materials «Arcilla», unit weight: It has no value, and it is needed to calculate. "
                               "Nothing is put in its place: write it.")
        assert said.text("es") == ("Materiales «Arcilla», peso específico: No tiene valor, y hace falta para calcular. "
                                   "No se pone nada en su lugar: escríbelo.")

    def test_a_zero_is_not_empty(self):
        assert _of(_with(small(), unit_weight=0.0)) == ()

    def test_one_that_the_program_does_not_need(self):
        made = small()
        needs = made.programs["example_slope"]._replace(needs=("example_strength",))
        assert _of(_with(made, unit_weight=None)._replace(programs=Record({"example_slope": needs}))) == ()
        # nor what another program needs
        other = made.programs["example_slope"]
        assert _of(_with(made, unit_weight=None)._replace(programs=Record({"example_rocks": other}))) == ()

    def test_in_a_material_that_no_piece_uses(self):
        made = small()
        made, _ = model.add(made, made.materials[0]._replace(name="Roca", unit_weight=None))
        assert _of(made) == ()
        # and as soon as one uses it, it is there
        assert [said.about for said in _of(model.put(made, made.pieces[0]._replace(material="m2")))] == [("m2",)]

    def test_a_group_and_each_of_its_data(self):
        made = small()
        none = _with(made, groups=model.NO_GROUPS)
        said, = _of(none)
        assert said.text().startswith("Materials «Arcilla», groups «example_strength»: It has no value, and it is needed")
        half = kinds.admit(made.groups["example_strength"].is_, {"cohesion": 12.0}, ())
        said, = _of(_with(made, groups=Record({"example_strength": half})))
        assert said.text().startswith("Materials «Arcilla», groups «example_strength», friction angle: It has no value")

    def test_the_weight_below_the_water(self):
        # RF-35: with only the first one, that one counts in both places. With only the saturated one, the first one is missing
        made = small()
        both = made.programs["example_slope"]._replace(needs=("unit_weight", "saturated_unit_weight"))
        made = made._replace(programs=Record({"example_slope": both}))
        assert _of(_with(made, unit_weight=19.0, saturated_unit_weight=None)) == ()
        said, = _of(_with(made, unit_weight=None, saturated_unit_weight=20.0))
        assert said.where[-1] == ("unit weight", None)


class TestNotThere:
    def test_a_rule_that_names_a_piece_that_was_taken_out(self):
        said, = _of(model.take_out(small(), "p2"))
        assert said.text() == ("Programs «example_slope», data, supports 1, where, pieces 1: Suelo is not in the project. "
                               "Choose another one, or take this out.")

    def test_a_single_face_too(self):
        made = small()
        kept = made.programs["example_slope"]
        for piece, names in (("p2", []), ("p9", ["not_there"])):
            data = kinds.admit(kept.is_, {"supports": [{"where": {"piece": piece, "point": (1, 2, 3)}}]}, ())
            there = made._replace(programs=Record({"example_slope": kept._replace(data=data)}))
            assert [said.name for said in _of(there)] == names, piece

    def test_a_piece_that_came_from_a_copy_that_was_taken_out(self):
        with _good() as one:
            one.do("file.remove", file="b.xyz")  # nobody used it
            assert _stops(one) == ()
            one.do("file.remove", file="a.xyz")
            said, = _stops(one)
            assert said.text() == "Pieces «Terreno», file: a.xyz is not in the project. Choose another one, or take this out."
            one.undo()
            assert _stops(one) == ()


class TestFound:
    def test_what_an_order_would_not_have_admitted(self):
        said, = _of(_with(small(), unit_weight=-19.0))
        assert (said.name, said.level, said.about) == ("out_of_limits", Level.STOPS, ("m1",))

    def test_a_damaged_copy(self):
        with _good() as one, tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder:
            path = Path(folder, "a.exs")
            one.save(path)
            with project.open(PROGRAM, remade(path, lambda inside: inside.update({"files/f2_b.xyz": b"another"}))) as two:
                said, = _stops(two)
                assert (said.name, said.about) == ("damaged_copy", ("f2",)) and two.told == (said,)
                Path(folder, "b.xyz").write_text("b.xyz 1 2 3")
                two.do("file.bring", path=Path(folder, "b.xyz"), unit="m")
                assert _stops(two) == ()

    def test_a_copy_that_has_gone_from_the_temporary_folder(self):
        with _good() as one:
            one.copy_of("b.xyz").unlink()
            assert [(said.name, said.about) for said in _stops(one)] == [("damaged_copy", ("f2",))]

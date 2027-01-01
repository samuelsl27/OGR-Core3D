# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T30; RF-16, RF-46): what can be calculated and is worth a look, each with
its case and another one almost the same that has nothing; and those of the same class are a
single notice, with how many there are."""
from __future__ import annotations

import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from _models import small
from _packed import remade
from ogr3d_core import kinds, model, project, review
from ogr3d_core.addon import Addon
from ogr3d_core.kinds import Record
from ogr3d_core.notices import Level, Notice, Size, Wording

PROGRAM = Addon("example_slope", "0.1.0", ".exs")
LOOK = "Look whether the coordinates and the unit are right, or change the origin."


@contextmanager
def _at_work(*materials: str) -> Iterator[project.Project]:
    with project.new(PROGRAM) as one:
        for name in materials:
            one.do("material.add", name=name)
        yield one


def _bring(one: project.Project, name: str, size: int = 10, **more: object) -> None:
    with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder:
        Path(folder, name).write_bytes(name.encode().ljust(size, b"."))
        one.do("file.bring", path=Path(folder, name), unit="m", **more)


def _warns(one: project.Project, but: tuple[str, ...] = ()) -> list[Notice]:
    """What is told, and it can be calculated all the same."""
    found = one.check()
    assert found.ready and all(said.level is Level.WARNS for said in found.notices), found.notices
    return [said for said in found.notices if said.name not in but]


class TestWeights:
    def test_a_zero(self):
        with _at_work("Arcilla") as one:
            one.do("piece.add", name="Suelo", role="layer", material="Arcilla")
            for weight, names in ((None, []), (0.001, []), (0.0, ["zero_weight"])):
                one.do("material.set", material="Arcilla", unit_weight=weight)
                assert [said.name for said in _warns(one)] == names, weight
            said, = _warns(one)
            assert said.about == ("m1",)
            assert said.text() == ("Materials «Arcilla», unit weight: It is zero. If it is not known yet, leave it empty: "
                                   "with a zero it is calculated as if it weighed nothing.")
            assert said.text("es") == ("Materiales «Arcilla», peso específico: Es cero. Si todavía no se sabe, déjalo vacío: "
                                       "con un cero se calcula como si no pesara nada.")
            one.do("material.set", material="Arcilla", unit_weight=19.0, saturated_unit_weight=0.0)
            said, = _warns(one)  # and not also that it is less than the other one
            assert said.where[-1] == ("saturated unit weight", None)

    def test_one_that_weighs_less_with_its_voids_full_of_water(self):
        with _at_work("Arcilla") as one:
            one.do("piece.add", name="Suelo", role="layer", material="Arcilla")
            for above, below, names in ((19.0, 19.0, []), (19.0, 20.5, []), (19.0, None, []), (None, 18.0, []),
                                        (19.0, 18.999, ["lighter_below"])):
                one.do("material.set", material="Arcilla", unit_weight=above, saturated_unit_weight=below)
                assert [said.name for said in _warns(one)] == names, (above, below)
            said, = _warns(one)
            assert said.text() == ("Materials «Arcilla»: Its saturated unit weight, 18.999 kN/m³, is less than the other one, 19 kN/m³. "
                                   "To fill its voids with water cannot make it lighter: look at both.")


class TestUnused:
    def test_a_material(self):
        with _at_work("Arcilla") as one:
            said, = _warns(one)
            assert (said.name, said.about) == ("unused_material", ("m1",))
            assert said.text() == "Materials «Arcilla»: Nothing uses it. If it is not needed, it can be taken out."
            one.do("piece.add", name="Suelo", role="zone", material="Arcilla")
            assert _warns(one) == []

    def test_one_that_only_a_program_uses(self):
        is_ = kinds.record({"lining": kinds.material()})
        kept = model.Program(1, (), is_, kinds.admit(is_, {"lining": "m1"}, ()))
        with _at_work("Hormigón") as made:
            one = project.Project(PROGRAM, made.model._replace(programs=Record({"example_slope": kept})))
            assert _warns(one) == []

    def test_a_copy_and_how_much_it_takes(self):
        with _at_work() as one:
            _bring(one, "a.xyz", 48213)
            said, = _warns(one)
            assert (said.name, said.about) == ("unused_copy", ("f1",))
            assert said.text() == "Files «a.xyz»: Nothing uses it, and it takes up 48.2 kB. If it is not needed, it can be taken out."
            assert said.text("es") == "Archivos «a.xyz»: No lo usa nada, y ocupa 48.2 kB. Si no hace falta, se puede quitar."
            one.do("piece.add", name="Terreno", role="terrain", file="a.xyz")
            assert _warns(one) == []

    def test_it_stays_until_an_order_takes_it_out(self):
        with _at_work() as one:
            _bring(one, "a.xyz")
            one.do("piece.add", name="Terreno", role="terrain", file="a.xyz")
            one.do("piece.remove", piece="Terreno")
            assert [said.name for said in _warns(one)] == ["unused_copy"] and one.copy_of("a.xyz").exists()

    def test_how_a_size_is_said(self):
        for size, said in ((2, "2 bytes"), (999, "999 bytes"), (1000, "1 kB"), (48213, "48.2 kB"), (999949, "999.9 kB"), (999950, "1 MB"),
                           (64_000_000, "64 MB"), (4_400_000_000, "4.4 GB"), (5_000_000_000_000, "5000 GB")):
            one = Wording("made_up", Level.TELLS, "{size}", "").notice(size=Size(size))
            assert one.text().strip() == said, size


class TestFar:
    def test_a_file(self):
        with _at_work() as one:
            _bring(one, "a.xyz", from_=(680000.0, 4160000.0), to=(690000.0, 4170000.0))  # just at 10 000 m
            _bring(one, "b.xyz", from_=(680000.0, 4160000.0), to=(690000.5, 4170000.0))
            said, = _warns(one, but=("unused_copy",))
            assert (said.name, said.about) == ("far_from_origin", ("f2",))
            assert said.text() == f"Files «b.xyz»: It is more than 10000 m away from the origin, and precision is lost there. {LOOK}"

    def test_a_point_of_a_program(self):
        is_ = kinds.record({"loads": kinds.many(kinds.record({"at": kinds.point()}))})
        for x, names in ((690000.0, []), (690000.5, ["far_from_origin"])):
            kept = model.Program(1, (), is_, kinds.admit(is_, {"loads": [{"at": (x, 4160000.0, 90000.0)}]}, ()))
            with _at_work() as made:
                made.do("project.origin", origin=(680000.0, 4160000.0))
                one = project.Project(PROGRAM, made.model._replace(programs=Record({"example_slope": kept})))
                assert [said.name for said in _warns(one)] == names, x
        assert _warns(one)[0].text().startswith("Programs «example_slope», data, loads 1, at: It is more than 10000 m away")

    def test_without_an_origin_it_is_from_zero(self):
        # somebody has taken it out: the calculation would be given the whole coordinates
        with _at_work() as one:
            _bring(one, "a.xyz", from_=(680120.0, 4160310.0), to=(680870.0, 4160990.0))
            assert _warns(one, but=("unused_copy",)) == []
            said, = one.do("project.origin", origin=None)
            assert said.name == "far_from_origin" and [said] == _warns(one, but=("unused_copy",))


class TestTogether:
    def test_three_materials_are_one_notice(self):
        with _at_work("Arcilla", "Roca", "Caliza") as one:
            said, = _warns(one)
            assert (said.name, said.about) == ("unused_material", ("m1", "m2", "m3"))
            assert said.text() == "3 materials are not used: «Arcilla»; «Roca»; «Caliza». If it is not needed, it can be taken out."
            assert said.text("es") == "No se usan 3 materiales: «Arcilla»; «Roca»; «Caliza». Si no hace falta, se puede quitar."

    def test_of_many_the_first_ones(self):
        with _at_work(*(f"M{number}" for number in range(1, 16))) as one:
            said, = _warns(one)
            assert said.name == "unused_material" and len(said.about) == 15
            assert said.text().startswith("15 materials are not used: «M1»; ") and "; «M12»; and 3 more. If" in said.text()
            assert "; «M12»; y 3 más. Si" in said.text("es")

    def test_copies_say_how_much_they_take_between_all(self):
        with _at_work() as one:
            for name, size in (("a.xyz", 1000), ("b.xyz", 1000), ("c.xyz", 500)):
                _bring(one, name, size)
            said, = _warns(one)
            assert said.text().startswith("3 files are not used, and take up 2.5 kB: «a.xyz»; «b.xyz»; «c.xyz». ")

    def test_each_class_in_its_own(self):
        with _at_work("Arcilla", "Roca") as one:
            for name, below in (("Arcilla", 0.0), ("Roca", 20.0)):
                one.do("material.set", material=name, unit_weight=0.0, saturated_unit_weight=below)
            one.do("piece.add", name="Suelo", role="layer", material="Arcilla")
            zero, unused = _warns(one)
            assert unused.about == ("m2",)
            assert zero.about == ("m1", "m2") and zero.text().startswith(
                "3 unit weights are zero: «Arcilla», unit weight; «Arcilla», saturated unit weight; «Roca», unit weight. If")

    def test_what_stops_goes_first_and_is_put_together_too(self):
        with _at_work("Arcilla") as one:
            one.do("piece.add", name="Suelo", role="layer")
            one.do("piece.add", name="Roca", role="body")
            found = one.check()
            assert not found.ready and [said.name for said in found.notices] == ["no_material", "unused_material"]
            assert found.notices[0].text() == (
                "2 layers or bodies have no material: «Suelo»; «Roca». Choose one: every layer and every body needs it.")

    def test_when_each_one_has_something_else_to_say(self):
        # what is not valid is said of each one, for the limits of one are not those of another
        made = small()
        made, _ = model.add(made, made.materials[0]._replace(name="Roca", unit_weight=-3.0))
        made = model.put(made, made.materials[0]._replace(unit_weight=-19.0))._replace(files=(), pieces=())
        said = next(each for each in project.Project(PROGRAM, made).check().notices if each.name == "out_of_limits")
        assert (said.level, said.about) == (Level.STOPS, ("m1", "m2"))
        assert said.text() == ("It happens in 2 places: Materials «Arcilla», unit weight: -19 kN/m³ is not valid; "
                               "Materials «Roca», unit weight: -3 kN/m³ is not valid. Put each one right.")
        assert said.text("es").startswith("Pasa en 2 sitios: Materiales «Arcilla», peso específico: -19 kN/m³ no vale; ")

    def test_those_of_a_program_that_has_not_said_it_all(self):
        # one without a text for several, one whose text asks for what is not the same in all, and one that is in no place
        plain = Wording("made_up.a", Level.WARNS, "{value} is odd.", "Look at it.")
        for wording in (plain, plain._replace(several="{count} are odd, like {value}: {places}."),
                        plain._replace(several="{count} are odd: {places}.", how="It was {value}.")):
            said, = review.together([wording.notice((("loads", number),), value=number) for number in (1, 2)])
            assert said.text() == "It happens in 2 places: Loads 1: 1 is odd; Loads 2: 2 is odd. Put each one right.", wording
        said, = review.together([plain._replace(several="{count}: {places}.").notice(value=number) for number in (1, 2)])
        assert said.text() == "It happens in 2 places: 1 is odd; 2 is odd. Put each one right."

    def test_when_it_is_opened_too(self):
        with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder, _at_work() as one:
            for name in ("a.xyz", "b.xyz"):
                _bring(one, name)
            one.save(Path(folder, "a.exs"))
            remade(Path(folder, "a.exs"), lambda inside: inside.update({name: b"x" for name in inside if name.startswith("files/")}))
            with project.open(PROGRAM, Path(folder, "a.exs")) as two:
                said, = two.told
                assert said.text().startswith("2 copies are damaged, and are not the files that were brought: «a.xyz»; «b.xyz». Bring")

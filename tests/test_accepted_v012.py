# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T31; RF-48): a notice that does not stop the calculation can be accepted.
The project keeps what it was about and with which values, and it comes back if there is
another one or one of them changes. It is an order like the others, and is undone."""
from __future__ import annotations

import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from _notices import refused
from ogr3d_core import kinds, model, project, review
from ogr3d_core.addon import Addon
from ogr3d_core.kinds import Record
from ogr3d_core.model import Accepted, AcceptedAbout
from ogr3d_core.notices import Amount, Level, Size, Wording

PROGRAM = Addon("example_slope", "0.1.0", ".exs")
HEAVY = Wording("made_up.heavy", Level.WARNS, "It is heavy.", "Look at it.")


@contextmanager
def _unused(*names: str) -> Iterator[project.Project]:
    """A project with those materials, which nothing uses."""
    with project.new(PROGRAM) as one:
        for name in names:
            one.do("material.add", name=name, unit_weight=19.0)
        yield one


def _told(one: project.Project) -> tuple[list[str], list[str]]:
    """The names of the notices that there are, and of those that are accepted."""
    found = one.check()
    return [said.name for said in found.notices], [said.name for said in found.accepted]


class TestAccept:
    def test_it_is_not_told_any_more(self):
        with _unused("Arcilla", "Roca", "Caliza") as one:
            before, = one.check().notices
            assert one.do("notice.accept", notice="unused_material") == ()
            found = one.check()
            assert found.notices == () and found.accepted == (before,) and found.ready
            assert one.model.accepted == (Accepted("unused_material", tuple(AcceptedAbout(each, "") for each in ("m1", "m2", "m3"))),)

    def test_the_others_go_on(self):
        with _unused("Arcilla", "Roca") as one:
            one.do("material.set", material="Roca", unit_weight=0)
            one.do("notice.accept", notice="unused_material")
            assert _told(one) == (["zero_weight"], ["unused_material"])

    def test_it_is_undone(self):
        with _unused("Arcilla") as one:
            one.do("notice.accept", notice="unused_material")
            assert one.undo() == ("notice.accept",) and _told(one) == (["unused_material"], [])
            one.redo()
            assert _told(one) == ([], ["unused_material"])
            # to accept it again changes nothing, so there is nothing to undo
            one.do("notice.accept", notice="unused_material")
            assert one.undo() == ("notice.accept",) and one.undo() == ("material.add",)

    def test_it_goes_with_the_project(self):
        with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder, _unused("Arcilla") as one:
            one.do("material.set", material="Arcilla", unit_weight=19.123456789, saturated_unit_weight=1e-7)
            one.do("project.origin", origin=(0.1, 1e300))
            for name in ("unused_material", "lighter_below"):
                one.do("notice.accept", notice=name)
            one.save(Path(folder, "a"))
            with project.open(PROGRAM, one.path) as two:
                assert two.model == one.model and _told(two) == ([], ["lighter_below", "unused_material"])

    def test_one_that_stops_cannot_be(self):
        with _unused("Arcilla") as one:
            one.do("piece.add", name="Suelo", role="layer")
            said = refused(one.do, "notice.accept", notice="no_material")
            assert said.name == "has_to_be_solved"
            assert said.text() == ("Order «notice.accept», notice: no_material stops the calculation, and cannot be accepted. "
                                   "It has to be solved.")
            # nor writing it in the project by hand
            by_hand = one.model._replace(accepted=(Accepted("no_material", (AcceptedAbout("p1", ""),)),))
            found = project.Project(PROGRAM, by_hand).check()
            assert not found.ready and found.accepted == () and found.notices[0].name == "no_material"

    def test_one_that_there_is_not(self):
        with _unused("Arcilla") as one:
            said = refused(one.do, "notice.accept", notice="zero_weight")
            assert said.name == "no_such" and said.text().endswith("There is none called zero_weight. There are: unused_material.")
            one.do("material.remove", material="Arcilla")
            assert refused(one.do, "notice.accept", notice="zero_weight").name == "none_yet"
            assert refused(one.do, "notice.accept").name == "missing_field"


class TestComesBack:
    def test_with_another_one(self):
        with _unused("Arcilla", "Roca") as one:
            one.do("notice.accept", notice="unused_material")
            one.do("material.add", name="Caliza")
            said, = one.check().notices
            assert said.about == ("m1", "m2", "m3") and one.check().accepted == ()  # all of them, as at the beginning
            one.do("notice.accept", notice="unused_material")
            assert _told(one) == ([], ["unused_material"]) and len(one.model.accepted) == 1

    def test_not_with_one_less(self):
        with _unused("Arcilla", "Roca") as one:
            one.do("notice.accept", notice="unused_material")
            one.do("material.remove", material="Roca")
            assert _told(one) == ([], ["unused_material"])
            one.do("material.add", name="Roca")  # it is another one, although it is called the same
            assert _told(one) == (["unused_material"], [])

    def test_with_another_value(self):
        with _unused("Arcilla") as one:
            one.do("piece.add", name="Suelo", role="layer", material="Arcilla")
            one.do("material.set", material="Arcilla", saturated_unit_weight=18)
            one.do("notice.accept", notice="lighter_below")
            one.do("material.set", material="Arcilla", name="Limo", color="#000000")  # and not with what is not a value of it
            one.do("project.units", seen_in="imperial_psf")
            assert _told(one) == ([], ["lighter_below"])
            one.do("material.set", material="Limo", saturated_unit_weight=18.000000001)
            assert _told(one) == (["lighter_below"], [])
            one.do("material.set", material="Limo", saturated_unit_weight=18)
            assert _told(one) == ([], ["lighter_below"])

    def test_with_the_same_value_in_another_place(self):
        with _unused("Arcilla") as one:
            one.do("piece.add", name="Suelo", role="layer", material="Arcilla")
            one.do("material.set", material="Arcilla", unit_weight=0)
            one.do("notice.accept", notice="zero_weight")
            one.do("material.set", material="Arcilla", unit_weight=19, saturated_unit_weight=0)
            assert _told(one) == (["zero_weight"], [])

    def test_when_a_copy_is_another_one(self):
        with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder, _unused() as one:
            path = Path(folder, "a.xyz")
            path.write_bytes(b"1" * 48213)
            one.do("file.bring", path=path, unit="m")
            one.do("notice.accept", notice="unused_copy")
            path.write_bytes(b"1" * 48214)  # which is said in the same way: 48.2 kB
            one.do("file.change", file="a.xyz", path=path)
            assert _told(one) == (["unused_copy"], [])

    def test_with_a_point_of_a_program(self):
        # it has no identity: it is told by the point, so that taking another one out of the list does not matter
        is_ = kinds.record({"loads": kinds.many(kinds.record({"at": kinds.point()}))})

        def with_loads(made: model.Model, *at: tuple) -> project.Project:
            data = kinds.admit(is_, {"loads": [{"at": point} for point in at]}, ())
            return project.Project(PROGRAM, made._replace(programs=Record({"example_slope": model.Program(1, (), is_, data)})))

        first, second = (20000.0, 0.0, 5.0), (30000.0, 0.0, 5.0)
        one = with_loads(model.empty(), first, second)
        one.do("notice.accept", notice="far_from_origin")
        assert one.model.accepted[0].about[0].id == "example_slope"
        for points, comes_back in (((second,), False), ((second, first), False), ((first, second, first), True),
                                   ((first, (30000.0, 0.5, 5.0)), True)):
            names = (["far_from_origin"], []) if comes_back else ([], ["far_from_origin"])
            assert _told(with_loads(one.model, *points)) == names, points


class TestRestore:
    def test_it_is_told_again(self):
        with _unused("Arcilla") as one:
            one.do("notice.accept", notice="unused_material")
            one.do("notice.restore", notice="unused_material")
            assert _told(one) == (["unused_material"], []) and one.model.accepted == ()
            assert one.undo() == ("notice.restore",) and _told(one) == ([], ["unused_material"])

    def test_one_that_is_not_accepted(self):
        with _unused("Arcilla") as one:
            assert refused(one.do, "notice.restore", notice="unused_material").name == "none_yet"
            one.do("notice.accept", notice="unused_material")
            said = refused(one.do, "notice.restore", notice="zero_weight")
            assert said.name == "no_such" and said.text().endswith("There are: unused_material.")

    def test_one_that_is_not_there_any_more(self):
        # what it was about has been solved, and what was accepted can be forgotten all the same
        with _unused("Arcilla") as one:
            one.do("notice.accept", notice="unused_material")
            one.do("material.remove", material="Arcilla")
            assert _told(one) == ([], [])
            one.do("notice.restore", notice="unused_material")
            assert one.model.accepted == ()


class TestWhatIsKept:
    def test_what_it_says(self):
        for where, values, about in (((("materials", "Arcilla"), ("groups", "example_strength"), ("cohesion", None)), {"value": Amount(1e-7, "pressure")},
                                      ("m1", "groups example_strength, cohesion, value = 1e-07 kPa")),
                                     ((("materials", "Arcilla"), ("layers", 3)), {"takes": Size(48213), "at": ((1.0, 2.5),)},
                                      ("m1", "layers, at = ((1, 2.5)), takes = (48213)"))):
            assert review.about_what(HEAVY.notice(where, ("m1",), **values)) == (AcceptedAbout(*about),)

    def test_it_can_always_be_written(self):
        # a text of a program with a line break, or with half a letter, would spoil the project
        what = ("x\ud800", 1.5, None)
        assert review.about_what(HEAVY._replace(name="heavy").notice((("loads", "a\nb"),), what=what)) == (
            AcceptedAbout("a b", "what = (x , 1.5, None)"),)
        # one of a program goes by its name, and not by that of what it is about, which can change
        for where, said in (((("loads", "a\nb"),), "loads, what = (x , 1.5, None)"), ((), "what = (x , 1.5, None)")):
            assert review.about_what(HEAVY.notice(where, what=what)) == (AcceptedAbout("made_up", said),)

# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T22; RF-21 to RF-23): a project with large coordinates gets an origin,
in the same step that brings them, and it is said. What is kept and seen are the real ones,
and the engine is given the real ones less the origin. Nobody changes it but an order, and
that moves nothing."""
from __future__ import annotations

import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from _models import small
from _notices import refused
from ogr3d_core import kinds, model, orders, project, review
from ogr3d_core.addon import Addon
from ogr3d_core.model import local, real
from ogr3d_core.notices import Level
from ogr3d_core.orders import Done, Order

PROGRAM = Addon("example_slope", "0.1.0", ".exs")


@contextmanager
def _at_work() -> Iterator[project.Project]:
    with project.new(PROGRAM) as one:
        yield one


def _bring(one: project.Project, low: tuple, high: tuple, name: str = "a.xyz") -> tuple:
    """A file that is between those corners. What is inside does not matter here."""
    with tempfile.TemporaryDirectory(prefix="ogr3d_test_") as folder:
        path = Path(folder, name)
        path.write_text(f"{name} {low} {high}")
        return one.do("file.bring", path=path, unit="m", from_=low, to=high)


class TestPut:
    def test_by_hand(self):
        with _at_work() as one:
            said, = _bring(one, (680123.456, 4160789.012), (680900.0, 4161200.0))
            assert one.model.project.origin == (680000.0, 4160000.0)
            assert (said.name, said.level) == ("origin_put", Level.TELLS)
            assert said.text() == ("The coordinates are large, so an origin has been put in x = 680000 m, y = 4160000 m. "
                                   "You go on seeing and writing the real ones.")
            # those that are kept are the real ones
            assert one.model.files[0].from_ == (680123.456, 4160789.012)

    def test_when(self):
        # the last one is whether a part of it is more than 10 000 m away from its own corner
        for low, high, origin, far in (
                ((0, 0), (10000, 10000), None, False),  # of more than 10 000 m, and these are just that
                ((-10000, 0), (5, 10000), None, False),
                ((0, 0), (10000.001, 5), (0.0, 0.0), True),
                ((9500, 20), (9800, 10001), (9000.0, 0.0), True),
                ((9500, 1020), (9800, 11000), (9000.0, 1000.0), False),
                ((-680123.4, -4160789.0), (-680000, -4160100), (-681000.0, -4161000.0), False),  # down, also below zero
                ((680000, 4160000), (680001, 4160001), (680000.0, 4160000.0), False),
                ((-5, 4160000), (3, 4160100), (-1000.0, 4160000.0), False)):
            with _at_work() as one:
                said = _bring(one, low, high)
                assert one.model.project.origin == origin, (low, high)
                assert [each.name for each in said] == ["origin_put"] * bool(origin) + ["far_from_origin"] * far, (low, high)

    def test_it_is_undone_with_the_order_that_put_it(self):
        with _at_work() as one:
            _bring(one, (680123.0, 4160789.0), (680900.0, 4161200.0))
            assert one.undo() == ("file.bring",) and one.model.project.origin is None and one.undo() == ()
            one.redo()
            assert one.model.project.origin == (680000.0, 4160000.0)

    def test_what_came_first_was_near_zero(self):
        # it is put with what comes afterwards, and the first one is told
        with _at_work() as one:
            assert _bring(one, (0, 0), (100, 100), "near.xyz") == ()
            put, far = _bring(one, (680123.0, 4160789.0), (680900.0, 4161200.0), "far.xyz")
            assert one.model.project.origin == (680000.0, 4160000.0) and put.name == "origin_put"
            assert (far.name, far.level, far.about) == ("far_from_origin", Level.WARNS, ("f1",))
            assert far.text() == ("It is more than 10000 m away from the origin, and precision is lost there: Files «near.xyz». "
                                  "Look whether the coordinates and the unit are right, or change the origin.")
            assert far.text("es") == (
                "Está a más de 10000 m del origen, y allí se pierde precisión: Archivos «near.xyz». "
                "Mira si las coordenadas y la unidad son correctas, o cambia el origen.")

    def test_there_is_only_one(self):
        # RF-23: with an origin already there, no other one is put
        with _at_work() as one:
            _bring(one, (680123.0, 4160789.0), (680900.0, 4161200.0))
            said, = _bring(one, (300000.0, 4000000.0), (300100.0, 4000100.0), "b.xyz")
            assert one.model.project.origin == (680000.0, 4160000.0)
            assert said.name == "far_from_origin" and said.about == ("f2",)

    def test_when_a_file_is_changed_by_another_one(self):
        with _at_work() as one, tempfile.TemporaryDirectory(prefix="ogr3d_test_") as folder:
            _bring(one, (0, 0), (100, 100))
            path = Path(folder, "b.xyz")
            path.write_text("newer")
            said, = one.do("file.change", file="a.xyz", path=path, from_=(680123.0, 4160789.0), to=(680900.0, 4161200.0))
            assert said.name == "origin_put" and one.model.project.origin == (680000.0, 4160000.0)
            one.undo()
            assert one.model.project.origin is None and one.model.files[0].name == "a.xyz"

    def test_with_any_point_of_an_order(self):
        # what a program adds too, which comes with T32
        takes = {"load": kinds.record({"where": kinds.faces(), "at": kinds.many(kinds.point())}), "height": kinds.number("length")}
        put = Order("made_up.load", takes, lambda one, data, desk: Done(one._replace(accepted=(data["load"],))))
        load = {"where": {"piece": "Suelo", "point": [680300.0, 4160500.0, 90000.0]}, "at": [[680120.0, 4160999.0, 5.0]]}
        one = small()
        one = one._replace(project=one.project._replace(origin=None))
        made, _ = orders.perform(put, one, {"load": load, "height": 20000.0}, None)
        assert made.model.project.origin == (680000.0, 4160000.0) and [each.name for each in made.told] == ["origin_put"]
        made, _ = orders.perform(put, one, {"load": {"at": [[1.0, 2.0, 90000.0]]}, "height": 20000.0}, None)
        assert made.model.project.origin is None and made.told == ()  # a height has no origin, and a length is not a place


class TestChange:
    def test_it_moves_nothing(self):
        with project.Project(PROGRAM, small()) as one:
            one.do("project.origin", origin=(679000, 4159500.5))
            assert one.model.project.origin == (679000.0, 4159500.5)
            assert one.model._replace(project=small().project) == small() and review.impossible(one.model) == ()
            one.do("project.origin", origin=None)
            assert one.model.project.origin is None
            one.undo()
            one.undo()
            assert one.model == small()

    def test_what_is_not_a_point_in_plan(self):
        with _at_work() as one:
            assert refused(one.do, "project.origin", origin=(1, 2, 3)).name == "not_a_point"
            assert refused(one.do, "project.origin").name == "missing_field"

    def test_it_is_told_if_something_is_left_far_away(self):
        with project.Project(PROGRAM, small()) as one:
            said, = one.do("project.origin", origin=(0, 0))
            assert said.name == "far_from_origin" and said.about == ("f1",)


class TestTakenAway:
    def test_there_and_back(self):
        origin = (680000.0, 4160000.0)
        assert local(origin, (680123.5, 4160789.25, 12.0)) == (123.5, 789.25, 12.0)  # the height stays as it is
        assert local(None, (1.5, 2.5, 3.5)) == (1.5, 2.5, 3.5) and local(origin, (680001.0, 4160002.0)) == (1.0, 2.0)
        for at in range(1000):
            point = (680000.0 + at * 0.123456789, 4160000.0 - at * 7.654321, at / 7)
            back = real(origin, local(origin, point))
            assert all(abs(one - other) <= 1e-6 for one, other in zip(back, point)), at

    def test_the_model_says_it(self):
        assert local(small().project.origin, small().files[0].from_) == (120.5, 310.0)
        assert local(model.empty().project.origin, (5.0, 6.0)) == (5.0, 6.0)

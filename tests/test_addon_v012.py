# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T32; RF-12, RF-21, RF-49, RF-50, RF-63): what a program keeps in a project,
and its orders. They are saved, undone and followed like those of every project, and the core
does not know which program it is."""
from __future__ import annotations

import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path

from _notices import caught, refused
from _programs import DATA, ORDERS, PLAIN
from ogr3d_core import addon, kinds, model, orders, project
from ogr3d_core.addon import Addon, Order, Shape
from ogr3d_core.kinds import Face, Record, Rule

HEAD = (10.0, 20.0, 5.0)


@contextmanager
def _with_ground() -> Iterator[project.Project]:
    with project.new(PLAIN) as one:
        one.do("material.add", name="Acero", unit_weight=78.5)
        one.do("material.add", name="Arcilla", unit_weight=19)
        one.do("piece.add", name="Suelo", role="layer", material="Arcilla")
        yield one


def _add(one: project.Project, name: str = "A1", **data: object) -> tuple:
    return one.do("example_anchors.anchor.add", name=name, **{"head": HEAD, **data})


class TestItsData:
    def test_a_new_project_has_what_they_start_with(self):
        with project.new(PLAIN) as one:
            assert one.data == Record({"method": "simple", "anchors": ()})
            assert not one.model.programs  # and it is not written until there is something to write
            assert one.do("example_anchors.method", method="simple") == () and one.undo() == ()

    def test_a_program_that_keeps_nothing(self):
        with project.new(Addon("example_rocks", "0.1.0", ".exr")) as one:
            assert one.data == Record({}) and not one.model.programs

    def test_what_an_order_puts(self):
        with _with_ground() as one:
            _add(one, where={"pieces": ["suelo"], "facing": "up"}, steel="Acero", length=12)
            anchor, = one.data["anchors"]
            assert dict(anchor) == {"name": "A1", "head": HEAD, "where": Rule(("p1",), None, None, None, "up"), "steel": "m1", "length": 12.0}
            kept = one.model.programs["example_anchors"]
            assert (kept.version, kept.is_, kept.data) == (1, DATA, one.data)
            one.do("example_anchors.anchor.set", anchor="A1", where={"piece": "Suelo", "point": HEAD}, length=None)
            anchor, = one.data["anchors"]
            assert anchor["where"] == Face("p1", HEAD) and anchor["length"] is None and anchor["steel"] == "m1"

    def test_it_is_undone_like_the_others(self):
        with _with_ground() as one:
            before = one.model
            _add(one)
            after = one.model
            assert one.undo() == ("example_anchors.anchor.add",) and one.model == before
            assert one.redo() == ("example_anchors.anchor.add",) and one.model == after
            with one.step():
                _add(one, "A2")
                one.do("material.add", name="Roca")
            assert one.undo() == ("example_anchors.anchor.add", "material.add") and one.model == after

    def test_it_goes_with_the_project(self):
        with tempfile.TemporaryDirectory(prefix="ogr3d_test_") as folder, _with_ground() as one:
            _add(one, where={"piece": "Suelo", "point": (0.1, 1 / 3, -1e-7)}, steel="Acero", length=12.345678901234567)
            one.save(Path(folder, "a"))
            assert one.path.name == "a.exa"
            with project.open(PLAIN, one.path) as two:
                assert two.model == one.model and two.data == one.data and two.told == ()
                _add(two, "A2")  # and it goes on

    def test_it_follows_what_it_names(self):
        with _with_ground() as one:
            _add(one, where={"pieces": ["Suelo"]}, steel="Acero")
            data = one.data
            one.do("piece.set", piece="Suelo", name="Ladera")
            one.do("material.set", material="Acero", name="Cable")
            one.do("piece.add", name="Suelo", role="body", material="Arcilla")
            assert one.data == data and one.check().ready  # it is still the first one, and not the new one
            said, = one.do("piece.remove", piece="Ladera")
            assert said.name == "left_without" and "anchors 1, where, pieces 1" in said.text()
            assert not one.check().ready
            one.do("example_anchors.anchor.set", anchor="A1", where={"pieces": ["Suelo"]})
            assert one.check().ready and one.model.gone == ()

    def test_a_large_coordinate_puts_the_origin(self):
        with _with_ground() as one:
            said, = _add(one, head=(680123.4, 4160789.0, 90000.0))
            assert said.name == "origin_put" and one.model.project.origin == (680000.0, 4160000.0)
            assert one.data["anchors"][0]["head"] == (680123.4, 4160789.0, 90000.0)  # which is still the real one
            one.undo()
            assert one.model.project.origin is None


class TestItsOrders:
    def test_what_it_is_given_is_looked_at(self):
        with _with_ground() as one:
            before = one.model
            for data, name, where in (({"length": 0}, "out_of_limits", (("length", None),)),
                                      ({"length": "12"}, "not_a_number", (("length", None),)),
                                      ({"where": {"pieces": ["Roca"]}}, "no_such", (("where", None), ("pieces", 1))),
                                      ({"where": {"pieces": ["p1"]}}, "no_such", (("where", None), ("pieces", 1))),
                                      ({"lenght": 3}, "unknown_field", ()), ({"head": None}, "missing_field", (("head", None),))):
                said = refused(_add, one, **data)
                assert (said.name, said.where) == (name, (("order", "example_anchors.anchor.add"), *where)), data
            assert one.model is before and one.data["anchors"] == ()

    def test_it_can_refuse(self):
        with _with_ground() as one:
            said = refused(one.do, "example_anchors.anchor.set", anchor="A9", length=3)
            assert said.text() == "Order «example_anchors.anchor.set», anchor: There is no anchor called A9. Look at its name."
            assert said.text("es", {"anchor": "anclaje", "There is no anchor called {name}.": "No hay ningún anclaje «{name}».",
                                    "Look at its name.": "Mira su nombre."}
                             ) == "Orden «example_anchors.anchor.set», anclaje: No hay ningún anclaje «A9». Mira su nombre."

    def test_what_it_gives_is_looked_at_too(self):
        # a mistake of the program does not get to the project
        def spoilt(given: dict) -> Addon:
            return replace(PLAIN, orders=(Order("example_anchors.spoil", {}, lambda model, data, _: {**data, **given}),))

        for given, name in (({"anchors": [{"name": "A1"}]}, "missing_field"), ({"other": 1}, "unknown_field"),
                            ({"anchors": [{"name": "A1", "head": HEAD, "length": -1}]}, "out_of_limits"),
                            ({"anchors": [{"name": "A1", "head": HEAD, "steel": "Acero"}]}, "not_an_identity")):
            with project.new(spoilt(given)) as one:
                before = one.model
                assert refused(one.do, "example_anchors.spoil").name == name and one.model is before

    def test_what_was_already_wrong_does_not_stop_it(self):
        # two impossible lengths, written by hand: each one can be put right without the other
        wrong = [{"name": name, "head": HEAD, "length": -1.0} for name in ("A1", "A2")]
        data = kinds.admit(DATA, {"anchors": wrong}, (), beyond=[])
        made = model.empty()._replace(programs=Record({"example_anchors": model.Program(1, (), DATA, data)}))
        one = project.Project(PLAIN, made)
        one.do("example_anchors.method", method="refined")
        one.do("example_anchors.anchor.set", anchor="A2", length=3)
        assert [each["length"] for each in one.data["anchors"]] == [-1.0, 3.0] and not one.check().ready
        one.do("example_anchors.anchor.remove", anchor="A1")
        assert one.check().ready

    def test_those_of_another_program_are_not_there(self):
        with project.new(Addon("example_rocks", "0.1.0", ".exr")) as one:
            said = refused(one.do, "example_anchors.method", method="refined")
            assert said.name == "no_such_order" and "example_anchors" not in said.text().partition("There are")[2]
        # nor does one leave anything in the next one
        with project.new(PLAIN) as one:
            one.do("example_anchors.method", method="refined")
        with project.new(PLAIN) as one:
            assert one.data["method"] == "simple"


class TestWhatItSaysOfItself:
    def test_it_hides_none_of_the_orders_of_every_project(self):
        names = [*orders.common(), *orders.of_notices(lambda _: ())]
        assert {name.partition(".")[0] for name in names} == set(addon.BEGIN)
        assert {name.partition(".")[2] for name in names if name.startswith("material.")} == set(addon.OF_A_MATERIAL)
        for name in addon.BEGIN:
            caught(Addon, name, "0.1.0", ".exa", error=ValueError)

    def test_a_mistake_is_seen_at_once(self):
        good = {"name": "example_anchors", "version": "0.1.0", "extension": ".exa", "data": Shape(DATA), "orders": ORDERS}
        Addon(**good)
        must = kinds.record({"method": kinds.text(must=True)})
        for wrong in ({"name": "Example"}, {"name": ""}, {"name": "a.b"}, {"version": ""}, {"extension": "exa"}, {"extension": "."},
                      {"data": DATA}, {"data": Shape(kinds.text())}, {"data": Shape(must)}, {"data": Shape(DATA, 0)},
                      {"data": None}, {"orders": (Order("example_anchors.add", {"from": kinds.text()}, _add),)},
                      {"orders": (Order("example_anchors.add", {"Name": kinds.text()}, _add),)}, {"orders": (ORDERS[0], ORDERS[0])}, {"orders": (Order("anchor.add", {}, _add),)},
                      {"orders": (Order("example_anchors.Add", {}, _add),)}, {"orders": (Order("example_anchors.add", {"a": 1}, _add),)}):
            caught(Addon, **{**good, **wrong}, error=ValueError)

# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T14 to T16; RF-17, RF-26, RF-36 to RF-41, RF-61): a project only
changes with orders. One that cannot be done leaves it as it was, any of them is undone and
done again, several can be a single step, and things are named by their name."""
from __future__ import annotations

import getpass
import os
import random
import time
from unittest import mock

from _models import small
from _notices import caught, refused
from ogr3d_core import kinds, model, orders, project, written
from ogr3d_core.addon import Addon
from ogr3d_core.orders import Done, Order

PROGRAM = Addon("example_slope", "0.1.0", ".exs")


def _set(one: project.Project, **data) -> tuple:
    return one.do("project.set", **data)


class TestOrders:
    def test_the_data_of_the_project(self):
        with project.new(PROGRAM) as one:
            _set(one, title="Ladera norte", author="Ana", comments="Primera\nSegunda")
            _set(one, company="Una empresa", comments=None)
            assert one.model.project[:4] == ("Ladera norte", "Ana", "Una empresa", "")

    def test_a_thousand_undone_and_done_again(self):
        some = random.Random(1)
        with project.new(PROGRAM) as one:
            seen = [one.model]
            for number in range(1000):
                _set(one, **{some.choice(("title", "author", "company")): f"{number}"})
                seen.append(one.model)
            for before in reversed(seen[:-1]):
                assert one.undo() == ("project.set",) and one.model == before
            assert one.undo() == ()
            for after in seen[1:]:
                assert one.redo() == ("project.set",) and one.model == after
            assert one.redo() == () and one.model == seen[-1]

    def test_one_that_fails_leaves_nothing(self):
        with project.new(PROGRAM) as one:
            _set(one, title="A")
            before = one.model
            assert refused(_set, one, title="B", author=5).name == "not_a_text"
            assert refused(_set, one, titel="B").text() == (
                "Order «project.set»: There is no titel here. It can have: title, author, company, comments.")
            assert refused(_set, one, title="a\nb").name == "hidden_letter"
            assert refused(one.do, "project.sett").text().startswith("There is no order called project.sett. There are: ")
            assert one.model is before and one.undo() == ("project.set",) and one.undo() == ()

    def test_one_that_changes_nothing_leaves_no_step(self):
        with project.new(PROGRAM) as one:
            _set(one, title="A")
            _set(one, title="B")
            one.undo()
            _set(one, title="A")
            _set(one)
            assert one.redo() == ("project.set",) and one.model.project.title == "B"  # and it can still be done again
            assert one.undo() and one.undo() and not one.undo()

    def test_a_new_one_after_undoing_leaves_the_others_behind(self):
        with project.new(PROGRAM) as one:
            _set(one, title="A")
            one.undo()
            _set(one, title="B")
            assert one.redo() == () and one.undo() and one.model.project.title == ""

    def test_who_does_it_is_not_taken_from_the_computer(self):
        # RF-17: neither the name of the user nor that of the computer
        names = dict.fromkeys(("USERNAME", "USER", "LOGNAME", "COMPUTERNAME", "HOSTNAME", "USERDOMAIN"), "somebody")
        with mock.patch.dict(os.environ, names):
            assert getpass.getuser() == "somebody"
            with project.new(PROGRAM) as one:
                _set(one, title="A")
                assert one.model.project.author == one.model.project.company == ""
                assert "somebody" not in written.write(one.model, PROGRAM.name, PROGRAM.version)

    def test_what_is_given_can_change_afterwards(self):
        given = [[0.0, 0.0, 0.0]]
        points = Order("made_up.points", {"at": kinds.many(kinds.point())}, lambda one, data, desk: Done(one))
        _, said = orders.perform(points, small(), {"at": given}, None)
        given[0][0] = 9.0
        assert said.data == {"at": [[0.0, 0.0, 0.0]]}


class TestNames:
    TAKES = {"piece": kinds.piece(must=True), "like": kinds.material(), "where": kinds.faces()}

    def _take(self, one: model.Model, **data) -> dict:
        return orders.take(self.TAKES, data, (), orders.by_name(one))

    def test_a_thing_is_named_by_its_name(self):
        given = self._take(small(), piece="Suelo", like=" ARCILLA ", where={"pieces": ["terreno"]})
        assert (given["piece"], given["like"], given["where"].pieces) == ("p2", "m1", ("p1",))
        assert self._take(small(), piece="Suelo") == {"piece": "p2"}  # what is not given is not there
        assert self._take(small(), piece="Suelo", like=None) == {"piece": "p2", "like": None}  # and this is to leave it empty

    def test_not_by_its_identity_nor_by_its_place(self):
        for wrong, name in (("p2", "no_such"), (2, "not_a_text"), (None, "missing_field")):
            assert refused(self._take, small(), piece=wrong).name == name, wrong

    def test_one_that_is_not_there_says_those_that_are(self):
        assert refused(self._take, small(), piece="Roca").text() == "Piece: There is none called Roca. There are: Terreno, Suelo."
        assert refused(self._take, model.empty(), piece="Roca").text() == "Piece: There is none called Roca. There are none yet."
        one = small()
        for number in range(30):
            one, _ = model.add(one, model.Piece("", f"Capa {number}", "layer", None, None))
        assert refused(self._take, one, piece="Roca").text() == (
            "Piece: There is none called Roca. There are 32. The first ones are: Terreno, Suelo, "
            + ", ".join(f"Capa {number}" for number in range(10)) + ".")

    def test_a_letter_with_an_accent_in_the_two_ways(self):
        one = small()
        one = model.put(one, one.pieces[1]._replace(name="Año"))
        assert self._take(one, piece="an\u0303o") == {"piece": "p2"}

    def test_of_two_that_are_called_the_same_the_one_written_like_that(self):
        # an order does not let it, and a project changed by hand can have it: it has to be possible to put it right
        one = small()
        one = model.put(one, one.pieces[0]._replace(name="suelo"))
        assert self._take(one, piece="Suelo") == {"piece": "p2"} and self._take(one, piece="suelo") == {"piece": "p1"}
        assert self._take(one, piece="SUELO") == {"piece": "p1"}

    def test_a_new_name(self):
        def name(wanted: object, but: str = "") -> str:
            return orders.new_name(small(), "pieces", wanted, (), but)

        assert name("  Roca ") == "Roca" and name("an\u0303o") == "año" and name("Arcilla") == "Arcilla"
        for wanted in ("Suelo", "suelo", " SUELO "):
            assert refused(name, wanted).text() == "There is already one called Suelo. Choose another name.", wanted
            assert name(wanted, but="p2") == wanted.strip()  # its own can be written in another way
        for wanted in ("", "   ", "\u00a0"):
            assert refused(name, wanted).text() == "A name is missing. Write one.", ascii(wanted)

    def test_numbers_are_in_the_units_of_the_file(self):
        # RF-61: it does not matter in which ones it is seen
        weigh = Order("made_up.weigh", {"weight": kinds.number("unit_weight"), "at": kinds.point()},
                      lambda one, data, desk: Done(one._replace(accepted=(data["weight"], data["at"]))))
        one = small()
        other = one._replace(project=one.project._replace(seen_in="imperial_psf"))
        made = [orders.perform(weigh, each, {"weight": 19.0, "at": (1, 2, 3)}, None)[0].model.accepted for each in (one, other)]
        assert made[0] == made[1] == (19.0, (1.0, 2.0, 3.0))


class TestSteps:
    def test_several_are_one_step(self):
        with project.new(PROGRAM) as one:
            _set(one, title="A")
            before = one.model
            with one.step():
                for title in "BCDEF":
                    _set(one, title=title)
            after = one.model
            assert after.project.title == "F"
            assert one.undo() == ("project.set",) * 5 and one.model == before
            assert one.redo() == ("project.set",) * 5 and one.model == after

    def test_if_the_third_of_five_fails_there_is_none(self):
        with project.new(PROGRAM) as one:
            _set(one, title="A")
            _set(one, title="Z")
            one.undo()
            before = one.model

            def five() -> None:
                with one.step():
                    for title in ("B", "C", 5, "D", "E"):
                        _set(one, title=title)

            assert refused(five).name == "not_a_text"
            assert one.model is before and one.redo() == ("project.set",) and one.model.project.title == "Z"

    def test_whatever_it_fails_for(self):
        with project.new(PROGRAM) as one:
            def broken() -> None:
                with one.step():
                    _set(one, title="B")
                    raise KeyError("something else")

            assert caught(broken, error=KeyError) and one.model == model.empty() and one.undo() == ()

    def test_one_inside_another(self):
        with project.new(PROGRAM) as one:
            with one.step():
                _set(one, title="A")
                with one.step():
                    _set(one, author="Ana")
                try:
                    with one.step():
                        _set(one, title="lost")
                        _set(one, title=5)
                except ValueError:
                    pass  # who gives the orders knows what to do without it
                _set(one, company="C")
            assert one.model.project[:3] == ("A", "Ana", "C") and one.undo() == ("project.set",) * 3 and one.undo() == ()

    def test_all_of_them_that_change_nothing(self):
        with project.new(PROGRAM) as one:
            with one.step():
                _set(one, title="A")
                _set(one, title="")
            assert one.undo() == ()

    def test_in_the_middle_of_one_it_cannot_be_undone(self):
        with project.new(PROGRAM) as one:
            _set(one, title="A")
            with one.step():
                assert caught(one.undo, error=RuntimeError) and caught(one.redo, error=RuntimeError)

    def test_a_step_is_soon_given_and_undone(self):
        with project.new(PROGRAM) as one:
            start = time.perf_counter()
            for number in range(200):
                _set(one, title=str(number))
            while one.undo():
                pass
            assert time.perf_counter() - start < 2  # 50 ms each at most, and this is 400 of them: see T49

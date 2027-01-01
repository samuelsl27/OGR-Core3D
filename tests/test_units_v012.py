# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T17; RF-18 to RF-20): the six systems of units are those of OGR Core and
are exact, a project is seen in any of them without touching a number of its own, and a new
one says in which units it is."""
from __future__ import annotations

from fractions import Fraction

from _models import small
from _notices import caught, refused
from ogr3d_core import form, model, project, units, written
from ogr3d_core.addon import Addon
from ogr3d_core.notices import Amount, Level, Wording
from ogr_core.units import SYSTEMS

PROGRAM = Addon("example_slope", "0.1.0", ".exs")

# By definition, all of them: a foot is 0.3048 m, an inch the twelfth part of it, a pound
# 0.45359237 kg, and the weight of a kilogram 9.80665 N.
FOOT, GRAVITY = Fraction("0.3048"), Fraction("9.80665")
POUND = Fraction("0.45359237") * GRAVITY / 1000  # in kN
METRE = Fraction(1)
#: The length of each system, its small one, its very small one, and its force, in m and kN.
IS = {"metric_mpa": (METRE, METRE / 100, METRE / 1000, Fraction(1000)),
      "metric_kpa": (METRE, METRE / 100, METRE / 1000, Fraction(1)),
      "metric_tonnes": (METRE, METRE / 100, METRE / 1000, GRAVITY),
      "imperial_tons": (FOOT, FOOT / 12, FOOT / 12, 2000 * POUND),
      "imperial_ksf": (FOOT, FOOT / 12, FOOT / 12, 1000 * POUND),
      "imperial_psf": (FOOT, FOOT / 12, FOOT / 12, POUND)}
#: What each quantity is made of: a force or not, and how many times a length.
MADE = {"dimensionless": (0, 0), "angle": (0, 0), "time": (0, 0), "length": (0, 1), "one_over_length": (0, -1),
        "area": (0, 2), "volume": (0, 3), "flux": (0, 1), "flow_rate": (0, 3), "force": (1, 0), "unit_weight": (1, -3),
        "pressure": (1, -2), "bond_strength": (1, -1), "stiffness": (1, -1), "joint_stiffness": (1, -3), "moment": (1, 1),
        "hoop_moment": (1, 0)}
#: They are always seen as they are kept: OGR Core does not have them yet.
AS_KEPT = {"mass", "velocity", "energy"}


def _one(quantity: str, system: str) -> Fraction:
    """What one unit of ``system`` is, in the units of the file, from the definitions."""
    length, small, smaller, force = IS[system]
    if quantity in AS_KEPT:
        return Fraction(1)
    if quantity in ("small_length", "very_small_length", "very_small_area"):
        return {"small_length": small, "very_small_length": smaller, "very_small_area": smaller**2}[quantity]
    forces, lengths = MADE[quantity]
    return force**forces * length**lengths


class TestConverting:
    def test_the_six_from_the_definitions(self):
        seen = 0
        for system in IS:
            for quantity in form.common()["quantities"]:
                exact = Fraction(12345.678) / _one(quantity, system)
                assert abs(Fraction(units.seen(12345.678, quantity, system)) / exact - 1) < Fraction(1, 10**12), (quantity, system)
                back = Fraction(units.kept(12345.678, quantity, system)) / (Fraction(12345.678) * _one(quantity, system))
                assert abs(back - 1) < Fraction(1, 10**12), (quantity, system)
                seen += 1
        assert seen == 6 * (len(MADE) + len(AS_KEPT) + 3)

    def test_they_are_all_those_of_ogr_core(self):
        in_the_file = next(one for name, one in written.common().fields if name == "project")
        assert set(units.SYSTEMS) == set(dict(in_the_file.fields)["seen_in"].options) == set(SYSTEMS) == set(IS)

    def test_by_hand(self):
        assert round(units.seen(19.0, "unit_weight", "imperial_psf"), 2) == 120.95
        assert units.label("unit_weight", "imperial_psf") == "lbs/ft³" and units.label("pressure", "metric_mpa") == "MPa"
        assert round(units.kept(1000.0, "length", "imperial_ksf"), 9) == 304.8
        assert (units.seen(0.025, "small_length", "metric_kpa"), units.label("small_length", "metric_kpa")) == (2.5, "cm")

    def test_what_ogr_core_does_not_have_is_seen_as_it_is_kept(self):
        for system in units.SYSTEMS:
            assert [(units.seen(3.0, one, system), units.label(one, system)) for one in ("mass", "velocity", "energy")] == [
                (3.0, "t"), (3.0, "m/s"), (3.0, "kJ")]

    def test_one_that_does_not_exist(self):
        for quantity, system in (("weight", "metric_kpa"), ("length", "metric"), ("length", "")):
            for what in (lambda: units.seen(1.0, quantity, system), lambda: units.label(quantity, system)):
                assert caught(what, error=ValueError), (quantity, system)


class TestSeen:
    def test_no_number_of_the_project_changes(self):
        with project.Project(PROGRAM, small()) as one:
            before = one.model
            for system in (*IS, "metric_kpa"):
                one.do("project.units", seen_in=system)
                assert one.model.project.seen_in == system
                assert one.model._replace(project=before.project) == before
                assert one.model.project._replace(seen_in="metric_kpa") == before.project

    def test_only_one_of_the_six(self):
        with project.new(PROGRAM) as one:
            assert refused(one.do, "project.units", seen_in="metric").name == "not_an_option"
            assert refused(one.do, "project.units").name == refused(one.do, "project.units", seen_in=None).name == "missing_field"

    def test_a_notice_too_is_seen_in_them(self):
        said = Wording("too_much", Level.WARNS, "{weight} is a lot.", "Put {length} at most.").notice(
            weight=Amount(19.0, "unit_weight"), length=Amount(0.3048, "length"))
        assert said.text() == "19 kN/m³ is a lot. Put 0.3048 m at most."
        assert said.text(seen_in="imperial_psf") == "120.952 lbs/ft³ is a lot. Put 1 ft at most."
        assert said.text("es", seen_in="metric_mpa").startswith("0.019 MN/m³")
        for value, text in ((4160789.012, "13650882.59 ft"), (-0.5, "-1.64042 ft"), (0.0, "0 ft"),
                            (1e308, "1e+308 m")):  # in feet it is more than a number can be
            long = Wording("too_long", Level.WARNS, "{length}", "").notice(length=Amount(value, "length"))
            assert long.text(seen_in="imperial_psf").strip() == text
        small_one = Wording("too_little", Level.WARNS, "{force}", "").notice(force=Amount(5e-324, "force"))
        assert small_one.text(seen_in="metric_mpa").strip() == "5e-324 kN"


class TestNew:
    def test_it_says_in_which_units_it_is(self):
        with project.new(PROGRAM) as one:
            assert one.model == model.empty() and one.model.project.seen_in == "metric_kpa"
            assert [said.name for said in one.told] == ["units"] and one.told[0].level == Level.TELLS
            assert one.told[0].text() == "It is seen in m, kN, kPa and kN/m³. You can change it: its numbers stay as they are."
            assert one.told[0].text("es") == (
                "Se ve en m, kN, kPa y kN/m³. Puedes cambiarlo: sus números se quedan como están.")
        with project.new(PROGRAM, seen_in="imperial_ksf") as one:
            assert one.told[0].text().startswith("It is seen in ft, kips, ksf and kips/ft³.")

    def test_with_what_is_said_and_not_with_that_of_the_last_one(self):
        with project.new(PROGRAM, seen_in="imperial_psf", author="Ana", company="Una empresa") as one:
            assert one.model.project == ("", "Ana", "Una empresa", "", "imperial_psf", None) and one.undo() == ()
        with project.new(PROGRAM) as one:
            assert one.model == model.empty()

    def test_what_is_not_valid_does_not_make_it(self):
        assert refused(project.new, PROGRAM, seen_in="metric").name == "not_an_option"
        assert refused(project.new, PROGRAM, author=5).name == "not_a_text"

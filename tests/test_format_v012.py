# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T5; RF-5, RF-24, RF-25, RF-32): what a project can hold is said
once, in ``format.json``, and the engine gives it to Python. Each thing says what it
is, its limits, the value it starts with, whether it counts for the stamp of the model
and since which version it is there."""
from __future__ import annotations

import copy
import json
from collections.abc import Iterator
from pathlib import Path

import ogr3d_engine
from ogr_core.units import METRIC_KPA

FILE = Path(__file__).resolve().parents[1] / "engine" / "model" / "src" / "format.json"

#: What each thing says, and what each kind says besides: its limits.
EACH = {"kind", "must", "start", "counts", "since"}
BESIDES = {
    "number": {"quantity", "least", "most"}, "whole": {"least", "most"}, "text": {"lines"}, "choice": {"options"},
    "point": {"axes"}, "range": {"quantity", "least", "most", "round"}, "identity": {"letter"}, "fixed": {"value"},
    "list": {"of", "least", "most"}, "map": {"of"}, "record": {"fields"},
} | dict.fromkeys(("yes_no", "color", "day", "sha256", "piece", "material", "file", "faces", "groups", "is", "data"), set())


def _things(form: dict) -> Iterator[tuple[str, dict]]:
    """Everything that is said of a project, with the way to it."""
    ways = [("model", form["model"]), *((name, part) for name, part in form["places"].items())]
    while ways:
        way, thing = ways.pop(0)
        yield way, thing
        if isinstance(thing.get("of"), dict):
            ways.append((f"{way}[]", thing["of"]))
        ways += [(f"{way}.{name}", one) for name, one in thing.get("fields", {}).items()]


def _wrong(form: dict) -> list[str]:
    found = []
    for way, thing in _things(form):
        asked = EACH | BESIDES.get(thing.get("kind"), {"a kind that is known"})
        found += [f"{way} does not say {one}" for one in sorted(asked - thing.keys())]
        found += [f"{way} says {one}, and that is nothing" for one in sorted(thing.keys() - asked)]
        if thing.get("quantity", "length") not in form["quantities"]:
            found.append(f"{way} is a quantity without a unit")
        if not 1 <= thing.get("since", 1) <= form["format"]:
            found.append(f"{way} is there since a version that is not one")
        if thing.get("must") and thing.get("start") is not None:
            found.append(f"{way} has to be there, and starts with a value")
        if way.startswith("model.materials[].") and thing.get("start") is not None:
            found.append(f"{way} is of a material, and starts with a value")  # RF-33
    return found


class TestFormat:
    def test_the_engine_gives_it(self):
        assert ogr3d_engine.model_format() == FILE.read_bytes().decode("utf-8")

    def test_each_thing_says_all_it_has_to(self):
        form = json.loads(ogr3d_engine.model_format())
        assert not _wrong(form), "\n".join(_wrong(form))
        assert sum(1 for _ in _things(form)) > 50

    def test_one_that_does_not(self):
        good = json.loads(ogr3d_engine.model_format())

        def without(change) -> list[str]:
            form = copy.deepcopy(good)
            change(form["model"]["fields"]["materials"]["of"]["fields"]["unit_weight"])
            return _wrong(form)

        for part in EACH | BESIDES["number"]:
            assert without(lambda one: one.pop(part)) == [f"model.materials[].unit_weight does not say {part}"] or part == "kind"
        assert without(lambda one: one.pop("kind"))
        assert without(lambda one: one.update(shown=True)) == ["model.materials[].unit_weight says shown, and that is nothing"]
        assert without(lambda one: one.update(quantity="weight")) == ["model.materials[].unit_weight is a quantity without a unit"]
        assert without(lambda one: one.update(since=2)) == [
            "model.materials[].unit_weight is there since a version that is not one"]
        assert without(lambda one: one.update(start=0.0, must=True))[0] == (
            "model.materials[].unit_weight has to be there, and starts with a value")
        assert without(lambda one: one.update(start=0.0)) == ["model.materials[].unit_weight is of a material, and starts with a value"]

    def test_what_the_specification_asks_for(self):
        form = json.loads(ogr3d_engine.model_format())
        model = form["model"]["fields"]
        assert form["format"] == 1
        assert model["units"]["value"] == {"length": "m", "force": "kN", "stress": "kPa", "time": "s", "mass": "t",
                                           "energy": "kJ", "angle": "deg"} and model["positive"]["value"] == "compression"
        assert model["pieces"]["of"]["fields"]["role"]["options"] == [
            "terrain", "boundary", "excavation", "zone", "cut", "body", "layer", "water"]
        assert list(model["materials"]["of"]["fields"]) == [
            "id", "name", "color", "unit_weight", "saturated_unit_weight", "groups"]
        weight = model["materials"]["of"]["fields"]["unit_weight"]
        assert (weight["quantity"], weight["least"], weight["most"]) == ("unit_weight", 0.0, None)
        assert model["project"]["fields"]["seen_in"]["options"] == [
            "metric_mpa", "metric_kpa", "metric_tonnes", "imperial_tons", "imperial_ksf", "imperial_psf"]

    def test_what_counts_for_the_stamp(self):
        # RF-51: where a list or a record does not count, nothing inside does
        form = json.loads(ogr3d_engine.model_format())
        counted = {way for way, thing in _things(form) if thing["counts"]}
        assert {way for way in counted if way.startswith("model.") and "fields" not in dict(_things(form))[way]} == {
            "model.project.origin", "model.files", "model.files[].sha256", "model.files[].unit",
            "model.materials", "model.materials[].unit_weight", "model.materials[].saturated_unit_weight",
            "model.materials[].groups", "model.pieces", "model.pieces[].role", "model.pieces[].material", "model.pieces[].file",
            "model.programs", "model.programs[].data"}, counted

    def test_the_units_are_those_of_ogr_core(self):
        # a quantity that OGR Core shows in a smaller unit is kept in metres all the same
        for name, unit in json.loads(ogr3d_engine.model_format())["quantities"].items():
            if name not in ("mass", "energy", "velocity"):
                smaller = {100.0: "m", 1000.0: "m", 1e6: "m²"}.get(METRIC_KPA.factors[name])
                assert unit == (smaller or METRIC_KPA.labels[name]), name

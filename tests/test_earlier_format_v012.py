# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T13; RF-6, RF-33): a project of an earlier version of the format is
read whole, it is said what has been put where it said nothing, and it stays written in the
project. No property of a material is ever filled in. There is no earlier version yet, so a
version 2 is made up here."""
from __future__ import annotations

import copy
import json
from collections import namedtuple
from collections.abc import Iterator
from contextlib import contextmanager

from _models import small
from ogr3d_core import form, kinds, model, review, written
from ogr3d_core.notices import Level

ONE = written.write(small(), "example_slope", "0.1.0")
COMMON = {"must": False, "counts": True, "since": 2}


@contextmanager
def _version_two() -> Iterator[None]:
    """As if the format had gone up: each piece has a hardness, each material a porosity,
    the project a site and a list of stages, and a rule asks for an area."""
    said = copy.deepcopy(form.common())
    said["format"] = 2
    fields = said["model"]["fields"]
    fields["pieces"]["of"]["fields"]["hardness"] = {"kind": "choice", "options": ["soft", "hard"], "start": "soft", **COMMON}
    fields["materials"]["of"]["fields"]["porosity"] = {
        "kind": "number", "quantity": "dimensionless", "least": 0.0, "most": 1.0, "start": None, **COMMON}
    fields["project"]["fields"]["site"] = {"kind": "text", "lines": "one", "start": "", **COMMON}
    fields["stages"] = {"kind": "list", "least": 0, "most": None, "start": [], "of": {"kind": "day", "start": None, **COMMON}, **COMMON}
    before = form.common, written.Model, written.PARTS
    wider = {"pieces": "hardness", "materials": "porosity", "project": "site"}
    try:
        form.common = lambda: said
        written.PARTS = {name: namedtuple(one.__name__, (*one._fields, wider[name])) if name in wider else one
                         for name, one in model.PARTS.items()}
        written.Model = namedtuple("Model", (*model.Model._fields, "stages"))
        written.common.cache_clear()
        yield
    finally:
        form.common, written.Model, written.PARTS = before
        written.common.cache_clear()


class TestEarlier:
    def test_it_is_read_whole(self):
        with _version_two():
            found = written.read(ONE)
            new = found.model
            assert found.format == 1
            assert [piece.hardness for piece in new.pieces] == ["soft", "soft"]
            assert (new.project.site, new.stages) == ("", ())
            # all that it had is as it was
            assert [tuple(piece)[:-1] for piece in new.pieces] == [tuple(piece) for piece in small().pieces]
            assert new.programs == small().programs and new.last == small().last and new.files == small().files

    def test_no_property_of_a_material_is_filled_in(self):
        with _version_two():
            clay = written.read(ONE).model.materials[0]
            assert clay.porosity is None and clay.saturated_unit_weight is None and clay.unit_weight == 19.0

    def test_it_says_what_it_has_put(self):
        with _version_two():
            said = written.read(ONE).notices
            # once, and not for each piece. What was left empty has not been put
            assert [(one.name, one.level) for one in said] == [("assumed", Level.TELLS)]
            assert said[0].text("en") == ("Pieces, hardness: The project was of an earlier version and did not say it. "
                                          "It has been put as soft. Look whether it is right.")
            assert said[0].text("es", {"hardness": "dureza"}) == (
                "Piezas, dureza: El proyecto era de una versión anterior y no lo decía. Se ha puesto soft. Mira si es correcto.")

    def test_it_stays_written_in_the_project(self):
        with _version_two():
            text = written.write(written.read(ONE).model, "example_slope", "0.2.0")
            said = json.loads(text)
            assert said["format"] == 2 and said["pieces"][0]["hardness"] == "soft"
            assert said["assumed"] == [{"format": 2, "what": "pieces.hardness", "value": "soft"}]
            again = written.read(text)
            assert (again.format, again.notices) == (2, ()) and len(again.model.assumed) == 1
            assert written.write(again.model, "example_slope", "0.2.0") == text

    def test_one_that_does_say_it_is_left_as_it_is(self):
        with _version_two():
            nothing = written.read(ONE.replace('"role": "', '"hardness": null, "role": "'))  # it is the same as not saying it
            assert nothing.model == written.read(ONE).model and len(nothing.notices) == 1
            text = ONE.replace('"role": "terrain", ', '"role": "terrain", "hardness": "hard", ')
            found = written.read(text)
            assert [piece.hardness for piece in found.model.pieces] == ["hard", "soft"] and len(found.notices) == 1
            assert found.model.assumed[0].what == "pieces.hardness"

    def test_the_first_version_does_not_open_the_second(self):
        with _version_two():
            text = written.write(written.read(ONE).model, "example_slope", "0.2.0")
        try:
            written.read(text)
        except ValueError as error:
            assert error.notice.name == "later_format" and "example_slope 0.2.0" in str(error)
        else:
            raise AssertionError("it was opened")

    def test_nothing_is_left_of_the_made_up_version(self):
        with _version_two():
            pass
        assert written.read(ONE).model == small() and form.common()["format"] == 1 and review.impossible(small()) == ()
        assert kinds.read_kind(form.common()["model"], ()) == written.common()

# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""A model for the tests, with something of everything, and a version of the format that is
still to come. Its numbers are made up."""
from __future__ import annotations

import copy
from collections import namedtuple
from collections.abc import Iterator
from contextlib import contextmanager

from ogr3d_core import form, kinds, model, written
from ogr3d_core.addon import Addon, Shape
from ogr3d_core.kinds import Record
from ogr3d_core.model import File, Group, Material, Model, Piece, Program

STRENGTH = kinds.record({"cohesion": kinds.number("pressure", least=0.0),
                         "friction_angle": kinds.number("angle", least=0.0, below=90.0)})
DRAINAGE = kinds.record({"drained": kinds.yes_no()})
SLOPE = kinds.record({"supports": kinds.many(kinds.record({"where": kinds.faces(must=True)}), start=())})


def small(backwards: bool = False) -> Model:
    """A file, a material and two pieces, with the data of a made-up program. With
    ``backwards``, the same one, made in another order."""
    one = model.empty()
    one = one._replace(project=one.project._replace(title="Ladera norte", origin=(680000.0, 4160000.0)))
    groups = {"example_strength": kinds.admit(STRENGTH, {"cohesion": 12, "friction_angle": 24}, ()),
              "example_drainage": kinds.admit(DRAINAGE, {}, ())}
    described = {"example_strength": Group(1, STRENGTH), "example_drainage": Group(2, DRAINAGE)}
    if backwards:
        groups, described = (dict(reversed(all_of_them.items())) for all_of_them in (groups, described))
    one, file = model.add(one, File("", "terreno.xyz", "files/f1_terreno.xyz", 48213, "0123456789abcdef" * 4, "2027-01-01",
                                    "m", (680120.5, 4160310.0), (680870.5, 4160990.0)))
    one, clay = model.add(one, Material("", "Arcilla", "#b5835a", 19.0, None, Record(groups)))
    first, second = Piece("", "Terreno", "terrain", None, file), Piece("", "Suelo", "layer", clay, None)
    one, _ = model.add(one, first)
    one, _ = model.add(one, second)
    data = kinds.admit(SLOPE, {"supports": [{"where": {"pieces": ["p2"], "dip": (60, 90), "facing": "up"}}]}, ())
    return one._replace(groups=Record(described), programs=Record({
        "example_slope": Program(1, ("example_drainage", "example_strength"), SLOPE, data)}))


#: The program that the data of :func:`small` are of.
PROGRAM = Addon("example_slope", "0.1.0", ".exs", data=Shape(SLOPE), needs=("unit_weight", "example_strength"),
                groups={"example_strength": Shape(STRENGTH), "example_drainage": Shape(DRAINAGE, 2)})

_NEW = {"must": False, "counts": True, "since": 2}


@contextmanager
def version_two() -> Iterator[None]:
    """As if the format had gone up: each piece has a hardness, each material a porosity,
    the project a site and a list of stages, and a rule asks for an area."""
    said = copy.deepcopy(form.common())
    said["format"] = 2
    fields = said["model"]["fields"]
    fields["pieces"]["of"]["fields"]["hardness"] = {"kind": "choice", "options": ["soft", "hard"], "start": "soft", **_NEW}
    fields["materials"]["of"]["fields"]["porosity"] = {
        "kind": "number", "quantity": "dimensionless", "least": 0.0, "most": 1.0, "start": None, **_NEW}
    fields["project"]["fields"]["site"] = {"kind": "text", "lines": "one", "start": "", **_NEW}
    fields["stages"] = {"kind": "list", "least": 0, "most": None, "start": [], "of": {"kind": "day", "start": None, **_NEW}, **_NEW}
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

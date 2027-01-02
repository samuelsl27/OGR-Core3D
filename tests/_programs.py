# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""Made-up programs for the tests, with what each one adds to a project."""
from __future__ import annotations

from dataclasses import replace

from ogr3d_core import kinds
from ogr3d_core.addon import Addon, Order, Shape
from ogr3d_core.notices import Amount, Level, Refused, Wording

NO_ANCHOR = Wording("example_anchors.no_anchor", Level.REFUSES, "There is no anchor called {name}.", "Look at its name.")

_ONE = {"name": kinds.text(must=True, counts=False), "head": kinds.point(must=True), "where": kinds.faces(), "steel": kinds.material(),
        "length": kinds.number("length", above=0.0)}
_CHANGES = {"head": kinds.point(), **{name: _ONE[name] for name in ("where", "steel", "length")}}
DATA = kinds.record({"method": kinds.choice("simple", "refined", start="simple"), "anchors": kinds.many(kinds.record(_ONE), start=())})


def _add(model, data, given):
    return {**data, "anchors": (*data["anchors"], given)}


def _set(model, data, given):
    name = given.pop("anchor")
    if name not in [one["name"] for one in data["anchors"]]:
        raise Refused(NO_ANCHOR.notice((("anchor", None),), name=name))
    return {**data, "anchors": [{**one, **given} if one["name"] == name else one for one in data["anchors"]]}


def _remove(model, data, given):
    return {**data, "anchors": [one for one in data["anchors"] if one["name"] != given["anchor"]]}


def _method(model, data, given):
    return {**data, **given}


ORDERS = (Order("example_anchors.anchor.add", _ONE, _add),
          Order("example_anchors.anchor.set", {"anchor": kinds.text(must=True), **_CHANGES}, _set),
          Order("example_anchors.anchor.remove", {"anchor": kinds.text(must=True)}, _remove),
          Order("example_anchors.method", {"method": kinds.choice("simple", "refined", must=True)}, _method))
STRENGTH = kinds.record({"cohesion": kinds.number("pressure", least=0.0),
                         "friction_angle": kinds.number("angle", least=0.0, below=90.0)})
LOOSE = Wording("example_anchors.loose", Level.WARNS, "Its length is {length}.", "Look whether it is enough.",
                "{count} anchors are short: {places}.")
NO_STEEL = Wording("example_anchors.no_steel", Level.STOPS, "It has no steel.", "Choose a material for it.")


def _check(model, data):
    for number, one in enumerate(data["anchors"], 1):
        where = (("anchors", number),)
        if one["steel"] is None:
            yield NO_STEEL.notice(where)
        if one["length"] is not None and one["length"] < 3:
            yield LOOSE.notice(where, length=Amount(one["length"], "length"))


#: One that only has data and orders, and the same one with all that a program can add.
PLAIN = Addon("example_anchors", "0.1.0", ".exa", data=Shape(DATA), orders=ORDERS, python="_programs.PLAIN")
ANCHORS = replace(PLAIN, python="_programs.ANCHORS", groups={"example_strength": Shape(STRENGTH)}, needs=("unit_weight", "example_strength"), check=_check)


def _add_block(model, data, given):
    return {"blocks": (*data["blocks"], given)}


_BLOCK = {"piece": kinds.piece(must=True), "volume": kinds.number("volume", above=0.0)}
ROCKS = Addon("example_rocks", "2.0.0", ".exr", data=Shape(kinds.record({"blocks": kinds.many(kinds.record(_BLOCK), start=())})),
              orders=(Order("example_rocks.block.add", _BLOCK, _add_block),),
              groups={"example_rock": Shape(kinds.record({"gsi": kinds.number("dimensionless", least=0.0, most=100.0)}))}, python="_programs.ROCKS")

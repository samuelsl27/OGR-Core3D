# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""The made-up programs of the examples. What each one keeps in a project is only to try
that it can be kept: the true ones say what theirs is."""
from __future__ import annotations

from .. import kinds
from ..addon import Addon, Order, Shape
from ..kinds import Kind, Record
from ..model import Model

__all__: list[str] = []  # for this repository only: not promised


def _list_of(each: dict[str, Kind]) -> Kind:
    return kinds.many(kinds.record(each), start=())


def _adds(program: str, one: str, there: str, each: dict[str, Kind]) -> Order:
    """The order that puts another ``one`` at the end of the list ``there``."""
    def work(model: Model, data: Record, given: dict[str, object]) -> dict[str, object]:
        return {**data, there: (*data[there], given)}

    return Order(f"{program}.{one}.add", each, work)


def _sets(program: str, one: str, each: dict[str, Kind]) -> Order:
    """The order that gives some of its data, and leaves the others as they are."""
    def work(model: Model, data: Record, given: dict[str, object]) -> dict[str, object]:
        return {**data, **given}

    return Order(f"{program}.{one}", each, work)


#: That of two of them: it is the same group.
_STRENGTH = Shape(kinds.record({"cohesion": kinds.number("pressure", least=0.0),
                                "friction_angle": kinds.number("angle", least=0.0, below=90.0)}))

_SUPPORT = {"name": kinds.text(must=True, counts=False), "where": kinds.faces(must=True), "length": kinds.number("length", above=0.0, must=True)}
SLOPE = Addon(
    "example_slope", "0.1.0", ".exs", python="ogr3d_core.examples.programs.SLOPE",
    data=Shape(kinds.record({"supports": _list_of(_SUPPORT)})),
    orders=(_adds("example_slope", "support", "supports", _SUPPORT),),
    groups={"example_strength": _STRENGTH}, needs=("unit_weight", "example_strength"))

_SOURCE = {"name": kinds.text(must=True, counts=False), "line": kinds.many(kinds.point(must=True), least=2, must=True),
           "rocks": kinds.whole(least=1, must=True)}
ROCKFALL = Addon(
    "example_rockfall", "0.1.0", ".exr", python="ogr3d_core.examples.programs.ROCKFALL",
    data=Shape(kinds.record({"sources": _list_of(_SOURCE)})),
    orders=(_adds("example_rockfall", "source", "sources", _SOURCE),),
    groups={"example_bounce": Shape(kinds.record({"normal_restitution": kinds.number("dimensionless", least=0.0, most=1.0),
                                                  "tangential_restitution": kinds.number("dimensionless", least=0.0, most=1.0)}))},
    needs=("example_bounce",))

_RUN = {"moving": kinds.piece(), "duration": kinds.number("time", above=0.0)}
RUNOUT = Addon(
    "example_runout", "0.1.0", ".exm", python="ogr3d_core.examples.programs.RUNOUT",
    data=Shape(kinds.record(_RUN)), orders=(_sets("example_runout", "run", _RUN),),
    groups={"example_flow": Shape(kinds.record({"basal_friction_angle": kinds.number("angle", least=0.0, below=90.0),
                                                "pore_pressure_ratio": kinds.number("dimensionless", least=0.0, most=1.0)}))},
    needs=("unit_weight", "example_flow"))

_FIXED = {"where": kinds.faces(must=True), **{axis: kinds.yes_no(start=False) for axis in "xyz"}}
_LOAD = {"where": kinds.faces(must=True), "pressure": kinds.number("pressure", must=True)}
STRESS = Addon(
    "example_stress", "0.1.0", ".exd", python="ogr3d_core.examples.programs.STRESS",
    data=Shape(kinds.record({"supports": _list_of(_FIXED), "loads": _list_of(_LOAD)})),
    orders=(_adds("example_stress", "support", "supports", _FIXED), _adds("example_stress", "load", "loads", _LOAD)),
    groups={"example_strength": _STRENGTH,
            "example_stiffness": Shape(kinds.record({"young_modulus": kinds.number("pressure", above=0.0),
                                                     "poisson_ratio": kinds.number("dimensionless", above=-1.0, below=0.5)}))},
    needs=("unit_weight", "example_stiffness"))

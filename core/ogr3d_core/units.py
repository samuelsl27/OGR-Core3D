# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""The units a project is seen in. They are those of OGR Core, and this is the only place
of the core that converts a number.

The numbers of a project are always in the units of the file: m, kN, kPa, s, t, kJ and
degrees. They are converted to be shown, and what is written in a box is converted back.
A mass, a velocity and an energy are seen as they are kept: OGR Core does not have them.
"""
from __future__ import annotations

from ogr_core.units import SYSTEMS as _SYSTEMS
from ogr_core.units import UnitSystem

from . import form

__all__ = ["SYSTEMS", "kept", "label", "seen"]

#: The name of each system, as a project keeps it.
SYSTEMS: tuple[str, ...] = tuple(_SYSTEMS)


def seen(value: float, quantity: str, system: str) -> float:
    """``value``, which is in the units of the file, as it is seen in ``system``.
    ``quantity`` is what it measures, like ``"pressure"``."""
    return value * _factor(quantity, system)


def kept(value: float, quantity: str, system: str) -> float:
    """``value``, which is in the units of ``system``, in those of the file."""
    return value / _factor(quantity, system)


def label(quantity: str, system: str) -> str:
    """The unit that ``quantity`` is seen in, like ``"kPa"``. It is empty for what has none."""
    kept_in, one = _look(quantity, system)
    return one.labels.get(quantity, kept_in)


def _factor(quantity: str, system: str) -> float:
    return _look(quantity, system)[1].factors.get(quantity, 1.0)


def _look(quantity: str, system: str) -> tuple[str, UnitSystem]:
    quantities = form.common()["quantities"]
    if quantity not in quantities:
        raise ValueError(f"there is no quantity {quantity!r}")
    if system not in _SYSTEMS:
        raise ValueError(f"there is no system of units {system!r}: there are {', '.join(SYSTEMS)}")
    return quantities[quantity], _SYSTEMS[system]

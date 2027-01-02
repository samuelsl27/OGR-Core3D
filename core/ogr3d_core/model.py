# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""A model: its pieces, its materials, its files and what the programs keep in it.

It is never changed. An order gives another one, which shares with the one before all
that is the same, so to undo it is to go back to that one.

Lengths are in metres, and unit weights in kN/m³. What is ``None`` is empty: nobody has
given it, and it is never taken as a zero.
"""
from __future__ import annotations

from typing import NamedTuple

from .kinds import Kind, Record

__all__ = ["Accepted", "AcceptedAbout", "Assumed", "File", "Gone", "Group", "Last", "Material", "Model", "Piece", "Program",
           "Project", "Weights", "find", "local", "real", "weights"]


class Project(NamedTuple):
    """What is said of the whole. ``seen_in`` is the system of units it is seen in, and
    not that of its numbers. ``origin`` is the point, in real coordinates, that is taken
    from the others before calculating."""

    title: str
    author: str
    company: str
    comments: str
    seen_in: str
    origin: tuple[float, float] | None


class Last(NamedTuple):
    """The last number that was given to one of each class. It does not go down when one
    is taken out."""

    piece: int
    material: int
    file: int


class File(NamedTuple):
    """A file that was brought to the project: its copy goes with it. ``inside`` is what
    the copy is called there, ``unit`` is the unit of length it is in, and ``from_`` and
    ``to`` are its corners to the south-west and to the north-east, if they are known."""

    id: str
    name: str
    inside: str
    bytes: int
    sha256: str
    day: str
    unit: str
    from_: tuple[float, float] | None
    to: tuple[float, float] | None


class Material(NamedTuple):
    """A material. Its unit weights are total ones, with the water that the ground has.
    ``groups`` are its other properties, by the name of their group."""

    id: str
    name: str
    color: str
    unit_weight: float | None
    saturated_unit_weight: float | None
    groups: Record


class Weights(NamedTuple):
    """The unit weights that a material has above the water and below it, in kN/m³.
    ``None`` is that it is missing."""

    above: float | None
    below: float | None


#: The properties that are in no group, in the order in which :func:`weights` gives them.
WEIGHTS = ("unit_weight", "saturated_unit_weight")


def weights(material: Material) -> Weights:
    """Which unit weight counts above the water and which one below it. With only the first
    one, that one in both places. The saturated one is never used above the water."""
    above, below = material.unit_weight, material.saturated_unit_weight
    return Weights(above, above if below is None else below)


class Piece(NamedTuple):
    """A row of the list that the ground is made with, in its order. ``material`` and
    ``file`` are identities, and ``role`` is one of ``terrain``, ``boundary``,
    ``excavation``, ``zone``, ``cut``, ``body``, ``layer`` and ``water``."""

    id: str
    name: str
    role: str
    material: str | None
    file: str | None


class Gone(NamedTuple):
    """Something that was taken out and is still named somewhere, with its last name."""

    id: str
    name: str


class Group(NamedTuple):
    """What a group of properties has: its version, and what each one is."""

    version: int
    is_: Kind


class Program(NamedTuple):
    """What a program keeps in the project. ``needs`` are the properties and the groups
    that it asks each material for, ``is_``, what each datum is, and ``data``, the data."""

    version: int
    needs: tuple[str, ...]
    is_: Kind
    data: Record


class AcceptedAbout(NamedTuple):
    """One of the things that an accepted notice was about, and with which values."""

    id: str
    with_: str


class Accepted(NamedTuple):
    """A notice that somebody has seen and accepted. It comes back if any of this is not
    the same."""

    notice: str
    about: tuple[AcceptedAbout, ...]


class Assumed(NamedTuple):
    """What was put when opening a project of an earlier ``format``, which did not say it."""

    format: int
    what: str
    value: str


class Model(NamedTuple):
    """All that a project describes."""

    project: Project
    last: Last
    files: tuple[File, ...]
    materials: tuple[Material, ...]
    pieces: tuple[Piece, ...]
    gone: tuple[Gone, ...]
    groups: Record
    programs: Record
    accepted: tuple[Accepted, ...]
    assumed: tuple[Assumed, ...]


#: What each part of the model is made of.
PARTS = {"project": Project, "last": Last, "files": File, "materials": Material, "pieces": Piece, "gone": Gone,
         "groups": Group, "programs": Program, "accepted": Accepted, "assumed": Assumed}

NO_GROUPS = Record({})

#: Where each class is, by its letter.
_LISTS = {"p": "pieces", "m": "materials", "f": "files"}
_COUNTS = {File: ("f", "files", "file"), Material: ("m", "materials", "material"), Piece: ("p", "pieces", "piece")}


def empty() -> Model:
    """A model with nothing in it."""
    nothing = Record({})
    return Model(Project("", "", "", "", "metric_kpa", None), Last(0, 0, 0), (), (), (), (), nothing, nothing, (), ())


def find(model: Model, identity: str) -> Piece | Material | File | None:
    """The piece, the material or the file with that identity, if it is there."""
    return next((one for one in getattr(model, _LISTS[identity[0]]) if one.id == identity), None)


def local(origin: tuple[float, float] | None, point: tuple[float, ...]) -> tuple[float, ...]:
    """A point as the engine is given it: its real coordinates less the origin of the
    project, in metres. An elevation has no origin, and stays as it is."""
    return tuple(one - less for one, less in zip(point, (*(origin or (0.0, 0.0)), 0.0)))


def real(origin: tuple[float, float] | None, point: tuple[float, ...]) -> tuple[float, ...]:
    """The real coordinates of a point that the engine has given."""
    return tuple(one + more for one, more in zip(point, (*(origin or (0.0, 0.0)), 0.0)))


def add[Thing: (File, Material, Piece)](model: Model, thing: Thing) -> tuple[Model, str]:
    """A model with one more, at the end of its list, and the identity it is given."""
    letter, there, count = _COUNTS[type(thing)]
    number = getattr(model.last, count) + 1
    identity = f"{letter}{number}"
    return model._replace(last=model.last._replace(**{count: number}),
                          **{there: (*getattr(model, there), thing._replace(id=identity))}), identity


def put(model: Model, thing: File | Material | Piece) -> Model:
    """A model with ``thing`` in the place of the one that has its identity."""
    there, at = _place(model, thing.id)
    row = getattr(model, there)
    return model._replace(**{there: (*row[:at], thing, *row[at + 1:])})


def take_out(model: Model, identity: str) -> Model:
    """A model without it. Its last name is kept, to say it where it is still named."""
    there, at = _place(model, identity)
    row = getattr(model, there)
    return model._replace(gone=(*model.gone, Gone(identity, row[at].name)), **{there: (*row[:at], *row[at + 1:])})


def _place(model: Model, identity: str) -> tuple[str, int]:
    there = _LISTS[identity[0]]
    for at, one in enumerate(getattr(model, there)):
        if one.id == identity:
            return there, at
    raise LookupError(identity)

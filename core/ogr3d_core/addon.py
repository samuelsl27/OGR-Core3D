# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""What a program says of itself, and what it adds to a project: its data, its orders, its
groups of properties and its notices. It says what each datum is, and with that they are
checked, followed, undone and saved like those of every project.
"""
from __future__ import annotations

import keyword
import re
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import NamedTuple

from . import form, kinds, notices, review, written
from .kinds import Kind, Record, Where
from .model import WEIGHTS, Assumed, Group, Model, Program
from .notices import Level, Notice, Refused

__all__ = ["Addon", "Order", "Shape"]

_NAME = "[a-z][a-z0-9_]*"
_NOTHING: Mapping[str, object] = MappingProxyType({})
#: What the orders of every project begin with, and those of a material: see :mod:`orders`.
#: A program or a group called like that would hide them.
BEGIN = ("project", "file", "material", "piece", "notice")
OF_A_MATERIAL = ("add", "copy", "set", "remove")


class Shape(NamedTuple):
    """How some data are, those of a program or those of a group of properties. ``of`` is
    what each one is, a :func:`kinds.record`, and ``version`` goes up when that changes.
    ``convert`` is given the version that some data were in and the data, as they are in the
    file, and gives them as they are now. It is not needed if there are only new ones: a new
    datum that says ``since`` which version it is there is put with what it starts with."""

    of: Kind
    version: int = 1
    convert: Callable[[int, dict[str, object]], Mapping[str, object]] | None = None


class Order(NamedTuple):
    """An order of a program. Its ``name`` begins with that of the program and a point, and
    ``takes`` is what each of its data is. ``work`` is given the model, the data of the
    program as they are, and what the order was given: pieces, materials and files come as
    identities, and what was not given is not there. It gives the data as they are left,
    and does not touch the ones it got. It can raise ``Refused``, and then nothing changes."""

    name: str
    takes: Mapping[str, Kind]
    work: Callable[[Model, Record, dict[str, object]], Mapping[str, object]]


@dataclass(frozen=True)
class Addon:
    """A program, for the projects that it makes and opens. ``name`` is how it is called
    inside them, in small letters, and does not change even if the program is called
    something else. ``extension`` is that of its new projects, with its point. ``data`` is
    what it keeps in a project, and ``orders``, what changes it.

    ``groups`` are the properties that it adds to the materials, by the name of each group.
    They are given with the order ``material.`` and that name, are empty until somebody
    gives them, and are the same for all the programs that say that they have that group.
    ``needs`` are the ones without which it cannot calculate: ``unit_weight``,
    ``saturated_unit_weight``, a group, with all that it has, or one of its properties,
    like ``example_strength.cohesion``.

    ``check`` is given the model and the data of the program, and gives what there is to
    say of them: what stops the calculation, and what is worth a look. The model may be
    half done, and name what is not there any more. The name of each notice begins with that
    of the program and a point.

    ``python`` is where Python finds this same object, its module and its name there, like
    ``example_slope.about.PROGRAM``. The scripts of its projects bring it from there, and
    without it there are none. Raises ``ValueError`` if something of this cannot be."""

    name: str
    version: str
    extension: str
    data: Shape | None = None
    orders: tuple[Order, ...] = ()
    groups: Mapping[str, Shape] = _NOTHING
    needs: tuple[str, ...] = ()
    check: Callable[[Model, Record], Iterable[Notice]] | None = None
    python: str = ""

    def __post_init__(self) -> None:
        if not re.fullmatch(_NAME, self.name):
            raise ValueError(f"{self.name!r} is not a name: it has small letters, figures and _")
        if self.name in BEGIN:
            raise ValueError(f"{self.name!r} is what some orders of every project begin with")
        if not self.version or not self.version.isprintable():
            raise ValueError("a program says its version")
        if not re.fullmatch(r"\.\w+", self.extension):
            raise ValueError(f"{self.extension!r} is not an extension, like .abc")
        if self.python and ("." not in self.python or not all(
                one.isascii() and one.isidentifier() and not keyword.iskeyword(one) for one in self.python.split("."))):
            raise ValueError(f"{self.python!r} is not a module and a name in it, like example_slope.about.PROGRAM")
        if self.data is not None:
            _look_at(self.data)
            try:
                kinds.admit(self.data.of, {}, ())
            except Refused as error:
                raise ValueError(f"a new project has none of its data, and they cannot be empty: {error}") from None
        elif self.orders:
            raise ValueError("its orders have nothing to change: it has no data")
        if len({one.name for one in self.orders}) != len(self.orders):
            raise ValueError("two orders have the same name")
        for one in self.orders:
            if not re.fullmatch(rf"{self.name}(\.{_NAME})+", one.name):
                raise ValueError(f"{one.name!r} is not the name of an order of {self.name}: it is like {self.name}.support.add")
            if not all(_can_be_given(each) and isinstance(kind, Kind) for each, kind in one.takes.items()):
                raise ValueError(f"what {one.name} takes has names that can be written in Python, and is described with the kinds")
        for name, shape in self.groups.items():
            if not re.fullmatch(_NAME, name) or name in OF_A_MATERIAL:
                raise ValueError(f"{name!r} cannot be the name of a group")
            _look_at(shape)
            for each, kind in shape.of.fields:
                if each == "material" or not _can_be_given(each):
                    raise ValueError(f"{name}.{each} cannot be written in the order that gives it: choose another name")
                if kind.must or kind.start is not None or _names_something(kind):
                    raise ValueError(f"{name}.{each}: a property starts empty, and does not name other things")
        for need in self.needs:
            group, _, each = need.partition(".")
            if need not in WEIGHTS and (group not in self.groups or each and each not in dict(self.groups[group].of.fields)):
                raise ValueError(f"{need} is not a property that it can need")

    def kept(self, model: Model) -> Record:
        """What it has in ``model``: if it has nothing yet, what its data start with."""
        if self.data is None:
            return Record({})
        mine = model.programs.get(self.name)
        return mine.data if mine else kinds.admit(self.data.of, {}, ())


def keeps(program: Addon, data: Record) -> Program:
    """``data``, which are of ``program``, as they go in a model, with what each one is."""
    shape = program.data or Shape(Kind("record"))
    return Program(shape.version, tuple(sorted(program.groups)), shape.of, data)


def _look_at(shape: object) -> None:
    if not isinstance(shape, Shape) or not isinstance(shape.of, Kind) or shape.of.kind != "record":
        raise ValueError("its data are a Shape of a record")
    try:
        kinds.read_kind(kinds.write_kind(shape.of), ())
    except Refused as error:
        raise ValueError(f"its data are described with something that only a project has: {error}") from None
    if type(shape.version) is not int or shape.version < 1:
        raise ValueError("the version of some data is 1, 2...")


def _can_be_given(name: str) -> bool:
    """In a script, each datum goes with its name: ``length=3``."""
    return bool(re.fullmatch(_NAME, name)) and not keyword.iskeyword(name)


def _names_something(kind: Kind) -> bool:
    return kind.kind in ("piece", "material", "file", "faces", "point") or any(
        _names_something(one) for one in (*([kind.of] if kind.of else []), *(each for _, each in kind.fields)))


def looked(program: Addon, model: Model) -> tuple[Notice, ...]:
    """What ``program`` has to say of ``model``, besides what is said of all of them."""
    found = tuple(program.check(model, program.kept(model))) if program.check else ()
    for one in found:
        if not one.name.startswith(f"{program.name}.") or one.level not in (Level.STOPS, Level.WARNS):
            raise ValueError(f"{one.name} has to begin with {program.name} and a point, and it stops or warns")
    return found


# ------------------------------------------- a project that comes from another version


def fitted(program: Addon, model: Model, who: str) -> tuple[Model, tuple[Notice, ...]]:
    """``model``, which has been opened, with what is of ``program`` as it is in this version
    of it, and what there is to tell. ``who`` saved it. Raises ``Refused`` if something is of
    a later version, or is another thing with the same name."""
    told: list[Notice] = []
    new: dict[Where, str] = {}  # once for each datum, and not for each thing that has it

    def passed(shape: Shape | None, version: int, is_: Kind, where: Where) -> bool:
        """Whether it has to be converted."""
        known = shape.version if shape else 0
        kinds.admit(kinds.whole(least=1), version, (*where, ("version", None)))
        if version > known:
            raise Refused(notices.LATER_SHAPE.notice(where, found=version, known=known))
        if version == known and is_ != shape.of:
            raise Refused(notices.ANOTHER_SHAPE.notice(where, who=who))
        if version < known:
            told.append(notices.CONVERTED.notice(where, found=version, known=known))
        return version < known

    def converted(shape: Shape, version: int, is_: Kind, data: Record, where: Where, what: Where) -> Record:
        given = kinds.plain(is_, data)
        if shape.convert:
            try:
                given = shape.convert(version, given)
            except Exception as error:  # of the program, or of somebody who has changed the file by hand
                raise Refused(notices.NOT_CONVERTED.notice(what[:1], found=version, known=shape.version, who=who)) from error
        made = kinds.admit(shape.of, given, where, beyond=[])
        new.update({(*what, *((name, None) for name in way)): value for way, value in written.put(shape.of, given, version, ())})
        return made

    programs, groups, materials = dict(model.programs), dict(model.groups), list(model.materials)
    if mine := programs.get(program.name):
        where, shape, data = (("programs", program.name),), program.data, mine.data
        if passed(shape, mine.version, mine.is_, where):
            where = (*where, ("data", None))
            data = converted(shape, mine.version, mine.is_, data, where, where)
        programs[program.name] = keeps(program, data)
    for name, shape in program.groups.items():
        version, is_ = groups.get(name) or (shape.version, shape.of)  # if no material has it there is nothing to look at
        if passed(shape, version, is_, (("groups", name),)):
            groups[name] = Group(shape.version, shape.of)
            for at, one in enumerate(materials):
                if name in one.groups:
                    values = converted(shape, version, is_, one.groups[name], (("materials", review.called(one)), ("groups", name)),
                                       (("groups", name),))
                    materials[at] = one._replace(groups=Record({**one.groups, name: values}))
    assumed = (Assumed(form.common()["format"], ".".join(part for each in way for part in each if part), value) for way, value in new.items())
    told += [notices.ASSUMED.notice(tuple((kinds.label(kind), name) for kind, name in way), value=value) for way, value in new.items()]
    return model._replace(programs=Record(programs), groups=Record(groups), materials=tuple(materials),
                          assumed=(*model.assumed, *assumed)), tuple(told)

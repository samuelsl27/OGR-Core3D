# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""The orders that every project has. Each one has a name and some data, and gives
another model. What it is given is always in the units and with the signs of the file,
whatever the ones the project is seen in, and names a piece, a material or a file by its
name.
"""
from __future__ import annotations

import datetime
import math
import os
import unicodedata
from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from dataclasses import replace
from functools import cache
from types import MappingProxyType
from typing import NamedTuple

from . import addon, archive, kinds, notices, review, written
from . import model as models
from .addon import Addon
from .archive import Copy, Desk
from .kinds import Find, Kind, Record, Where
from .model import Accepted, File, Group, Material, Model, Piece, Program
from .notices import Amount, Level, Notice, Refused, Way

__all__: list[str] = []  # for this repository only: not promised

_NOTHING: Mapping[str, object] = MappingProxyType({})
#: Where the things that are named are.
_THERE = {"piece": "pieces", "material": "materials", "file": "files"}
#: Where a new name is, in an order.
_HERE: Where = (("name", None),)
#: And where a file is said.
_PATH: Where = (("path", None),)
_KILOMETRE = 1000.0


class Done(NamedTuple):
    """What an order gives: the model, what there is to tell, and what it took from
    outside, like the day, which goes in the script with what it was given."""

    model: Model
    told: tuple[Notice, ...] = ()
    taken: Mapping[str, object] = _NOTHING


class Order(NamedTuple):
    """An order: its name, what each of its data is, and what it does with the model."""

    name: str
    takes: Mapping[str, Kind]
    work: Callable[[Model, dict[str, object], Desk], Done]


class Said(NamedTuple):
    """An order that was given, to say it again: with names, and with what it took."""

    order: str
    data: dict[str, object]


def perform(order: Order, model: Model, data: Mapping[str, object], desk: Desk) -> tuple[Done, Said]:
    """Give ``order``. Raises ``Refused`` if it cannot be done: ``model`` is as it was."""
    where = (("order", order.name),)
    given = take(order.takes, data, where, by_name(model))
    try:
        done = order.work(model, given, desk)
    except Refused as error:
        raise Refused(error.notice._replace(where=(*where, *error.notice.where))) from None
    done = _with_origin(model, done, [point for name, one in given.items() for _, point in kinds.points(order.takes[name], one, ())])
    with_names = take(order.takes, data, where, by_name(model, gives_name=True))
    said = {**{name: None if one is None else kinds.plain(order.takes[name], one) for name, one in with_names.items()}, **done.taken}
    return done._replace(model=_tidy(model, done.model)), Said(order.name, {name: said[name] for name in order.takes if name in said})


def take(takes: Mapping[str, Kind], data: Mapping[str, object], where: Where, find: Find) -> dict[str, object]:
    """What has been given to an order, as the model keeps it. What has not been given is
    not there, and ``None`` is to leave it empty."""
    for name in data:
        if name not in takes:
            raise Refused(notices.UNKNOWN_FIELD.notice(where, name=name, names=tuple(takes)))
    found = {}
    for name, kind in takes.items():
        way = (*where, (kinds.label(name), None))
        if data.get(name) is None and kind.must:
            raise Refused(notices.MISSING_FIELD.notice(way))
        if name in data:
            found[name] = None if data[name] is None else kinds.admit(kind, data[name], way, find)
    return found


# -------------------------------------------------------------------- names


def by_name(model: Model, gives_name: bool = False) -> Find:
    """How an order says which piece, material or file it speaks of. It gives its identity,
    or its name as it is written in the model."""

    def find(what: str, name: object, where: Where) -> str:
        if not isinstance(name, str):
            raise Refused(notices.NOT_A_TEXT.notice(where, value=kinds.shown(name)))
        things = getattr(model, _THERE[what])
        those = [one for one in things if review.same(one.name) == review.same(name)]
        if not those and things:
            names = tuple(review.called(one) for one in things)
            if len(names) > review.FIRST:
                raise Refused(notices.NO_SUCH_OF_MANY.notice(where, name=name, count=len(names), names=names[:review.FIRST]))
            raise Refused(notices.NO_SUCH.notice(where, name=name, names=names))
        if not those:
            raise Refused(notices.NONE_YET.notice(where, name=name))
        one = next((one for one in those if one.name == name), those[0])
        return one.name if gives_name else one.id

    return find


def new_name(model: Model, there: str, name: str, where: Where, but: str = "") -> str:
    """``name`` as it is kept, for something of the list ``there``: without spaces at its
    sides, and its accents always written in the same way. It cannot be empty, nor that of
    another one. ``but`` is the identity of the one that is changing its name."""
    name = unicodedata.normalize("NFC", name.strip())
    if not name:
        raise Refused(notices.NAME_EMPTY.notice(where))
    for one in getattr(model, there):
        if one.id != but and review.same(one.name) == review.same(name):
            raise Refused(notices.NAME_TAKEN.notice(where, (one.id,), name=one.name))
    return name


def _with_origin(before: Model, done: Done, points: list[tuple[float, ...]]) -> Done:
    """With an origin if there was none and these points, which have come in with the order,
    are too far from zero. And telling what is left far from the origin, if it was not."""
    after = done.model
    if before.project.origin is None and after.project.origin is None and any(
            abs(one) > review.FAR for point in points for one in point[:2]):
        origin = tuple(math.floor(min(point[axis] for point in points) / _KILOMETRE) * _KILOMETRE for axis in (0, 1))
        after = after._replace(project=after.project._replace(origin=origin))
        x, y = (Amount(one, "length") for one in origin)
        done = Done(after, (*done.told, notices.ORIGIN_PUT.notice(x=x, y=y)), done.taken)
    if (after.project.origin, after.files, after.programs) != (before.project.origin, before.files, before.programs):
        were = set(review.far(before))
        done = done._replace(told=(*done.told, *review.together(one for one in review.far(after) if one not in were)))
    return done


def _tidy(before: Model, model: Model) -> Model:
    """What was taken out is only remembered while something names it, and what a group has,
    while there is a material with it."""
    if model.materials is not before.materials:
        were, are = ({name for one in each.materials for name in one.groups} for each in (before, model))
        if were - are:
            model = model._replace(groups=Record({name: one for name, one in model.groups.items() if name not in were - are}))
    if model.gone:
        named = review.all_named(model)
        model = model._replace(gone=tuple(one for one in model.gone if one.id in named))
    return model


# ------------------------------------------------------------------- the orders


def as_in(part: str, *names: str, must: bool = False) -> dict[str, Kind]:
    """What each of those data is, as the format says it for a part of the model. ``must``
    is whether they have to be given."""
    inside = dict(written.common().fields)[part]
    inside = dict((inside.of or inside).fields)
    return {name: replace(inside[name], must=must, start=None) for name in names}


def _taken_out(model: Model, there: str, identity: str) -> Done:
    """Without it, and saying who was using it."""
    places = review.users(model, identity)
    where = ((there, review.called(models.find(model, identity))),)
    about = dict.fromkeys(one for _, those in places for one in those)
    told = notices.LEFT_WITHOUT.notice(where, (identity, *about), places=review.first_ones([Way(way) for way, _ in places]))
    return Done(models.take_out(model, identity), (told,) if places else ())


def _project_set(model: Model, given: dict[str, object], desk: Desk) -> Done:
    return Done(model._replace(project=model.project._replace(**{name: one or "" for name, one in given.items()})))


def _project_units(model: Model, given: dict[str, object], desk: Desk) -> Done:
    return Done(model._replace(project=model.project._replace(seen_in=given["seen_in"])))


def _material_add(model: Model, given: dict[str, object], desk: Desk) -> Done:
    name = new_name(model, "materials", given["name"], _HERE)
    color = given.get("color") or _free_color(model)
    return Done(models.add(model, Material("", name, color, given.get("unit_weight"), given.get("saturated_unit_weight"),
                                           models.NO_GROUPS))[0])


def _material_copy(model: Model, given: dict[str, object], desk: Desk) -> Done:
    name = new_name(model, "materials", given["name"], _HERE)
    return Done(models.add(model, models.find(model, given["material"])._replace(name=name, color=_free_color(model)))[0])


def _material_set(model: Model, given: dict[str, object], desk: Desk) -> Done:
    identity = given.pop("material")
    if "name" in given:
        given["name"] = new_name(model, "materials", given["name"] or "", _HERE, but=identity)
    if "color" in given:
        given["color"] = given["color"] or _free_color(model, but=identity)
    return Done(models.put(model, models.find(model, identity)._replace(**given)))


def _material_remove(model: Model, given: dict[str, object], desk: Desk) -> Done:
    return _taken_out(model, "materials", given["material"])


def _free_color(model: Model, but: str = "") -> str:
    """A color that no other material has, of those of OGR Core while there are some left."""
    from ogr_core.materials.palette import next_material_color  # here, for it loads all of its materials

    return next_material_color(one.color for one in model.materials if one.id != but)


def _piece_add(model: Model, given: dict[str, object], desk: Desk) -> Done:
    name = new_name(model, "pieces", given["name"], _HERE)
    return Done(models.add(model, Piece("", name, given["role"], given.get("material"), given.get("file")))[0])


def _piece_set(model: Model, given: dict[str, object], desk: Desk) -> Done:
    identity = given.pop("piece")
    if "name" in given:
        given["name"] = new_name(model, "pieces", given["name"] or "", _HERE, but=identity)
    if "role" in given and given["role"] is None:
        raise Refused(notices.MISSING_FIELD.notice((("role", None),)))
    return Done(models.put(model, models.find(model, identity)._replace(**given)))


def _piece_move(model: Model, given: dict[str, object], desk: Desk) -> Done:
    identity, before = given["piece"], given.get("before")
    if before == identity:
        return Done(model)
    others = [one for one in model.pieces if one.id != identity]
    at = next((at for at, one in enumerate(others) if one.id == before), len(others))
    return Done(model._replace(pieces=(*others[:at], models.find(model, identity), *others[at:])))


def _piece_remove(model: Model, given: dict[str, object], desk: Desk) -> Done:
    return _taken_out(model, "pieces", given["piece"])


def _project_origin(model: Model, given: dict[str, object], desk: Desk) -> Done:
    if "origin" not in given:  # None is to be without one, and has to be said
        raise Refused(notices.MISSING_FIELD.notice((("origin", None),)))
    return Done(model._replace(project=model.project._replace(origin=given["origin"])))


def _file_bring(model: Model, given: dict[str, object], desk: Desk) -> Done:
    from_, to = _corners(given)
    path, wrong = given["path"], desk.not_right(model.files)
    copy, found = _bring(given, desk)
    for one in model.files:
        if (one.bytes, one.sha256) == copy:
            if one.unit != given["unit"] or from_ and (from_, to) != (one.from_, one.to):
                raise Refused(notices.ALREADY_OTHERWISE.notice(_PATH, (one.id,), name=one.name))
            return Done(model, (*found, *_already(one, wrong)))
    name, told = _file_name(model, path)
    day = given.get("day") or _today()
    made, identity = models.add(model, File("", name, "", *copy, day, given["unit"], from_, to))
    made = models.put(made, models.find(made, identity)._replace(inside=archive.inside(identity, name)))
    return Done(made, (*found, *told), {**_brought(path, copy), "day": day})


def _file_change(model: Model, given: dict[str, object], desk: Desk) -> Done:
    from_, to = _corners(given)
    path, old, wrong = given["path"], models.find(model, given["file"]), desk.not_right(model.files)
    copy, found = _bring(given, desk)
    if (old.bytes, old.sha256) == copy:
        new = old._replace(from_=from_, to=to) if from_ else old
        told = _already(old, wrong) if new == old or old.sha256 in wrong else ()
        return Done(models.put(model, new), (*found, *told), _brought(path, copy))
    name, told = _file_name(model, path, but=old.id)
    day = given.get("day") or _today()
    new = File(old.id, name, archive.inside(old.id, name), *copy, day, old.unit, from_, to)
    return Done(models.put(model, new), (*found, *told), {**_brought(path, copy), "day": day})


def _file_remove(model: Model, given: dict[str, object], desk: Desk) -> Done:
    return _taken_out(model, "files", given["file"])


def _bring(given: dict[str, object], desk: Desk) -> tuple[Copy, tuple[Notice, ...]]:
    """Copy the file that an order says, and what there is to tell. If it is also said which
    one it was, as in a script, it is looked for, and it is told if it is not that one."""
    path, was = given["path"], Copy(given.get("bytes"), given.get("sha256"))
    if was == (None, None):
        return desk.bring(path, _PATH), ()
    if None in was:
        raise Refused(notices.MISSING_FIELD.notice((("bytes" if was.bytes is None else "sha256", None),)))
    there, name = desk.places.find(path, was, _PATH)
    copy, where = desk.bring(there, _PATH), (("files", os.path.basename(path)),)
    if copy != was:
        return copy, (notices.NOT_THAT_FILE.notice(where),)
    return copy, () if name == os.path.basename(path) else (notices.FOUND_AS.notice(where, name=name),)


def _brought(path: str, copy: Copy) -> dict[str, object]:
    """What goes in the script of a file that has been brought: its name, and what is needed
    to know it again wherever it is. Its folder is not said."""
    return {"path": os.path.basename(path), **copy._asdict()}


def _already(one: File, wrong: set[str]) -> tuple[Notice, ...]:
    """That file was already in the project, and if its copy was not right, now it is."""
    wording = notices.COPY_PUT_RIGHT if one.sha256 in wrong else notices.ALREADY_HERE
    return (wording.notice((("files", one.name),), (one.id,)),)


def _corners(given: dict[str, object]) -> tuple:
    """Between which coordinates a file is, or nothing if it is not said."""
    from_, to = given.get("from_"), given.get("to")
    if (from_ is None) != (to is None):
        raise Refused(notices.MISSING_FIELD.notice((("from" if from_ is None else "to", None),)))
    for axis, low, high in zip("xy", from_ or (), to or ()):
        if low > high:
            raise Refused(notices.BACKWARDS.notice((("from", None), (axis, None)), low=Amount(low, "length"),
                                                   high=Amount(high, "length")))
    return from_, to


def _file_name(model: Model, path: str, but: str = "") -> tuple[str, tuple[Notice, ...]]:
    """What a file is called in the project: as it was, if no other one is called like that."""
    first = os.path.basename(path)
    stem, ending = os.path.splitext(first)
    name, number, taken = first, 1, ""
    while True:
        try:
            name = new_name(model, "files", name, _PATH, but)
        except Refused as error:
            if error.notice.name != notices.NAME_TAKEN.name:
                raise
            taken = taken or dict(error.notice.values)["name"]
            number += 1
            name = f"{stem} ({number}){ending}"
        else:
            return name, (notices.RENAMED.notice((("files", name),), name=taken, new=name),) if taken else ()


def _today() -> str:
    return datetime.date.today().isoformat()


def of_notices(look: Callable[[Model], Iterable[Notice]]) -> Mapping[str, Order]:
    """The orders to accept a notice, by its name, and to have it told again. ``look`` gives
    what there is to say of a model."""
    way: Where = (("notice", None),)

    def one_of(names: Iterable[str], name: str) -> None:
        names = tuple(dict.fromkeys(names))
        if name not in names:
            raise Refused((notices.NO_SUCH if names else notices.NONE_YET).notice(way, name=name, **({"names": names} if names else {})))

    def accept(model: Model, given: dict[str, object], desk: Desk) -> Done:
        name, found = given["notice"], tuple(look(model))
        those = [one for one in found if one.name == name]
        if any(one.level is Level.STOPS for one in those):
            raise Refused(notices.HAS_TO_BE_SOLVED.notice(way, name=name))
        one_of((one.name for one in found if one.level is not Level.STOPS), name)
        new = Accepted(name, tuple(each for one in those for each in review.about_what(one)))
        row = [new if one.notice == name else one for one in model.accepted]
        return Done(model._replace(accepted=tuple(row if new in row else [*row, new])))

    def restore(model: Model, given: dict[str, object], desk: Desk) -> Done:
        one_of((one.notice for one in model.accepted), given["notice"])
        return Done(model._replace(accepted=tuple(one for one in model.accepted if one.notice != given["notice"])))

    takes = {"notice": kinds.text(must=True)}
    return {"notice.accept": Order("notice.accept", takes, accept), "notice.restore": Order("notice.restore", takes, restore)}


def of_program(program: Addon) -> Mapping[str, Order]:
    """Those that ``program`` adds, and the one of each of its groups of properties. Its own
    only change what it keeps, which has to be like it says that it is."""

    def made(one: addon.Order) -> Order:
        def work(model: Model, given: dict[str, object], desk: Desk) -> Done:
            before = program.kept(model)
            after = _admitted(program.data.of, one.work(model, before, given), before)
            if after == before:
                return Done(model)
            mine = Program(program.data.version, program.needs, program.data.of, after)
            return Done(model._replace(programs=Record({**model.programs, program.name: mine})))

        return Order(one.name, one.takes, work)

    return {**{one.name: made(one) for one in program.orders},
            **{f"material.{name}": _of_group(name, shape) for name, shape in program.groups.items()}}


def _of_group(name: str, shape: addon.Shape) -> Order:
    """The order that gives a material its properties of that group."""
    def work(model: Model, given: dict[str, object], desk: Desk) -> Done:
        one = models.find(model, given.pop("material"))
        values = {**{each: None for each, _ in shape.of.fields}, **one.groups.get(name, {}), **given}
        groups = {each: kept for each, kept in one.groups.items() if each != name}
        if any(value is not None for value in values.values()):
            groups[name] = Record(values)
            model = model._replace(groups=Record({**model.groups, name: Group(shape.version, shape.of)}))
        return Done(models.put(model, one._replace(groups=Record(groups))))

    return Order(f"material.{name}", {"material": kinds.material(must=True), **dict(shape.of.fields)}, work)


def _admitted(kind: Kind, after: object, before: Record) -> Record:
    """``after`` as the model keeps it. What is beyond its limits is refused, unless it was
    already like that: then it can be put right little by little."""
    beyond: list[Notice] = []
    after = kinds.admit(kind, after, (), beyond=beyond)
    if beyond:
        were: list[Notice] = []
        kinds.admit(kind, before, (), beyond=were)
        left = Counter((one.name, one.values) for one in were)
        for one in beyond:
            if left[one.name, one.values] == 0:
                raise Refused(one)
            left[one.name, one.values] -= 1
    return after


@cache
def common() -> Mapping[str, Order]:
    """The orders of every project, by their name. Those of the notices are in
    :func:`of_notices`, and those of a program, in :func:`of_program`."""
    material, piece = kinds.material(must=True), kinds.piece(must=True)
    weighs = as_in("materials", "color", "unit_weight", "saturated_unit_weight")
    file, path = kinds.file(must=True), {"path": kinds.text(must=True)}
    # as in the model, for from cannot be written in Python
    about_it = {"from_": as_in("files", "from")["from"], **as_in("files", "to", "day", "bytes", "sha256")}
    every = (
        Order("project.set", as_in("project", "title", "author", "company", "comments"), _project_set),
        Order("project.units", as_in("project", "seen_in", must=True), _project_units),
        Order("project.origin", as_in("project", "origin"), _project_origin),
        Order("file.bring", {**path, **as_in("files", "unit", must=True), **about_it}, _file_bring),
        Order("file.change", {"file": file, **path, **about_it}, _file_change),
        Order("file.remove", {"file": file}, _file_remove),
        Order("material.add", {**as_in("materials", "name", must=True), **weighs}, _material_add),
        Order("material.copy", {"material": material, **as_in("materials", "name", must=True)}, _material_copy),
        Order("material.set", {"material": material, **as_in("materials", "name"), **weighs}, _material_set),
        Order("material.remove", {"material": material}, _material_remove),
        Order("piece.add", {**as_in("pieces", "name", "role", must=True), **as_in("pieces", "material", "file")}, _piece_add),
        Order("piece.set", {"piece": piece, **as_in("pieces", "name", "role", "material", "file")}, _piece_set),
        Order("piece.move", {"piece": piece, "before": kinds.piece()}, _piece_move),
        Order("piece.remove", {"piece": piece}, _piece_remove),
    )
    return MappingProxyType({one.name: one for one in every})

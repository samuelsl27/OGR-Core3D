# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""What there is to say of a model that is already there: what an order would not have
admitted, what names something that is not in it, and what it has of others."""
from __future__ import annotations

import unicodedata
from collections.abc import Collection, Iterator

from . import kinds, notices, written
from .kinds import Where
from .model import Model, find, local
from .notices import Level, Notice, Way, Wording

__all__: list[str] = []  # for this repository only: not promised

#: The lists whose things have a name of their own.
_NAMED = ("files", "materials", "pieces")


#: A place of a model, and the identity of what it is in, if it has one.
type Place = tuple[Where, tuple[str, ...]]
#: Of a long list, how many are said.
FIRST = 12
#: How far from the origin is far, in plan and in metres. Up to there two points 1 mm apart
#: are still two in single precision, which is what the window draws with.
FAR = 10000.0


def same(name: str) -> str:
    """What two names have in common if they are the same one: capitals do not count, nor
    the spaces at the sides, nor how a letter with an accent is written."""
    return unicodedata.normalize("NFC", unicodedata.normalize("NFC", name.strip()).casefold())


def impossible(model: Model) -> tuple[Notice, ...]:
    """What is in ``model`` and an order would not have admitted: somebody has written it by
    hand, or a program that had a mistake. The model is as it was found, and with any of
    this it is not calculated."""
    found: list[Notice] = []

    def look(kind: kinds.Kind, value: object, where: Where, about: tuple[str, ...] = ()) -> None:
        beyond: list[Notice] = []
        kinds.admit(kind, value, where, beyond=beyond)
        found.extend(one._replace(level=Level.STOPS, about=about) for one in beyond)

    said = written.parts(model)
    for name, kind in written.common().fields:
        if name not in _NAMED and name in said:
            look(kind, said[name], ((kinds.label(name), None),))
    for program, kept in model.programs.items():
        look(kept.is_, said["programs"][program]["data"], (("programs", program), ("data", None)))
    for there in _NAMED:
        kind = dict(written.common().fields)[there].of
        for one, given in zip(getattr(model, there), said[there]):
            where = ((there, called(one)),)
            look(kind, given, where, (one.id,))
            for group, values in given.get("groups", {}).items():
                look(model.groups[group].is_, values, (*where, ("groups", group)), (one.id,))
        found += _names(there, getattr(model, there))
    for where, identity, about in _naming(model):
        if find(model, identity) is None:
            last = dict(model.gone).get(identity, identity)
            found.append(notices.NOT_THERE.notice(where, (*about, identity), name=last))
    return tuple(found)


def damaged(model: Model, those: Collection[str]) -> tuple[Notice, ...]:
    """The files of ``model`` whose copy is damaged: ``those`` are the SHA-256 of what should
    be there and is not. With any of them it is not calculated."""
    return tuple(notices.DAMAGED_COPY.notice((("files", called(one)),), (one.id,)) for one in model.files if one.sha256 in those)


def called(thing: object) -> str:
    """How a piece, a material or a file is called where it is spoken of."""
    return thing.name.strip() or thing.id


def _names(there: str, things: tuple) -> list[Notice]:
    """Each one has a name, and it is not that of another one of its class."""
    found, seen = [], {}
    for one in things:
        if same(one.name):
            seen.setdefault(same(one.name), []).append(one)
        else:
            found.append(notices.NO_NAME.notice(((there, one.id),), (one.id,)))
    for those in seen.values():
        if len(those) > 1:
            found.append(notices.SAME_NAME.notice(((there, None),), tuple(one.id for one in those), count=len(those),
                                                  name=called(those[0])))
    return found


def gather(few: Wording, many: Wording, places: tuple[Place, ...], where: Where = (), about: tuple[str, ...] = (),
           **values: object) -> Notice:
    """One notice for all of ``places``. If there are more than ``FIRST`` it is said how
    many there are, and which ones are the first."""
    about = (*about, *dict.fromkeys(one for _, those in places for one in those))
    ways = tuple(Way(way) for way, _ in places[:FIRST])
    if len(ways) == len(places):
        return few.notice(where, about, places=ways, **values)
    return many.notice(where, about, places=ways, count=len(places), **values)


# ------------------------------------------------------- what is far away


def far(model: Model) -> tuple[Place, ...]:
    """The files that reach, and the points of a program that are, more than ``FAR`` from
    the origin in plan. If there is no origin there are none."""
    origin = model.project.origin
    if origin is None:
        return ()

    def is_far(point: tuple[float, ...]) -> bool:
        return any(abs(one) > FAR for one in local(origin, point[:2]))

    found = [(((("files", called(one)),)), (one.id,)) for one in model.files
             if any(corner and is_far(corner) for corner in (one.from_, one.to))]
    for program, kept in model.programs.items():
        found += [(where, ()) for where, point in kinds.points(kept.is_, kept.data, (("programs", program), ("data", None)))
                  if is_far(point)]
    return tuple(found)


# ------------------------------------------------------------ who uses what


def _naming(model: Model) -> Iterator[tuple[Where, str, tuple[str, ...]]]:
    """Each place where a piece, a material or a file is named, the identity that is there,
    and that of the piece that names it, if it is one."""
    for piece in model.pieces:
        for what in ("material", "file"):
            identity = getattr(piece, what)
            if identity is not None:
                yield (("pieces", called(piece)), (what, None)), identity, (piece.id,)
    for program, kept in model.programs.items():
        for where, identity in kinds.naming(kept.is_, kept.data, (("programs", program), ("data", None))):
            yield where, identity, ()


def all_named(model: Model) -> set[str]:
    """The identity of every piece, material and file that something names."""
    return {identity for _, identity, _ in _naming(model)}


def users(model: Model, identity: str) -> tuple[Place, ...]:
    """Each place where that piece, material or file is used, with the identity of the
    piece that it is in, if it is in one."""
    return tuple((where, about) for where, one, about in _naming(model) if one == identity)


def uses(model: Model, program: str) -> set[str]:
    """What the data of ``program`` use: identities, properties and groups. It is known
    from what it left written, and the program is not needed."""
    kept = model.programs[program]
    return kinds.named(kept.is_, kept.data) | set(kept.needs)


def strangers(model: Model, programs: Collection[str], groups: Collection[str]) -> tuple[Notice, ...]:
    """What ``model`` has of programs that are not among ``programs``, and the groups that
    are not among ``groups``. They are kept as they are."""
    found = []
    for wording, those, known in ((notices.OTHER_PROGRAMS, model.programs, programs), (notices.OTHER_GROUPS, model.groups, groups)):
        others = tuple(name for name in sorted(those) if name not in known)
        if others:
            found.append(wording.notice(names=others))
    return tuple(found)

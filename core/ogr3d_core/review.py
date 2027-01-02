# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""What there is to say of a model that is already there: what an order would not have
admitted, what names something that is not in it, and what it has of others."""
from __future__ import annotations

import re
import unicodedata
from collections import Counter
from collections.abc import Collection, Iterable, Iterator, Sequence

from . import kinds, notices, written
from .kinds import Where
from .model import WEIGHTS, AcceptedAbout, Material, Model, find, local, weights
from .notices import Amount, Level, Notice, Size, Way, Words, said

__all__: list[str] = []  # for this repository only: not promised

#: The lists whose things have a name of their own.
_NAMED = ("files", "materials", "pieces")
#: The roles of the pieces that are made of a material.
_OF_A_MATERIAL = ("body", "layer")

#: A place of a model, and the identity of what it is in, if it has one.
type Place = tuple[Where, tuple[str, ...]]
#: Of a long list, how many are said.
FIRST = 12
#: How far from the origin is far, in plan and in metres. Up to there two points 1 mm apart
#: are still two in single precision, which is what the window draws with.
FAR = 10000.0
_GAP = re.compile(r"\{(\w+)\}")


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


def apart(found: Iterable[Notice], program: str, groups: Collection[str]) -> tuple[Notice, ...]:
    """``found``, where what is wrong in the data of another program, or in a group that is
    not among ``groups``, only warns: it does not get to the calculation of ``program``, and
    cannot be put right with it."""
    def is_of_another(where: Where) -> bool:
        (kind, name), *more = where or ((None, None),)
        return kind == "programs" and name != program or bool(more) and more[0][0] == "groups" and more[0][1] not in groups

    other = notices.WRONG_IN_ANOTHER
    return tuple(one._replace(name=other.name, level=other.level, how=other.how, several="") if is_of_another(one.where) else one
                 for one in found)


def damaged(model: Model, those: Collection[str]) -> tuple[Notice, ...]:
    """The files of ``model`` whose copy is damaged: ``those`` are the SHA-256 of what should
    be there and is not. With any of them it is not calculated."""
    return tuple(notices.DAMAGED_COPY.notice((("files", called(one)),), (one.id,)) for one in model.files if one.sha256 in those)


def unfinished(model: Model, needs: Collection[str]) -> tuple[Notice, ...]:
    """What is still to be said before calculating: the material of a piece that has to have
    one, and what the calculation ``needs`` of each material that a piece uses. They are
    properties, or whole groups of them, as :class:`addon.Addon` says."""
    found = [notices.NO_MATERIAL.notice((("pieces", called(one)),), (one.id,)) for one in model.pieces
             if one.role in _OF_A_MATERIAL and one.material is None]
    used = {one.material for one in model.pieces}
    for one in model.materials:
        if one.id in used:
            found += [notices.EMPTY_PROPERTY.notice((("materials", called(one)), *way), (one.id,))
                      for need in needs for way in _empty(one, need)]
    return tuple(found)


def _empty(one: Material, need: str) -> Iterator[Where]:
    """Where it is empty what is needed of a material."""
    group, _, each = need.partition(".")
    if need in WEIGHTS:
        if weights(one)[WEIGHTS.index(need)] is None:
            yield ((kinds.label(need), None),)
    elif each:
        if group not in one.groups or one.groups[group][each] is None:
            yield (("groups", group), (kinds.label(each), None))
    elif group not in one.groups:
        yield (("groups", group),)
    else:
        yield from ((("groups", group), (kinds.label(name), None)) for name, value in one.groups[group].items() if value is None)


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


# ------------------------------------------------- several that are told together


def first_ones(things: Sequence[object]) -> tuple[object, ...]:
    """``things``, to say them in a notice. If there are more than ``FIRST``, those, and how
    many more."""
    left = len(things) - FIRST
    return (*things[:FIRST], *([Words("and {count} more", count=left)] if left > 0 else []))


def together(found: Iterable[Notice]) -> tuple[Notice, ...]:
    """A single notice for all those of ``found`` that are of the same class, with how many
    there are. They go as the first one of each class came."""
    classes: dict[tuple[str, Level], list[Notice]] = {}
    for one in found:
        classes.setdefault((one.name, one.level), []).append(one)
    return tuple(those[0] if len(those) == 1 else _one_of(those) for those in classes.values())


def _one_of(those: list[Notice]) -> Notice:
    first, each = those[0], [dict(one.values) for one in those]
    values: dict[str, object] = {"count": len(those)}
    for name, value in first.values:
        if all(type(one.get(name)) is Size for one in each):
            values[name] = Size(sum(one[name].bytes for one in each))
        elif all(one.get(name) == value for one in each):
            values[name] = value
    what, how, places = first.several, first.how, _ways(those)
    if not what or not places or not set(_GAP.findall(what + how)) <= {*values, "places"}:
        what, places = notices.IN_SEVERAL.what, those
        if first.name != notices.WRONG_IN_ANOTHER.name:  # of which there are several things to say, and only one way to go on
            how = notices.IN_SEVERAL.how
    values["places"] = first_ones(places)
    return first._replace(what=what, how=how, where=(), about=tuple(dict.fromkeys(one for each in those for one in each.about)),
                          values=tuple(sorted(values.items())))


def _ways(those: list[Notice]) -> list[Way]:
    """Where each one is, and nothing if it is not known of some. What they are is not said
    if it is the same for all, for the text says it."""
    if not all(one.where for one in those):
        return []
    same = len({one.where[0][0] for one in those}) == 1 and all(one.where[0][1] is not None for one in those)
    return [Way((("", one.where[0][1]), *one.where[1:]) if same else one.where) for one in those]


# ------------------------------------------------------ those that somebody has accepted


def about_what(one: Notice) -> tuple[AcceptedAbout, ...]:
    """What ``one`` is about and with which values, as it is kept when it is accepted. It has
    neither its name, which can change, nor a place in a list, nor the text of the notice.
    What is of a program, and has no identity, goes by the name of the program."""
    program, those = one.name.rpartition(".")[0], one.about or (str(one.where[0][1]) if one.where else "",)
    way = [f"{kind} {name}" if isinstance(name, str) else kind for kind, name in one.where[1:]]
    if program and not one.about:  # one that the program has given
        way, those = [*(kind for kind, _ in one.where[:1]), *way], (program,)
    values = ", ".join([*way, *(f"{name} = {_exact(value)}" for name, value in one.values)])
    return tuple(AcceptedAbout(_plain(each), _plain(values)) for each in those)


def _exact(value: object) -> str:
    """A value of a notice with all that it has, for a size is said with less."""
    if isinstance(value, float | int | Amount):
        return said(value)
    if isinstance(value, tuple):
        return f"({', '.join(_exact(one) for one in value)})"
    return str(value)


def _plain(text: str) -> str:
    """In one line, and without what could not be written in a file."""
    return "".join(one if one.isprintable() else " " for one in text)


def accepted(model: Model, found: Iterable[Notice]) -> tuple[list[Notice], list[Notice]]:
    """Those of ``found`` that have to be told, and those that somebody has accepted. They are
    accepted if all those of their class were already there, with the same values. What stops
    the calculation is always told."""
    classes: dict[str, list[Notice]] = {}
    for one in found:
        classes.setdefault(one.name, []).append(one)
    kept = {one.notice: Counter(one.about) for one in model.accepted}
    told: tuple[list[Notice], list[Notice]] = ([], [])
    for name, those in classes.items():
        seen = (name in kept and all(one.level is not Level.STOPS for one in those)
                and Counter(each for one in those for each in about_what(one)) <= kept[name])
        told[seen].extend(those)
    return told


# ---------------------------------------- what can be calculated, and is worth a look


def doubtful(model: Model) -> tuple[Notice, ...]:
    """What does not stop ``model`` from being calculated, and may not be what was wanted."""
    found = []
    for one in model.materials:
        where, above, below = ("materials", called(one)), one.unit_weight, one.saturated_unit_weight
        found += [notices.ZERO_WEIGHT.notice((where, (kinds.label(name), None)), (one.id,)) for name in WEIGHTS
                  if getattr(one, name) == 0.0]
        if above is not None and below is not None and 0.0 < below < above:
            found.append(notices.LIGHTER_BELOW.notice((where,), (one.id,), above=Amount(above, "unit_weight"),
                                                      below=Amount(below, "unit_weight")))
    used = all_named(model)
    found += [notices.UNUSED_MATERIAL.notice((("materials", called(one)),), (one.id,)) for one in model.materials if one.id not in used]
    found += [notices.UNUSED_COPY.notice((("files", called(one)),), (one.id,), takes=Size(one.bytes)) for one in model.files
              if one.id not in used]
    return (*found, *far(model))


def far(model: Model) -> tuple[Notice, ...]:
    """The files that reach, and the points of a program that are, more than ``FAR`` from
    the origin in plan, or from zero if there is none."""
    places = [((("files", called(one)),), (one.id,), tuple(corner for corner in (one.from_, one.to) if corner)) for one in model.files]
    for program, kept in model.programs.items():
        places += [(where, (), (point,)) for where, point in
                   kinds.points(kept.is_, kept.data, (("programs", program), ("data", None)))]
    return tuple(notices.FAR.notice(where, about, far=Amount(FAR, "length"), at=points) for where, about, points in places
                 if any(abs(one) > FAR for point in points for one in local(model.project.origin, point[:2])))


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
    """What ``program`` uses: the identities that its data name, and the properties and the
    groups that it needs. It is known from what it left written, and it is not needed."""
    kept = model.programs[program]
    return kinds.named(kept.is_, kept.data) | {need.partition(".")[0] for need in kept.needs}


def strangers(model: Model, programs: Collection[str], groups: Collection[str]) -> tuple[Notice, ...]:
    """What ``model`` has of programs that are not among ``programs``, and the groups that
    are not among ``groups``. They are kept as they are."""
    found = []
    for wording, those, known in ((notices.OTHER_PROGRAMS, model.programs, programs), (notices.OTHER_GROUPS, model.groups, groups)):
        others = tuple(name for name in sorted(those) if name not in known)
        if others:
            found.append(wording.notice(names=others))
    return tuple(found)

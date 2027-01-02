# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""A model as the text that goes in a project, and back.

It is JSON, so that it can be read without any program. The same model always gives the
same text, in which only who saved it changes, and a piece is a line, so that two
versions can be compared.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from collections.abc import Iterator
from functools import cache
from typing import NamedTuple

from . import form, kinds, notices
from .kinds import Kind, Record
from .model import PARTS, AcceptedAbout, Assumed, Group, Model, Program
from .notices import Notice, Refused, Words

__all__: list[str] = []  # for this repository only: not promised

#: What is longer goes in several lines.
_WIDTH = 120
#: How the copy of a file is called inside a project: its identity, and letters that any system can write.
_INSIDE = re.compile(r"files/(f\d+)_[A-Za-z0-9.-]*")
#: How many lists and records can be one inside another, which is what the engine reads.
_DEEPEST = 127


@cache
def common() -> Kind:
    """What every project has."""
    return kinds.read_kind(form.common()["model"], (), common=True)


def write(model: Model, program: str, version: str) -> str:
    """``model`` as text, saved by ``program`` in its ``version``."""
    said: dict[str, object] = {"format": form.common()["format"], "saved_by": {"program": program, "version": version}}
    given = parts(model)
    for name, kind in common().fields:
        if name not in said:
            said[name] = kind.value if kind.kind == "fixed" else given[name]
    return _lay(said, 0, 0) + "\n"


def parts(model: Model) -> dict[str, object]:
    """Each part of ``model``, by its name, with only what JSON has."""
    return {name: _plain(kind, getattr(model, name), model) for name, kind in common().fields if name in model._fields}


def _plain(kind: Kind, value: object, model: Model) -> object:
    """A part of the model with only what JSON has. What is empty is not there."""
    if kind.kind == "record":
        said = {name: _plain(one, datum(value, name), model) for name, one in kind.fields
                if one.kind != "data"}
        if dict(kind.fields).keys() >= {"is", "data"}:
            said["data"] = kinds.plain(value.is_, value.data)
        return {name: one for name, one in said.items() if one is not None}
    if kind.kind == "list":
        return [_plain(kind.of, one, model) for one in value]
    if kind.kind == "map":
        return {name: _plain(kind.of, value[name], model) for name in sorted(value)}
    if kind.kind == "groups":
        return {name: kinds.plain(model.groups[name].is_, value[name]) for name in sorted(value)} or None
    if kind.kind == "is":
        return {name: kinds.write_kind(one) for name, one in value.fields}
    return None if value is None else kinds.plain(kind, value)


def datum(thing: object, name: str) -> object:
    """What ``thing`` has with that name. ``from`` and ``is`` are words of Python: in a thing
    of the model they end in ``_``."""
    if isinstance(thing, Record):
        return thing[name]
    return getattr(thing, name if hasattr(thing, name) else f"{name}_")


def _lay(value: object, indent: int, before: int) -> str:
    """JSON, in one line if it fits after what goes ``before`` it, and if not, with a line
    for each thing inside. The outermost one is always in several."""
    said = json.dumps(value, ensure_ascii=False, allow_nan=False)
    if not isinstance(value, (dict, list)) or not value or (indent and before + len(said) < _WIDTH):
        return said
    margin = " " * (indent + 1)
    if isinstance(value, dict):
        names = [(f"{margin}{json.dumps(name, ensure_ascii=False)}: ", one) for name, one in value.items()]
    else:
        names = [(margin, one) for one in value]
    lines = ",\n".join(name + _lay(one, indent + 1, len(name)) for name, one in names)
    return f"{'{['[isinstance(value, list)]}\n{lines}\n{' ' * indent}{'}]'[isinstance(value, list)]}"


# ------------------------------------------------------------------- and back


class Read(NamedTuple):
    """What a text has: the model, the version of the format it was in, who saved it, what
    there is to tell, and its stamp, to know if another one is the same."""

    model: Model
    format: int
    program: str
    version: str
    notices: tuple[Notice, ...]
    stamp: str


def read(text: str | bytes) -> Read:
    """The model that is in ``text``. Raises ``Refused``, which says what happens, where and
    how to go on, if it is not a model, it is not well written, it is of a later version of
    the format or it has something that is not known. What is of its kind and only goes
    beyond its limits is read as it is, and :mod:`review` tells it."""
    try:
        said = _json(text if isinstance(text, str) else text.decode("utf-8"))
    except UnicodeDecodeError:
        raise Refused(notices.NOT_A_MODEL.notice()) from None
    found, known = said.get("format") if isinstance(said, dict) else None, form.common()["format"]
    if type(found) is not int or found < 1:
        raise Refused(notices.NOT_A_MODEL.notice())
    if found > known:
        raise Refused(notices.LATER_FORMAT.notice(found=found, known=known, who=_saved_by(said)))
    given = kinds.admit(common(), said, (), beyond=[])
    made = {name: _made(PARTS[name], given[name]) if name in PARTS else given[name] for name in Model._fields}
    made["programs"] = Record({name: _with_its_data(name, one) for name, one in made["programs"].items()})
    made["materials"] = tuple(one._replace(groups=_with_its_groups(number, one.groups, made["groups"]))
                              for number, one in enumerate(made["materials"], 1))
    made["accepted"] = tuple(one._replace(about=_made(AcceptedAbout, one.about)) for one in made["accepted"])
    new = dict(put(common(), said, found, ())) if found < known else {}
    made["assumed"] += tuple(Assumed(known, ".".join(way), value) for way, value in new.items())
    model = Model(**made)
    _check_identities(model)
    _check_places(model)
    told = tuple(notices.ASSUMED.notice(tuple((kinds.label(name), None) for name in way), value=value)
                 for way, value in new.items())
    return Read(model, found, given["saved_by"]["program"], given["saved_by"]["version"], told,
                hashlib.sha256(text.encode("utf-8") if isinstance(text, str) else text).hexdigest())


def put(kind: Kind, said: object, found: int, way: tuple[str, ...]) -> Iterator[tuple[tuple[str, ...], str]]:
    """What a text in version ``found`` of the format does not say and has a value to start
    with: the way to it, without saying which one of a list, and that value. What starts
    empty has not been put."""
    if kind.kind == "record":
        for name, one in kind.fields:
            if said.get(name) is not None:
                yield from put(one, said[name], found, (*way, name))
            elif one.since > found and one.start not in (None, "", ()):
                value = kinds.plain(one, one.start)
                yield (*way, name), value if isinstance(value, str) else json.dumps(value)
    elif kind.kind in ("list", "map"):
        for one in said.values() if kind.kind == "map" else said:
            yield from put(kind.of, one, found, way)


def _saved_by(said: dict) -> str | Words:
    """The program and the version that saved it, if they are where they always are."""
    who = said.get("saved_by")
    names = [who.get(name) for name in ("program", "version")] if isinstance(who, dict) else [None]
    return " ".join(names) if all(isinstance(name, str) for name in names) else Words("a later version")


def _made(what: type, given: object) -> object:
    """A thing of the model from the record that was read, or each one of several."""
    if isinstance(given, tuple):
        return tuple(_made(what, one) for one in given)
    if isinstance(given, Record) and given and all(isinstance(one, Record) for one in given.values()):
        return Record({name: _made(what, one) for name, one in given.items()})
    return what(**{name if name in what._fields else f"{name}_": one for name, one in given.items()}) if given else given


def _with_its_data(name: str, program: Program) -> Program:
    where = (("programs", name), ("data", None))
    return program._replace(data=kinds.admit(program.is_, program.data, where, beyond=[]))


def _with_its_groups(number: int, given: object, groups: Record[str, Group]) -> Record:
    found = {}
    for name, one in (given or {}).items():
        where = (("materials", number), ("groups", name))
        if name not in groups:
            raise Refused(notices.GROUP_NOT_SAID.notice(where))
        found[name] = kinds.admit(groups[name].is_, one, where, beyond=[])
    return Record(found)


def _check_identities(model: Model) -> None:
    """Each one is of only one thing, and its number has been given."""
    for there, count in (("pieces", "piece"), ("materials", "material"), ("files", "file")):
        last, seen = getattr(model.last, count), set()
        for number, one in enumerate(getattr(model, there), 1):
            if one.id in seen:
                raise Refused(notices.SAME_IDENTITY.notice(((there, number), ("id", None)), identity=one.id))
            if int(one.id[1:]) > last:
                raise Refused(notices.USED_IDENTITY.notice((("last", None), (count, None)), last=last, identity=one.id))
            seen.add(one.id)


def _check_places(model: Model) -> None:
    """Each copy is where it can be, and never outside."""
    for number, one in enumerate(model.files, 1):
        said = _INSIDE.fullmatch(one.inside)
        if said is None or said[1] != one.id:
            raise Refused(notices.NOT_INSIDE.notice((("files", number), ("inside", None)), value=one.inside))


# ------------------------------------------------------------------- the JSON


class _NotRead(ValueError):
    """Something that Python would read, and is not admitted."""


def _json(text: str) -> object:
    """What ``text`` says. Python takes as good an infinite number, one that is not a
    number and a name that is twice, of which it keeps the last one: here they are not."""
    try:
        try:
            said = json.loads(text, parse_float=_number, parse_int=_whole, parse_constant=_number, object_pairs_hook=_once)
        except _NotRead:  # what comes after it has not been looked at yet, and may be badly written
            json.loads(text, parse_float=len, parse_int=len, parse_constant=len)
            raise
    except json.JSONDecodeError as error:
        raise Refused(notices.NOT_WELL_WRITTEN.notice((("line", error.lineno),))) from None
    except RecursionError:  # one inside another, thousands of times
        raise Refused(notices.NOT_WELL_WRITTEN.notice((("line", 1),))) from None
    except _NotRead:
        raise Refused(_what_is_not_read(text)) from None
    inside = [said]
    for _ in range(_DEEPEST + 1):
        inside = [each for one in inside if isinstance(one, (list, dict)) for each in (one.values() if isinstance(one, dict) else one)]
        if not inside:
            return said
    raise Refused(notices.NOT_WELL_WRITTEN.notice((("line", 1),)))


def _number(said: str) -> float:
    number = float(said)
    if not math.isfinite(number):
        raise _NotRead
    return number


def _whole(said: str) -> int | float:
    if len(said) > 300:  # the greatest number that fits has 309
        _number(said)
    return int(said) if said != "-0" else -0.0


def _once(pairs: list[tuple[str, object]]) -> dict[str, object]:
    found = dict(pairs)
    if len(found) != len(pairs):
        raise _NotRead
    return found


_PART = re.compile(r'"(?:[^"\\]|\\.)*"|[-+.\w]+|[{}\[\]]')


def _what_is_not_read(text: str) -> Notice:
    """The first thing in ``text``, which is well written, that is not admitted."""
    names: list[set[str]] = []
    for part in _PART.finditer(text):
        said, where = part.group(), (("line", text.count("\n", 0, part.start()) + 1),)
        if said in "{[":
            names.append(set())
        elif said in "}]":
            names.pop()
        elif said[0] != '"':
            if said not in ("true", "false", "null") and not math.isfinite(float(said)):
                return notices.NUMBER_NOT_READ.notice(where, value=said if len(said) <= 40 else f"{said[:37]}...")
        elif re.compile(r"\s*:").match(text, part.end()):
            name = json.loads(said)
            if name in names[-1]:
                return notices.WRITTEN_TWICE.notice(where, name=name)
            names[-1].add(name)
    raise AssertionError("there has to be one")

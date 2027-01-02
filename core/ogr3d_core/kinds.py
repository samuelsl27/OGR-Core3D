# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""What each thing of a project is, and whether a value can go in it.

The common part of a project is described with these kinds in the engine, and a program
describes with them its own data, its orders and its groups of properties. So its data
are checked, followed and converted like the common ones, also where the program is not.

Numbers are in the units of the file, whatever the ones the project is seen in: m, kN,
kPa, s, t, kJ and degrees. Compression is positive.
"""
from __future__ import annotations

import math
import re
import unicodedata
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field, fields
from datetime import date, datetime
from functools import cache
from typing import NamedTuple

from . import form, notices
from .notices import Amount, Notice, Refused, Words

__all__ = ["Face", "Kind", "Record", "Rule", "choice", "color", "day", "faces", "file", "many", "material", "number", "piece",
           "point", "record", "text", "whole", "yes_no"]

#: What each kind says besides what all of them do. What goes with a star has to be said.
_SAYS = {
    "number": "quantity* least most above below", "whole": "least most", "yes_no": "", "text": "lines",
    "choice": "options*", "color": "", "day": "", "point": "axes", "range": "quantity* least most round",
    "piece": "", "material": "", "file": "", "faces": "", "list": "of* least most", "record": "fields",
    # only in the common part
    "identity": "letter*", "fixed": "value*", "sha256": "", "map": "of*", "groups": "", "is": "", "data": "",
}
_ALL_SAY = ("must", "start", "counts", "since")
#: The last ones of ``_SAYS``, which a program cannot use.
_ONLY_COMMON = ("identity", "fixed", "sha256", "map", "groups", "is", "data")

#: Up to here, a number of 64 bits has every whole number.
_MOST_WHOLE = 2**53

Where = tuple[tuple[str, str | int | None], ...]
#: What turns what names a piece, a material or a file into its identity.
Find = Callable[[str, object, Where], str]


class Rule(NamedTuple):
    """Where some faces are: those of a piece, or those that two share, and only the ones
    that are between these values, both included. ``dip`` and ``dip_direction`` are in
    degrees, the second one clockwise from the first to the last; ``elevation``, in metres;
    and ``facing`` is ``"up"`` or ``"down"``. What is ``None`` is not asked for."""

    pieces: tuple[str, ...]
    dip: tuple[float, float] | None
    dip_direction: tuple[float, float] | None
    elevation: tuple[float, float] | None
    facing: str | None


class Face(NamedTuple):
    """One face: that of ``piece`` where ``point`` is, in real coordinates and metres."""

    piece: str
    point: tuple[float, float, float]


class Record(Mapping):
    """Several data, each one with its name. It cannot be changed. What is empty is
    ``None``."""

    __slots__ = ("_data",)

    def __init__(self, data: Mapping[str, object]) -> None:
        self._data = dict(data)

    def __getitem__(self, name: str) -> object:
        return self._data[name]

    def __iter__(self) -> Iterator[str]:
        return iter(self._data)

    def __len__(self) -> int:
        return len(self._data)

    def __hash__(self) -> int:
        return hash(frozenset(self._data.items()))

    def __repr__(self) -> str:
        return f"Record({self._data!r})"


@dataclass(frozen=True, slots=True)
class Kind:
    """What a thing is, and its limits. It is made with the functions of this module.

    ``must`` is whether it has to be there, and ``start``, the value it has if nobody
    gives one: without it, it is empty. ``counts`` is whether the calculation depends on
    it, and ``since``, the version of the format, of the program or of the group that
    brought it."""

    kind: str
    quantity: str = ""
    least: float | None = None
    most: float | None = None
    above: float | None = None
    below: float | None = None
    lines: str = "one"
    options: tuple[str, ...] = ()
    axes: int = 3
    round: bool = False
    letter: str = ""
    value: object = field(default=None, hash=False)
    of: Kind | None = None
    fields: tuple[tuple[str, Kind], ...] = ()
    must: bool = False
    start: object = None
    counts: bool = True
    since: int = 1

    def __post_init__(self) -> None:
        says = _SAYS.get(self.kind)
        if says is None:
            raise ValueError(f"there is no kind {self.kind!r}")
        for one in fields(self)[1:-len(_ALL_SAY)]:
            given = getattr(self, one.name) != one.default
            if given and one.name not in says.replace("*", "").split():
                raise ValueError(f"{self.kind} does not say {one.name}")
            if not given and f"{one.name}*" in says.split():
                raise ValueError(f"{self.kind} has to say {one.name}")
        for name in ("must", "counts", "round"):
            if type(getattr(self, name)) is not bool:
                raise ValueError(f"{name} is True or False")
        if type(self.since) is not int or not 1 <= self.since <= _MOST_WHOLE:
            raise ValueError("since is a version: 1, 2...")
        if type(self.quantity) is not str or self.quantity and self.quantity not in form.common()["quantities"]:
            raise ValueError(f"there is no quantity {self.quantity!r}")
        if self.lines not in ("one", "many"):
            raise ValueError("lines is one or many")
        if type(self.axes) is not int or self.axes not in (2, 3):
            raise ValueError("axes is 2 or 3")
        if len(set(self.options)) != len(self.options) or not all(type(one) is str for one in self.options):
            raise ValueError("options are different texts")
        if not isinstance(self.of, Kind | None) or not all(isinstance(one, Kind) for _, one in self.fields):
            raise ValueError("what is inside is described with these same kinds")
        for name, _ in self.fields:
            if not re.fullmatch("[a-z][a-z0-9_]*", name):
                raise ValueError(f"{name!r} is not a name: it has small letters, figures and _")
        self._check_limits()
        if self.start is not None:
            try:
                object.__setattr__(self, "start", admit(self, self.start, ()))
            except Refused as error:
                raise ValueError(f"the value it starts with: {error}") from None

    def _check_limits(self) -> None:
        plain = float if self.kind in ("number", "range") else int
        for name in ("least", "most", "above", "below"):
            limit = getattr(self, name)
            if limit is not None:
                if type(limit) not in (int, plain) or not math.isfinite(limit) or plain is int and abs(limit) > _MOST_WHOLE:
                    raise ValueError(f"{name} is not a number that it can have")
                object.__setattr__(self, name, plain(limit))
        if None not in (self.least, self.above) or None not in (self.most, self.below):
            raise ValueError("a limit is in or out, and not both")
        low, high = _first(self.least, self.above), _first(self.most, self.below)
        if self.kind in ("list", "text") and low is not None and low < 0:
            raise ValueError("there cannot be less than none")
        if None not in (low, high) and (low > high or (low == high and (self.least is None or self.most is None))):
            raise ValueError("nothing is between its limits")


def write_kind(kind: Kind) -> dict[str, object]:
    """It, as it goes in a project: what says nothing new is left out."""
    said: dict[str, object] = {"kind": kind.kind}
    for one in fields(kind)[1:]:
        value = getattr(kind, one.name)
        if value != one.default or type(value) is not type(one.default):
            said[one.name] = value
    if kind.options:
        said["options"] = list(kind.options)
    if kind.of:
        said["of"] = write_kind(kind.of)
    if kind.fields:
        said["fields"] = {name: write_kind(one) for name, one in kind.fields}
    return said


def read_kind(said: object, where: Where, common: bool = False) -> Kind:
    """What :func:`write_kind` gives, back. Raises ``Refused`` if it is not understood.
    ``common`` is that it is of what every project has, and not of a program."""
    try:
        given = {**said}
        known = _SAYS[given["kind"]].replace("*", "").split()
        if not given.keys() <= {"kind", *known, *_ALL_SAY} or not common and given["kind"] in _ONLY_COMMON:
            raise ValueError("it says what it is not")
        if "options" in given:
            if type(given["options"]) is not list:
                raise ValueError("the options are not a list")
            given["options"] = tuple(given["options"])
            "".join(given["options"]).encode("utf-8")
        if "of" in given:
            given["of"] = read_kind(given["of"], where, common)
        if "fields" in given:
            given["fields"] = tuple((name, read_kind(one, where, common)) for name, one in given["fields"].items())
        return Kind(**given)
    except Refused:
        raise
    except (TypeError, ValueError, AttributeError, LookupError):
        raise Refused(notices.UNKNOWN_KIND.notice(where, value=shown(said))) from None


# ------------------------------------------------------------ how they are made


def number(quantity: str, *, least: float | None = None, most: float | None = None, above: float | None = None,
           below: float | None = None, must: bool = False, start: float | None = None, counts: bool = True,
           since: int = 1) -> Kind:
    """A number. ``least`` and ``most`` can be reached, and ``above`` and ``below`` cannot.
    ``quantity`` is what it measures, like ``"length"``, or ``"dimensionless"``."""
    return Kind("number", quantity, least, most, above, below, must=must, start=start, counts=counts, since=since)


def whole(*, least: int | None = None, most: int | None = None, must: bool = False, start: int | None = None,
          counts: bool = True, since: int = 1) -> Kind:
    """A whole number, like how many there are of something."""
    return Kind("whole", least=least, most=most, must=must, start=start, counts=counts, since=since)


def yes_no(*, must: bool = False, start: bool | None = None, counts: bool = True, since: int = 1) -> Kind:
    """Yes or no: ``True`` or ``False``."""
    return Kind("yes_no", must=must, start=start, counts=counts, since=since)


def text(*, lines: str = "one", must: bool = False, start: str | None = None, counts: bool = True,
         since: int = 1) -> Kind:
    """A text of one line, or of ``"many"``."""
    return Kind("text", lines=lines, must=must, start=start, counts=counts, since=since)


def choice(*options: str, must: bool = False, start: str | None = None, counts: bool = True, since: int = 1) -> Kind:
    """One of several options."""
    return Kind("choice", options=options, must=must, start=start, counts=counts, since=since)


def color(*, must: bool = False, start: str | None = None, counts: bool = False, since: int = 1) -> Kind:
    """A color, like ``"#b5835a"``."""
    return Kind("color", must=must, start=start, counts=counts, since=since)


def day(*, must: bool = False, start: str | None = None, counts: bool = True, since: int = 1) -> Kind:
    """A day, like ``"2027-01-01"``."""
    return Kind("day", must=must, start=start, counts=counts, since=since)


def point(*, must: bool = False, counts: bool = True, since: int = 1) -> Kind:
    """A point: its real coordinates x, y and z, in metres."""
    return Kind("point", must=must, counts=counts, since=since)


def piece(*, must: bool = False, counts: bool = True, since: int = 1) -> Kind:
    """A piece of the model."""
    return Kind("piece", must=must, counts=counts, since=since)


def material(*, must: bool = False, counts: bool = True, since: int = 1) -> Kind:
    """A material of the model."""
    return Kind("material", must=must, counts=counts, since=since)


def file(*, must: bool = False, counts: bool = True, since: int = 1) -> Kind:
    """One of the files that have been brought to the project."""
    return Kind("file", must=must, counts=counts, since=since)


def faces(*, must: bool = False, counts: bool = True, since: int = 1) -> Kind:
    """Where some faces are: a :class:`Rule`, or one :class:`Face`."""
    return Kind("faces", must=must, counts=counts, since=since)


def many(of: Kind, *, least: int | None = None, most: int | None = None, must: bool = False,
         start: tuple[object, ...] | None = None, counts: bool = True, since: int = 1) -> Kind:
    """A list of things that are all of the same kind, in their order."""
    return Kind("list", least=least, most=most, of=of, must=must, start=start, counts=counts, since=since)


def record(of: Mapping[str, Kind], *, must: bool = False, counts: bool = True, since: int = 1) -> Kind:
    """Several data, each one with its name."""
    if not of:
        raise ValueError("a record has something in it")
    return Kind("record", fields=tuple(of.items()), must=must, counts=counts, since=since)


def label(name: str) -> str:
    """How the name of a datum is said. Its Spanish is looked for with this."""
    return name.rstrip("_").replace("_", " ")


# ---------------------------------------------------- whether a value can go in


def _identity(what: str, value: object, where: Where) -> str:
    """In a project, what names something is its identity: a letter and a number."""
    if not isinstance(value, str) or not re.fullmatch(f"{_LETTER[what]}[1-9][0-9]{{0,15}}", value):  # up to _MOST_WHOLE
        raise Refused(notices.NOT_AN_IDENTITY.notice(where, value=shown(value)))
    return value


_LETTER = {"piece": "p", "material": "m", "file": "f"}


class _How(NamedTuple):
    find: Find
    beyond: list[Notice] | None

    def stop(self, notice: Notice) -> None:
        """It is of its kind, and beyond its limits."""
        if self.beyond is None:
            raise Refused(notice)
        self.beyond.append(notice)


def admit(kind: Kind, value: object, where: Where, find: Find = _identity, beyond: list[Notice] | None = None) -> object:
    """``value`` as the model keeps it, if it can go in something of this ``kind``. If not,
    raises ``Refused``, which says why and what could go. ``where`` is the way to it, and
    ``find`` gives the identity of what it names. With a list in ``beyond``, what is of its
    kind and only goes beyond its limits is taken as it is, and told there."""
    return _admit(kind, value, where, _How(find, beyond))


def _admit(kind: Kind, value: object, where: Where, how: _How) -> object:
    if hasattr(value, "tolist"):  # a number or a table of NumPy
        value = value.tolist()
    if kind.kind in _LETTER:
        return how.find(kind.kind, value, where)
    return _ADMIT[kind.kind](kind, value, where, how)


def _number(kind: Kind, value: object, where: Where, how: _How) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise Refused(notices.NOT_A_NUMBER.notice(where, value=shown(value), limits=_limits(kind)))
    try:
        value = float(value) + 0.0  # and not -0.0, which is the same number written in another way
    except OverflowError:
        value = math.inf
    if not math.isfinite(value):
        raise Refused(notices.NOT_FINITE.notice(where, value=shown(value), limits=_limits(kind)))
    if not _between(kind, value):
        how.stop(notices.OUT_OF_LIMITS.notice(where, value=Amount(value, kind.quantity), limits=_limits(kind)))
    return value


def _whole(kind: Kind, value: object, where: Where, how: _How) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise Refused(notices.NOT_WHOLE.notice(where, value=shown(value), limits=_limits(kind)))
    if abs(value) > _MOST_WHOLE:
        ends = Kind("whole", least=_first(kind.least, -_MOST_WHOLE), most=_first(kind.most, _MOST_WHOLE))
        raise Refused(notices.OUT_OF_LIMITS.notice(where, value=shown(value), limits=_limits(ends)))
    if not _between(kind, value):
        how.stop(notices.OUT_OF_LIMITS.notice(where, value=value, limits=_limits(kind)))
    return value


def _yes_no(kind: Kind, value: object, where: Where, how: _How) -> bool:
    if not isinstance(value, bool):
        raise Refused(notices.NOT_YES_NO.notice(where, value=shown(value)))
    return value


def _text(kind: Kind, value: object, where: Where, how: _How) -> str:
    if not isinstance(value, str):
        raise Refused(notices.NOT_A_TEXT.notice(where, value=shown(value)))
    if not value.isprintable():
        classes = {letter: unicodedata.category(letter) for letter in value}
        if "Cs" in classes.values():  # it cannot be written in UTF-8
            raise Refused(notices.HALF_A_LETTER.notice(where))
        allowed = "\n\r\t" if kind.lines == "many" else ""
        if any(one == "Cc" or letter in "\u2028\u2029" for letter, one in classes.items() if letter not in allowed):
            how.stop(notices.HIDDEN_LETTER.notice(where))
    return str(value)


def _choice(kind: Kind, value: object, where: Where, how: _How) -> str:
    if not isinstance(value, str) or value not in kind.options:
        raise Refused(notices.NOT_AN_OPTION.notice(where, value=shown(value), options=kind.options))
    return str(value)


def _color(kind: Kind, value: object, where: Where, how: _How) -> str:
    if not isinstance(value, str) or not re.fullmatch("#[0-9a-fA-F]{6}", value):
        raise Refused(notices.NOT_A_COLOR.notice(where, value=shown(value)))
    return value.lower()


def _day(kind: Kind, value: object, where: Where, how: _How) -> str:
    if isinstance(value, date) and not isinstance(value, datetime):
        return value.isoformat()
    try:
        if isinstance(value, str) and re.fullmatch("[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
            return date.fromisoformat(value).isoformat()
    except ValueError:  # the 30 of February
        pass
    raise Refused(notices.NOT_A_DAY.notice(where, value=shown(value)))


def _point(kind: Kind, value: object, where: Where, how: _How) -> tuple[float, ...]:
    names = "xyz"[:kind.axes]
    if not isinstance(value, (list, tuple)) or len(value) != kind.axes:
        raise Refused(notices.NOT_A_POINT.notice(where, value=shown(value), names=tuple(names)))
    return tuple(_admit(_coordinate(), one, (*where, (name, None)), how) for name, one in zip(names, value))


def _range(kind: Kind, value: object, where: Where, how: _How) -> tuple[float, float]:
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise Refused(notices.NOT_TWO.notice(where, value=shown(value)))
    one = Kind("number", kind.quantity, kind.least, kind.most)
    low, high = (_admit(one, each, where, how) for each in value)
    if low > high and not kind.round:
        how.stop(notices.BACKWARDS.notice(where, low=Amount(low, kind.quantity), high=Amount(high, kind.quantity)))
    return low, high


@cache
def _coordinate() -> Kind:
    return number("length")


def _list(kind: Kind, value: object, where: Where, how: _How) -> tuple[object, ...]:
    if not isinstance(value, (list, tuple)) or hasattr(value, "_fields"):
        raise Refused(notices.NOT_A_LIST.notice(where, value=shown(value)))
    if not _between(kind, len(value)):
        how.stop(notices.HOW_MANY.notice(where, count=len(value), limits=_limits(kind)))
    return tuple(_admit(kind.of, one, one_of(where, number), how) for number, one in enumerate(value, 1))


def _record(kind: Kind, value: object, where: Where, how: _How) -> Record:
    names = dict(kind.fields)
    if not isinstance(value, Mapping):
        raise Refused(notices.NOT_A_RECORD.notice(where, value=shown(value), names=tuple(names)))
    for name in value:
        if name not in names:
            raise Refused(notices.UNKNOWN_FIELD.notice(where, name=str(name), names=tuple(names)))
    found = {}
    for name, one in kind.fields:
        given, way = value.get(name), (*where, (label(name), None))
        if given is None and one.must:
            raise Refused(notices.MISSING_FIELD.notice(way))
        found[name] = one.start if given is None else _admit(one, given, way, how)
    return Record(found)


def _faces(kind: Kind, value: object, where: Where, how: _How) -> Rule | Face:
    if isinstance(value, (Rule, Face)):
        value = value._asdict()
    one_face = isinstance(value, Mapping) and not value.keys().isdisjoint(Face._fields)
    found = (Face if one_face else Rule)(**_admit(_place("face" if one_face else "rule"), value, where, how))
    if not one_face and len(set(found.pieces)) != len(found.pieces):
        how.stop(notices.SAME_PIECE_TWICE.notice(where))
    return found


# those that only the common part has

def _own_identity(kind: Kind, value: object, where: Where, how: _How) -> str:
    return _identity(next(what for what, letter in _LETTER.items() if letter == kind.letter), value, where)


def _fixed(kind: Kind, value: object, where: Where, how: _How) -> object:
    if isinstance(kind.value, Mapping):
        each = tuple((name, Kind("fixed", value=one, must=True)) for name, one in kind.value.items())
        return dict(_record(Kind("record", fields=each), value, where, how))
    if value != kind.value or type(value) is not type(kind.value):
        raise Refused(notices.NOT_THE_SAME.notice(where, value=shown(value), right=shown(kind.value)))
    return kind.value


def _sha256(kind: Kind, value: object, where: Where, how: _How) -> str:
    if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{64}", value):
        raise Refused(notices.NOT_A_SHA256.notice(where, value=shown(value)))
    return value


def _map(kind: Kind, value: object, where: Where, how: _How) -> Record:
    value = _names(kind, value, where, how)
    for name in value:
        if not re.fullmatch("[a-z][a-z0-9_]*", name):
            raise Refused(notices.NOT_AN_IDENTITY.notice(where, value=shown(name)))
    return Record({name: _admit(kind.of, one, one_of(where, name), how) for name, one in value.items()})


def _is(kind: Kind, value: object, where: Where, how: _How) -> Kind:
    value = _names(kind, value, where, how)
    inside = tuple((name, read_kind(one, (*where, (label(name), None)))) for name, one in value.items())
    try:
        return Kind("record", fields=inside)
    except ValueError:
        raise Refused(notices.UNKNOWN_KIND.notice(where, value=shown(value))) from None


def _names(kind: Kind, value: object, where: Where, how: _How) -> Mapping[str, object]:
    """What a program or a group says: who reads the model goes on with it."""
    if not isinstance(value, Mapping):
        raise Refused(notices.NOT_A_MAP.notice(where, value=shown(value)))
    return value


_ADMIT = {"number": _number, "whole": _whole, "yes_no": _yes_no, "text": _text, "choice": _choice, "color": _color,
          "day": _day, "point": _point, "range": _range, "list": _list, "record": _record, "faces": _faces,
          "identity": _own_identity, "fixed": _fixed, "sha256": _sha256, "map": _map, "is": _is, "groups": _names,
          "data": _names}


@cache
def _place(name: str) -> Kind:
    return read_kind(form.common()["places"][name], (), common=True)


def one_of(where: Where, name: int | str) -> Where:
    """The way to one of several, by its number or its name: ``supports 3``."""
    if where and where[-1][1] is None:
        return (*where[:-1], (where[-1][0], name))
    return (*where, ("item", name))


# ------------------------------------------------------- once it has been admitted


def plain(kind: Kind, value: object) -> object:
    """``value``, which has been admitted, as it goes in the file. What is empty is not
    written."""
    if kind.kind == "list":
        return [plain(kind.of, one) for one in value]
    if kind.kind in ("point", "range"):
        return list(value)
    if kind.kind == "faces":
        kind, value = _place("face" if isinstance(value, Face) else "rule"), value._asdict()
    if kind.kind == "record":
        return {name: plain(one, value[name]) for name, one in kind.fields if value[name] is not None}
    return value


def naming(kind: Kind, value: object, where: Where) -> Iterator[tuple[Where, str]]:
    """Each piece, material and file that ``value`` names: the way to it and its identity."""
    if value is None:
        return
    if kind.kind in _LETTER:
        yield where, value
    elif kind.kind == "faces":
        yield from naming(_place("face" if isinstance(value, Face) else "rule"), value._asdict(), where)
    elif kind.kind == "list":
        for number, one in enumerate(value, 1):
            yield from naming(kind.of, one, one_of(where, number))
    elif kind.kind == "record":
        for name, one in kind.fields:
            yield from naming(one, value[name], (*where, (label(name), None)))


def points(kind: Kind, value: object, where: Where) -> Iterator[tuple[Where, tuple[float, ...]]]:
    """Each point that ``value`` has, in real coordinates: the way to it and the point."""
    if value is None:
        return
    if kind.kind == "point":
        yield where, value
    elif kind.kind == "faces" and isinstance(value, Face):
        yield (*where, ("point", None)), value.point
    elif kind.kind == "list":
        for number, one in enumerate(value, 1):
            yield from points(kind.of, one, one_of(where, number))
    elif kind.kind == "record":
        for name, one in kind.fields:
            yield from points(one, value[name], (*where, (label(name), None)))


def named(kind: Kind, value: object) -> set[str]:
    """The identities of the pieces, materials and files that ``value`` names."""
    return {identity for _, identity in naming(kind, value, ())}


def _first(*values: float | None) -> float | None:
    return next((value for value in values if value is not None), None)


def _between(kind: Kind, value: float) -> bool:
    return ((kind.least is None or value >= kind.least) and (kind.above is None or value > kind.above)
            and (kind.most is None or value <= kind.most) and (kind.below is None or value < kind.below))


def _limits(kind: Kind) -> Words:
    """Between what it can be, in words."""
    low, high = _first(kind.least, kind.above), _first(kind.most, kind.below)
    if kind.quantity:
        low, high = (None if one is None else Amount(one, kind.quantity) for one in (low, high))
    if high is None:
        if low is None:
            return Words("any whole number") if kind.kind == "whole" else Words("any number")
        return Words("{low} or more", low=low) if kind.above is None else Words("more than {low}", low=low)
    if low is None:
        return Words("{high} or less", high=high) if kind.below is None else Words("less than {high}", high=high)
    if kind.below is None:
        return (Words("from {low} to {high}", low=low, high=high) if kind.above is None
                else Words("more than {low}, and {high} or less", low=low, high=high))
    return (Words("{low} or more, and less than {high}", low=low, high=high) if kind.above is None
            else Words("more than {low} and less than {high}", low=low, high=high))


def shown(value: object) -> str:
    """What was given, to say it in a notice: it is not read again."""
    if isinstance(value, str):
        said = f"«{value}»" if value.isprintable() else ascii(value)
    else:
        try:
            said = repr(value)
        except ValueError:  # Python does not write a whole number of more than 4300 digits
            said = type(value).__name__
    return said if len(said) <= 80 else f"{said[:77]}..."

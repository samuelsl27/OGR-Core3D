# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""What a model is told about: a name that does not change, its level, what happens,
where and how to go on, in English and in Spanish, and without a window.

A notice keeps what it is about and with which values, and not its text: the text is
written when it is asked for, in the language that is asked for.
"""
from __future__ import annotations

from collections.abc import Mapping
from enum import Enum
from typing import NamedTuple

from . import form
from .spanish import ES

__all__ = ["Amount", "Level", "Notice", "Refused", "Words", "Wording"]


class Level(Enum):
    """How far a notice goes. Its value is how it is said."""

    REFUSES = "Not admitted"
    STOPS = "It has to be solved before calculating"
    WARNS = "Warning"
    TELLS = "Information"

    def text(self, language: str = "en") -> str:
        """It, in ``language``: ``"en"`` or ``"es"``."""
        return _in(language, None)(self.value)


class Words:
    """A piece of text that is ours, and is translated, with a gap in braces for each of
    ``values``. A plain ``str`` is somebody else's, like the name of a material, and is not."""

    __slots__ = ("text", "values")

    def __init__(self, text: str, **values: object) -> None:
        self.text = text
        self.values = tuple(sorted(values.items()))

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Words) and (self.text, self.values) == (other.text, other.values)

    def __hash__(self) -> int:
        return hash((self.text, self.values))

    def __repr__(self) -> str:
        return f"Words({self.text!r}, {dict(self.values)!r})"


class Amount(NamedTuple):
    """A number with what it measures. It is in the units of the file."""

    value: float
    quantity: str


class Notice(NamedTuple):
    """Something that a model is told about. ``where`` is the way to it, from the outside
    in: pairs of what it is, and its name or its number. ``about`` are the identities of
    the pieces, materials and files it speaks of, and ``values``, what it says of them."""

    name: str
    level: Level
    what: str
    how: str
    where: tuple[tuple[str, str | int | None], ...]
    about: tuple[str, ...]
    values: tuple[tuple[str, object], ...]

    def text(self, language: str = "en", spanish: Mapping[str, str] | None = None) -> str:
        """Where, what happens and how to go on, in ``language``: ``"en"`` or ``"es"``.
        ``spanish`` are the texts of a program, ``{English: Spanish}``. One that has no
        Spanish stays in English."""
        words = _in(language, spanish)
        place = ", ".join(_place(words(kind), name) for kind, name in self.where)
        values = {name: _written(value, words) for name, value in self.values}
        said = f"{words(self.what)} {words(self.how)}".format(**values)
        return f"{place[0].upper()}{place[1:]}: {said}" if place else said


class Wording(NamedTuple):
    """How a notice is said, in English, with a gap in braces for each value."""

    name: str
    level: Level
    what: str
    how: str

    def notice(self, where: tuple[tuple[str, str | int | None], ...] = (), about: tuple[str, ...] = (),
               **values: object) -> Notice:
        """A notice with these words."""
        return Notice(*self, where, about, tuple(sorted(values.items())))


class Refused(ValueError):
    """Something that has not been done, and the model is as it was. ``notice`` says why."""

    def __init__(self, notice: Notice) -> None:
        super().__init__(notice.text())
        self.notice = notice


def said(value: float | Amount) -> str:
    """A number as it is written in a script, with all its digits, and its unit."""
    if isinstance(value, Amount):
        unit = form.common()["quantities"][value.quantity]
        return said(value.value) + (unit if unit in ("", "°") else f" {unit}")
    return repr(value).removesuffix(".0")


def _in(language: str, more: Mapping[str, str] | None):
    """What turns a text of ours into ``language``."""
    texts = {**ES, **(more or {})} if language == "es" else {}
    return lambda text: texts.get(text, text)


def _place(kind: str, name: str | int | None) -> str:
    return kind if name is None else f"{kind} {name}" if isinstance(name, int) else f"{kind} «{name}»"


def _written(value: object, words) -> str:
    if isinstance(value, Words):
        return words(value.text).format(**{name: _written(one, words) for name, one in value.values})
    if isinstance(value, str):
        return value
    if isinstance(value, tuple) and not isinstance(value, Amount):
        return ", ".join(_written(one, words) for one in value)
    return said(value)


# -------------------------------------------------- what the core has to say

# a value that cannot go where it is given

NOT_A_NUMBER = Wording("not_a_number", Level.REFUSES, "{value} is not a number.",
                       "Write it without quotes, and with a point for the decimals. It can be {limits}.")
NOT_FINITE = Wording("not_finite", Level.REFUSES, "{value} is not a number to calculate with.", "It can be {limits}.")
NOT_WHOLE = Wording("not_whole", Level.REFUSES, "{value} is not a whole number.", "It can be {limits}.")
OUT_OF_LIMITS = Wording("out_of_limits", Level.REFUSES, "{value} is not valid.", "It can be {limits}.")
NOT_YES_NO = Wording("not_yes_no", Level.REFUSES, "{value} is not yes or no.", "It can be True or False.")
NOT_A_TEXT = Wording("not_a_text", Level.REFUSES, "{value} is not a text.", "Write it between quotes.")
HIDDEN_LETTER = Wording("hidden_letter", Level.REFUSES, "It has a line break, or a sign that cannot be seen.",
                        "Write it again without it.")
NOT_AN_OPTION = Wording("not_an_option", Level.REFUSES, "{value} is not one of the options.", "It can be: {options}.")
NOT_A_COLOR = Wording("not_a_color", Level.REFUSES, "{value} is not a color.", "Write it like #b5835a.")
NOT_A_DAY = Wording("not_a_day", Level.REFUSES, "{value} is not a day.",
                    "Write the year, the month and the day, like 2027-01-01.")
NOT_A_POINT = Wording("not_a_point", Level.REFUSES, "{value} is not a point.",
                      "Write its coordinates, in metres and in this order: {names}.")
NOT_TWO = Wording("not_two", Level.REFUSES, "{value} is not a first value and a last one.",
                  "Write two numbers, like (60, 90).")
BACKWARDS = Wording("backwards", Level.REFUSES, "{low} is greater than {high}.", "Write the smaller one first.")
NOT_A_LIST = Wording("not_a_list", Level.REFUSES, "{value} is not a list.",
                     "Write it between square brackets, also if there is only one.")
HOW_MANY = Wording("how_many", Level.REFUSES, "There are {count}.", "There can be {limits}.")
NOT_A_RECORD = Wording("not_a_record", Level.REFUSES, "{value} does not say what each datum is.",
                       "Write each one with its name: {names}.")
UNKNOWN_FIELD = Wording("unknown_field", Level.REFUSES, "There is no {name} here.", "It can have: {names}.")
MISSING_FIELD = Wording("missing_field", Level.REFUSES, "It is missing.", "It has to be given.")
SAME_PIECE_TWICE = Wording("same_piece_twice", Level.REFUSES, "It is the same piece twice.",
                           "For all its faces, name it once. For a contact, name two that are different.")
NOT_AN_IDENTITY = Wording("not_an_identity", Level.REFUSES, "{value} does not name anything of this kind.",
                          "The project is damaged, or has been changed outside the program. Look for an earlier copy.")
UNKNOWN_KIND = Wording("unknown_kind", Level.REFUSES, "It is not known what this is: {value}.",
                       "The project is damaged, or has been changed outside the program. Look for an earlier copy.")

HALF_A_LETTER = Wording("half_a_letter", Level.REFUSES, "It has half a letter, and cannot be saved.", "Write it again.")

# a text that is not a model

_DAMAGED = "The project is damaged, or has been changed outside the program. Look for an earlier copy."
NOT_A_MODEL = Wording("not_a_model", Level.REFUSES, "It is not a project of these programs.", "Look for another file.")
LATER_FORMAT = Wording("later_format", Level.REFUSES,
                       "It is in version {found} of the format, and here they are read up to version {known}.",
                       "It was saved with {who}: open it with that version or a later one.")
NOT_WELL_WRITTEN = Wording("not_well_written", Level.REFUSES, "It is not well written.", _DAMAGED)
NUMBER_NOT_READ = Wording("number_not_read", Level.REFUSES, "{value} is not a number that can be read.", _DAMAGED)
WRITTEN_TWICE = Wording("written_twice", Level.REFUSES, "{name} is written twice.", _DAMAGED)
NOT_THE_SAME = Wording("not_the_same", Level.REFUSES, "{value} is not what it has to be: {right}.", _DAMAGED)
NOT_A_SHA256 = Wording("not_a_sha256", Level.REFUSES, "{value} is not the stamp of a file.", _DAMAGED)
NOT_A_MAP = Wording("not_a_map", Level.REFUSES, "{value} does not say the name of each thing.", _DAMAGED)
GROUP_NOT_SAID = Wording("group_not_said", Level.REFUSES, "The project does not say what this group has.", _DAMAGED)
SAME_IDENTITY = Wording("same_identity", Level.REFUSES, "{identity} is also the identity of another one.", _DAMAGED)
USED_IDENTITY = Wording("used_identity", Level.REFUSES, "It is {last}, and there is already {identity}.", _DAMAGED)

ASSUMED = Wording("assumed", Level.TELLS, "The project was of an earlier version and did not say it.",
                  "It has been put as {value}. Look whether it is right.")

# a model with something that no order would have admitted

NO_NAME = Wording("no_name", Level.STOPS, "It has no name.", "Give it one.")
SAME_NAME = Wording("same_name", Level.STOPS, "There are {count} called {name}.", "Give each one a different name.")
NOT_THERE = Wording("not_there", Level.STOPS, "{name} is not in the project.", "Choose another one, or take this out.")

# what a model has of others

OTHER_PROGRAMS = Wording("other_programs", Level.TELLS, "It has data of another program: {names}.",
                         "They are kept as they are, and that program will find them.")
OTHER_GROUPS = Wording("other_groups", Level.TELLS, "It has properties of materials that are not used here: {names}.",
                       "They are kept as they are, for the programs that use them.")

WORDINGS = tuple(one for one in globals().values() if isinstance(one, Wording))

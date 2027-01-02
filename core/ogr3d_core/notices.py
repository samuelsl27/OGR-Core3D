# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""What a model is told about: a name that does not change, its level, what happens,
where and how to go on, in English and in Spanish, and without a window.

A notice keeps what it is about and with which values, and not its text: the text is
written when it is asked for, in the language that is asked for.
"""
from __future__ import annotations

import math
from collections.abc import Mapping
from enum import Enum
from typing import NamedTuple

from . import form, units
from .spanish import ES

__all__ = ["Amount", "Level", "Notice", "Refused", "Size", "Words", "Wording"]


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


class Size(NamedTuple):
    """How much a file takes up. Several of them together take up their sum."""

    bytes: int


class Way(NamedTuple):
    """A place of a model, among the values of a notice: the way to it, as in its ``where``.
    What something is can be empty, if it has been said already."""

    way: tuple[tuple[str, str | int | None], ...]


class Notice(NamedTuple):
    """Something that a model is told about. ``where`` is the way to it, from the outside
    in: pairs of what it is, and its name or its number. ``about`` are the identities of
    the pieces, materials and files it speaks of, and ``values``, what it says of them.
    ``several`` is what would happen if there were more like it: see :class:`Wording`."""

    name: str
    level: Level
    what: str
    how: str
    several: str
    where: tuple[tuple[str, str | int | None], ...]
    about: tuple[str, ...]
    values: tuple[tuple[str, object], ...]

    def text(self, language: str = "en", spanish: Mapping[str, str] | None = None, seen_in: str | None = None) -> str:
        """Where, what happens and how to go on, in ``language``: ``"en"`` or ``"es"``.
        ``spanish`` are the texts of a program, ``{English: Spanish}``. One that has no
        Spanish stays in English. ``seen_in`` is the system of units for its numbers. If it
        is not given they are in those of the file, with all their digits."""
        words = _in(language, spanish)
        return _told(self, f"{words(self.what)} {words(self.how)}", words, seen_in)


class Wording(NamedTuple):
    """How a notice is said, in English, with a gap in braces for each value. ``several`` is
    what happens when there is more than one, for they are said together: it has a gap for
    their ``{count}`` and another one for their ``{places}``, and ``how`` has to do for them
    too. Without it, what happens is said of each one."""

    name: str
    level: Level
    what: str
    how: str
    several: str = ""

    def notice(self, where: tuple[tuple[str, str | int | None], ...] = (), about: tuple[str, ...] = (),
               **values: object) -> Notice:
        """A notice with these words."""
        return Notice(*self, where, about, tuple(sorted(values.items())))


class Refused(ValueError):
    """Something that has not been done, and the model is as it was. ``notice`` says why."""

    def __init__(self, notice: Notice) -> None:
        super().__init__(notice.text())
        self.notice = notice


def said(value: float | Amount, seen_in: str | None = None) -> str:
    """A number as it is written in a script, with all its digits, and its unit. If it has
    to be converted to the units of ``seen_in``, with six digits, or two decimals."""
    if not isinstance(value, Amount):
        return repr(value).removesuffix(".0")
    number, unit = value.value, form.common()["quantities"][value.quantity]
    if seen_in:
        other = units.seen(number, value.quantity, seen_in)
        if other == number:
            unit = units.label(value.quantity, seen_in)
        elif other and math.isfinite(other):  # if not, it does not fit in a number there
            unit = units.label(value.quantity, seen_in)
            number = round(other, max(2, 5 - math.floor(math.log10(abs(other)))))
    return said(number) + (unit if unit in ("", "°") else f" {unit}")


def in_words(text: Words, language: str) -> str:
    """A text of ours that is not in a notice, in ``language``."""
    return _written(text, _in(language, None), None)


def _in(language: str, more: Mapping[str, str] | None):
    """What turns a text of ours into ``language``."""
    texts = {**ES, **(more or {})} if language == "es" else {}
    return lambda text: texts.get(text, text)


def _place(kind: str, name: str | int | None) -> str:
    return kind if name is None else f"{kind} {name if isinstance(name, int) else f'«{name}»'}".lstrip()


def _told(one: Notice, text: str, words, seen_in: str | None) -> str:
    """Where ``one`` is, and ``text``, which is of it, with its values in the gaps."""
    place = _written(Way(one.where), words, seen_in)
    told = text.format(**{name: _written(value, words, seen_in) for name, value in one.values})
    return f"{place}: {told}" if place else told


def _size(size: int) -> str:
    """A number of bytes, with a decimal at the most."""
    number, unit = float(size), "bytes"
    for greater in ("kB", "MB", "GB"):
        if round(number, 1) < 1000:
            break
        number, unit = number / 1000, greater
    return f"{said(round(number, 1))} {unit}"


def _written(value: object, words, seen_in: str | None) -> str:
    if isinstance(value, Words):
        return words(value.text).format(**{name: _written(one, words, seen_in) for name, one in value.values})
    if isinstance(value, str):
        return value
    if isinstance(value, Way):
        place = ", ".join(_place(words(kind), name) for kind, name in value.way)
        return place[:1].upper() + place[1:]
    if isinstance(value, Size):
        return _size(value.bytes)
    if isinstance(value, Notice):  # one of several that are said together
        return _told(value, words(value.what), words, seen_in).removesuffix(".")
    if isinstance(value, tuple) and value and isinstance(value[0], Way | Notice):
        return "; ".join(_written(one, words, seen_in) for one in value)
    if isinstance(value, tuple) and not isinstance(value, Amount):
        return ", ".join(_written(one, words, seen_in) for one in value)
    return said(value, seen_in)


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

NOT_INSIDE = Wording("not_inside", Level.REFUSES, "{value} is not where the copy of this file can be.", _DAMAGED)

# a file that is not a project

CUT_SHORT = Wording("cut_short", Level.REFUSES, "It is not whole: its end is missing.",
                    "It was not copied or downloaded to the end. Copy it again, or look for an earlier copy.")
BADLY_PACKED = Wording("badly_packed", Level.REFUSES, "It is not packed as it has to be: {name}.", _DAMAGED)
STRANGER_INSIDE = Wording("stranger_inside", Level.REFUSES, "It has something inside that is not of a project: {name}.",
                          "If you have packed it yourself, take that out. If not, do not trust it.")
TOO_LONG = Wording("too_long", Level.REFUSES, "The text of its model is too long to be read.", _DAMAGED)

ASSUMED = Wording("assumed", Level.TELLS, "The project was of an earlier version and did not say it.",
                  "It has been put as {value}. Look whether it is right.")

# an order that cannot be done

NO_SUCH_ORDER = Wording("no_such_order", Level.REFUSES, "There is no order called {name}.", "There are: {names}.")
NO_SUCH = Wording("no_such", Level.REFUSES, "There is none called {name}.", "There are: {names}.")
NO_SUCH_OF_MANY = Wording("no_such_of_many", Level.REFUSES, "There is none called {name}.",
                          "There are {count}. The first ones are: {names}.")
NONE_YET = Wording("none_yet", Level.REFUSES, "There is none called {name}.", "There are none yet.")
NAME_EMPTY = Wording("name_empty", Level.REFUSES, "A name is missing.", "Write one.")
NAME_TAKEN = Wording("name_taken", Level.REFUSES, "There is already one called {name}.", "Choose another name.")

HAS_TO_BE_SOLVED = Wording("has_to_be_solved", Level.REFUSES, "{name} stops the calculation, and cannot be accepted.",
                           "It has to be solved.")

# a file that is brought

NO_FILE = Wording("no_file", Level.REFUSES, "There is no file {path}.", "Look whether its name and its folder are right.")
FILE_NOT_READ = Wording("file_not_read", Level.REFUSES, "{path} cannot be read.",
                        "Another program may have it open, or you may not have permission.")
EMPTY_FILE = Wording("empty_file", Level.REFUSES, "{path} is empty.", "Save it again where it was made, and bring it.")
NO_ROOM = Wording("no_room", Level.REFUSES, "There is no room in the disk to copy {path}.", "Make some room, and try again.")
ALREADY_HERE = Wording("already_here", Level.TELLS, "It was already here.", "It has not been copied again.")
COPY_PUT_RIGHT = Wording("copy_put_right", Level.TELLS, "Its copy was not right, and now it is.",
                         "Save the project, so that it stays there.")
ALREADY_OTHERWISE = Wording("already_otherwise", Level.REFUSES,
                            "It is already here, called {name}, in another unit or between other coordinates.",
                            "Use that one, or take it out first.")
RENAMED = Wording("renamed", Level.TELLS, "There was already another one called {name}.", "This one is called {new} here.")

# a file of a script, or the project that it starts from, when it is done again
NO_SUCH_PLACE = Wording("no_such_place", Level.REFUSES, "There is no folder or project {path}.",
                        "Say where the files of the script are.")
NOT_FOUND = Wording("not_found", Level.REFUSES, "{name} has not been found.", "It has been looked for in: {places}.")
FOUND_AS = Wording("found_as", Level.TELLS, "It has been found with another name: {name}.",
                   "It is the same file, and here it keeps its name.")
NOT_THAT_FILE = Wording("not_that_file", Level.WARNS, "It is not the file that was brought then: it has the same name, and "
                        "something else inside.", "Look whether it is the one that you want.")
NOT_THAT_PROJECT = Wording("not_that_project", Level.WARNS, "It is not the project that it started from, or it has been changed "
                           "since.", "Look whether it is the one that you want.")

# a project that is saved

NO_PLACE = Wording("no_place", Level.REFUSES, "It has not been said where to save it.", "Say in which folder, and with which name.")
NO_FOLDER = Wording("no_folder", Level.REFUSES, "There is no folder {path}.", "Make it first, or choose another one.")
IS_A_FOLDER = Wording("is_a_folder", Level.REFUSES, "{path} is a folder.", "Write also the name of the file.")
NAME_NOT_ADMITTED = Wording("name_not_admitted", Level.REFUSES, "The system does not admit a file called {name}.",
                            "Use letters, figures, spaces, hyphens and points.")
NOT_ITS_OWN = Wording("not_its_own", Level.REFUSES, "There is already another file in {path}.",
                      "Confirm that it can be lost, or choose another name.")
CHANGED_OUTSIDE = Wording("changed_outside", Level.REFUSES, "{path} is not as it was left here: something else has changed it.",
                          "Save this one with another name, or confirm that what is there can be lost.")
NO_ROOM_TO_SAVE = Wording("no_room_to_save", Level.REFUSES, "There is no room in the disk to save {path}.",
                          "What was there is as it was. Make some room, or save it in another disk.")
FOLDER_FORBIDDEN = Wording("folder_forbidden", Level.REFUSES, "You do not have permission to write in {path}.",
                           "Save it in another folder.")
PROTECTED = Wording("protected", Level.REFUSES, "{path} is protected, and can only be read.",
                    "Take its protection away, or save it with another name.")
TAKEN = Wording("taken", Level.REFUSES, "{path} is being used by another program.",
                "Close it there and try again, or save it with another name.")
NOT_SAVED = Wording("not_saved", Level.REFUSES, "{path} could not be written. The system says: {why}.",
                    "What was there is as it was. Try again, or save it in another folder.")
COPY_LOST = Wording("copy_lost", Level.REFUSES, "Its copy is not in the temporary folder any more, or has been changed there.",
                    "What was saved is as it was. Bring the file again in its place, or take it out, and save.")

OLDER_FORMAT = Wording("older_format", Level.TELLS, "It is in version {found} of the format. When it is saved it goes to version "
                       "{known}, and the programs that only read earlier ones will not open it.",
                       "To keep it also as it is, save it with another name.")
FORMAT_PASSED = Wording("format_passed", Level.TELLS, "It has gone from version {found} of the format to version {known}, and the "
                        "programs that only read earlier ones will not open it.", "They need a later version of the program.")

# what a program keeps in a project that comes from another version of it

LATER_SHAPE = Wording("later_shape", Level.REFUSES, "It is in version {found}, and this program reads up to version {known}.",
                      "Open it with a later version of the program.")
ANOTHER_SHAPE = Wording("another_shape", Level.REFUSES, "It is called like something of this program, in the same version, and it is "
                        "not the same.", "It was saved with {who}: open it with that one.")
NOT_CONVERTED = Wording("not_converted", Level.REFUSES, "It is in version {found}, and it could not be put in version {known}.",
                        "It was saved with {who}: open it with that one, or look for an earlier copy.")
CONVERTED = Wording("converted", Level.TELLS, "It was in version {found}, and here it has been put in version {known}. When it is "
                    "saved, what only reads earlier ones will not open it.", "To keep it also as it is, save it with another name.")

# what an order leaves to be done

LEFT_WITHOUT = Wording("left_without", Level.WARNS, "It was being used, and now it is missing in: {places}.",
                       "Choose what goes in its place, or undo it.")

ORIGIN_PUT = Wording("origin_put", Level.TELLS, "The coordinates are large, so an origin has been put in x = {x}, y = {y}.",
                     "You go on seeing and writing the real ones.")
FAR = Wording("far_from_origin", Level.WARNS, "It is more than {far} away from the origin, and precision is lost there.",
              "Look whether the coordinates and the unit are right, or change the origin.",
              "{count} are more than {far} away from the origin, and precision is lost there: {places}.")

# a new project

UNITS = Wording("units", Level.TELLS, "It is seen in {length}, {force}, {stress} and {weight}.",
                "You can change it: its numbers stay as they are.")

# a model with something that no order would have admitted

NO_NAME = Wording("no_name", Level.STOPS, "It has no name.", "Give it one.")
SAME_NAME = Wording("same_name", Level.STOPS, "There are {count} called {name}.", "Give each one a different name.")
DAMAGED_COPY = Wording("damaged_copy", Level.STOPS, "Its copy is damaged, and is not the file that was brought.",
                       "Bring the same file again in its place. If you do not have it, look for an earlier copy of the project.",
                       "{count} copies are damaged, and are not the files that were brought: {places}.")
NOT_THERE = Wording("not_there", Level.STOPS, "{name} is not in the project.", "Choose another one, or take this out.")

# this one stands for any of them, and says what that one says
WRONG_IN_ANOTHER = Wording("wrong_in_another", Level.WARNS, "{what}", "It does not get to this calculation. It is put right "
                           "with the program that it is of.")

# a model that is not finished

NO_MATERIAL = Wording("no_material", Level.STOPS, "It has no material.", "Choose one: every layer and every body needs it.",
                      "{count} layers or bodies have no material: {places}.")
EMPTY_PROPERTY = Wording("empty_property", Level.STOPS, "It has no value, and it is needed to calculate.",
                         "Nothing is put in its place: write it.",
                         "{count} properties have no value, and are needed to calculate: {places}.")

# a model that can be calculated, and is worth a look

ZERO_WEIGHT = Wording("zero_weight", Level.WARNS, "It is zero.", "If it is not known yet, leave it empty: with a zero it is "
                      "calculated as if it weighed nothing.", "{count} unit weights are zero: {places}.")
LIGHTER_BELOW = Wording("lighter_below", Level.WARNS, "Its saturated unit weight, {below}, is less than the other one, {above}.",
                        "To fill its voids with water cannot make it lighter: look at both.",
                        "{count} materials have a saturated unit weight that is less than the other one: {places}.")
UNUSED_MATERIAL = Wording("unused_material", Level.WARNS, "Nothing uses it.", "If it is not needed, it can be taken out.",
                          "{count} materials are not used: {places}.")
UNUSED_COPY = Wording("unused_copy", Level.WARNS, "Nothing uses it, and it takes up {takes}.",
                      "If it is not needed, it can be taken out.",
                      "{count} files are not used, and take up {takes}: {places}.")

# several of the same class, when they have no text for it

IN_SEVERAL = Wording("in_several", Level.WARNS, "It happens in {count} places: {places}.", "Put each one right.")

# what a model has of others

OTHER_PROGRAMS = Wording("other_programs", Level.TELLS, "It has data of another program: {names}.",
                         "They are kept as they are, and that program will find them.")
OTHER_GROUPS = Wording("other_groups", Level.TELLS, "It has properties of materials that are not used here: {names}.",
                       "They are kept as they are, for the programs that use them.")

WORDINGS = tuple(one for one in globals().values() if isinstance(one, Wording))

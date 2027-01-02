# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""What was done in a project, written as a program in Python that does it again. It is
plain Python, to be read, changed and run with any other one. All that somebody has written
in the project goes in it as a value, and never as code."""
from __future__ import annotations

import importlib
import os
import textwrap
from collections.abc import Iterable, Mapping
from typing import NamedTuple

from . import notices
from .addon import Addon
from .notices import Words
from .orders import Said

__all__: list[str] = []  # for this repository only: not promised

#: How long a line can be: one that is longer goes in several.
_WIDTH = 120


class Start(NamedTuple):
    """Where a project starts from: what it was made with, or the name of its file and the
    stamp of its model, if it was opened."""

    new: Mapping[str, str]
    name: str = ""
    stamp: str = ""


class _Name(str):
    """A name of the script itself, and not a text."""


class _Call(NamedTuple):
    what: str
    given: tuple[tuple[str, object], ...]


def write(program: Addon, start: Start, steps: Iterable[tuple[Said, ...]], path: str | None, language: str) -> str:
    """The script of a project that is in ``path``, with its comments in ``language``. Each
    step is the orders that are undone at once. Raises ``ValueError`` if ``program`` does not
    say where Python finds it."""
    module, _, called = program.python.rpartition(".")
    _has_to_be_there(program, module, called)

    def told(text: Words) -> list[str]:
        return [f"# {line}" for line in textwrap.wrap(notices.in_words(text, language), _WIDTH - 20, break_on_hyphens=False)]

    here = [("look_in", _Name("LOOK_IN")), ("tell", _Name("say"))]
    if start.name:
        opened = _Call("project.open", (("", _Name("PROGRAM")), ("", _Name("START")), ("stamp", start.stamp), *here))
        from_ = [*told(Words("The project that it starts from.")), f"START = HERE / {_literal(start.name)}"]
    else:
        opened, from_ = _Call("project.new", (("", _Name("PROGRAM")), *start.new.items(), *here)), []
    lines = [
        *told(Words("What was done in a project, order by order, to do it again. Written with {program} {version}.",
                    program=program.name, version=program.version)),
        *told(Words("Its numbers are in m, kN, kPa, s, t, kJ and degrees, and compression is positive, whatever the units "
                    "it is seen in.")),
        "import sys", "from pathlib import Path", "",
        "from ogr3d_core import project", f"from {module} import {called} as PROGRAM", "",
        "HERE = Path(__file__).parent",
        *from_,
        *told(Words("Where its files are looked for: in folders, or in projects that have them. First by what they have inside, "
                    "and then by their name. To bring another file, change its «path», and take out «bytes» and «sha256».")),
        "LOOK_IN = [HERE]",
        *told(Words("Where it is saved. If there is a file there already, it is not lost.")),
        f"SAVE_AS = HERE / {_literal(_another(path) if path else notices.in_words(Words('project'), language) + program.extension)}",
        "", "",
        "def say(notice):", f"    print(notice.text({_literal(language)}), file=sys.stderr)", "", "",
        *_lines("with ", opened, " as one:", ""),
    ]
    for step in steps:
        inside = "    "
        if len(step) > 1:
            lines.append("    with one.step():")
            inside = "        "
        for said in step:
            lines += _lines("", _Call("one.do", (("", said.order), *said.data.items())), "", inside)
    return "\n".join([*lines, "    one.save(SAVE_AS)", ""])


def _has_to_be_there(program: Addon, module: str, called: str) -> None:
    try:
        there = module and getattr(importlib.import_module(module), called, None) == program
    except ImportError:
        there = False
    if not there:
        raise ValueError(f"{program.name} is not in {program.python!r}: see ogr3d_core.addon.Addon.python")


def _another(path: str) -> str:
    """The name of another file, like that of ``path``."""
    stem, extension = os.path.splitext(os.path.basename(path))
    return f"{stem} (2){extension}"


# ------------------------------------------------------------ how a value is written


def _lines(before: str, value: object, after: str, inside: str) -> list[str]:
    """``value`` between ``before`` and ``after``: in a line, or if it does not fit, each
    thing that it has in its own one."""
    line, parts = f"{inside}{before}{_flat(value)}{after}", _parts(value)
    if len(line) <= _WIDTH or not parts or not parts[1]:
        return [line]
    opens, those, closes = parts
    return [f"{inside}{before}{opens}", *(line for name, one in those for line in _lines(name, one, ",", inside + "    ")),
            f"{inside}{closes}{after}"]


def _flat(value: object) -> str:
    parts = _parts(value)
    if not parts:
        return _literal(value)
    opens, those, closes = parts
    return opens + ", ".join(name + _flat(one) for name, one in those) + closes


def _parts(value: object) -> tuple[str, list[tuple[str, object]], str] | None:
    """What a value has inside, each thing with what goes before it, or nothing if it is a
    single one."""
    if isinstance(value, _Call):
        return f"{value.what}(", [(f"{name}=" if name else "", one) for name, one in value.given], ")"
    if isinstance(value, Mapping):
        return "{", [(f"{_literal(name)}: ", one) for name, one in value.items()], "}"
    if isinstance(value, list | tuple):
        return "[", [("", one) for one in value], "]"
    return None


def _literal(value: object) -> str:
    """A single value, as Python reads it. Of a text, what cannot be seen is said with its
    number: it could make the script look like something else."""
    if isinstance(value, _Name):
        return str(value)
    if isinstance(value, str):
        return '"' + "".join('\\"' if one == '"' else repr(one)[1:-1] for one in value) + '"'
    return notices.said(value)

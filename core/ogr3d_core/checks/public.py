# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""Nothing that cannot be public is in the repository.

By its shape: addresses and paths of a computer. The two anonymous addresses are
admitted, the one GitHub gives to each user and that of the tool that signs. By
its fingerprint: the names in :mod:`.names`.
"""
from __future__ import annotations

import re
from collections.abc import Iterator
from functools import cache, lru_cache
from pathlib import Path

from . import hidden, names
from .files import repository_files

__all__ = ["problems", "warnings"]

_ANONYMOUS = re.compile(r"[\w.+-]+@users\.noreply\.github\.com|noreply@anthropic\.com", re.IGNORECASE)

#: The last part of an address has no digits: the version of a package is not one.
_SHAPES = (
    ("address", re.compile(r"\b[\w.+-]*\w@(?:[\w-]+\.)+[a-z]{2,}\b(?!\.\w)", re.IGNORECASE)),
    ("path of a computer", re.compile(
        r"(?<![\w{])[a-z]:[\\/](?=[\w.\\/])"      # a drive of Windows
        r"|(?<![\w.])/(?:home|Users)/\w"            # a user's folder
        r"|(?<![\w./])/(?:mnt/)?(?-i:[a-z])/\w\w"   # a drive, seen from Linux
        r"|(?<![\w\\\[(])\\\\[\w.-]+\\\w"           # another computer
        r"|%[A-Z]{4,}%|\bapp[d]ata\b", re.IGNORECASE)),
)


_forbidden = cache(names.load)


def in_text(text: str) -> Iterator[tuple[int, str, str]]:
    """``(line, what it is, what it says)`` for each thing found in ``text``."""
    for number, line in enumerate(text.splitlines(), 1):
        for kind, said in _in_line(line):
            yield number, kind, said


@lru_cache(maxsize=1 << 18)  # in a history, almost every line is there many times
def _in_line(line: str) -> tuple[tuple[str, str], ...]:
    shaped = ((kind, match.group()) for kind, shape in _SHAPES for match in shape.finditer(line))
    return (*(one for one in shaped if not (one[0] == "address" and _ANONYMOUS.fullmatch(one[1]))),
            *(("forbidden name", said) for said in _forbidden().find(line)))


def in_file(name: str, data: bytes) -> tuple[list[str], list[str]]:
    """What is found in a file and what could not be looked at, one line each."""
    found, unread = _inside(name, data)
    return [*(f"{name}: {kind} in its name: {said}" for _, kind, said in in_text(name)), *found], unread


def _inside(name: str, data: bytes) -> tuple[list[str], list[str]]:
    """What is in a file, and not in its name. The copies of a project are files too."""
    try:
        packed = hidden.project(data)
        fields, copies = packed or (hidden.look(data), [])
    except hidden.Unreadable as reason:
        return [], [f"{name}: {reason}"]
    if fields is None:
        return [f"{name}:{number}: {kind}: {said}" for number, kind, said in in_text(_decode(data))], []
    found, unread = [f"{name} ({field}): {kind}: {said}" for field, text in fields for _, kind, said in in_text(text)], []
    for copy, body in copies:
        where = f"{name} ({copy})"
        found += [f"{where}: {kind} in its name: {said}" for _, kind, said in in_text(copy)]
        more, not_read = _inside(where, body)
        found += more
        unread += not_read
    return found, unread


def _decode(data: bytes) -> str:
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("cp1252", "replace")


def _look(root: Path, which: int) -> list[str]:
    return [line for path in repository_files(root)
            for line in in_file(path.relative_to(root).as_posix(), path.read_bytes())[which]]


def problems(root: Path) -> list[str]:
    """One line for each thing that cannot be public, with where it is."""
    return _look(root, 0)


def warnings(root: Path) -> list[str]:
    """One line for each file with something that could not be looked at."""
    return _look(root, 1)

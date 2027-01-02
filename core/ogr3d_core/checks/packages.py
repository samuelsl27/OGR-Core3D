# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""What is handed out, packages and programs, says nothing that cannot be public,
and starts in the oldest Linux that is promised.

It is looked at after it is made: a compiler writes in what it compiles the
folders of the computer where it runs, and no file of the repository shows it.
"""
from __future__ import annotations

import re
import zipfile
from pathlib import Path

from . import hidden, public

__all__: list[str] = []  # for this repository only: not promised

#: The library of C of the oldest Linux that is promised: Ubuntu 22.04, Debian 12.
GLIBC = (2, 34)

_GLIBC = re.compile(rb"GLIBC_(\d+)\.(\d+)")
_ONE_BYTE = re.compile(rb"[\x20-\x7e\x80-\xff]{4,}")
_TWO_BYTES = re.compile(rb"(?:[\x20-\x7e]\0){4,}")


def problems(folder: Path) -> list[str]:
    """One line for each thing found in the packages and programs of ``folder``."""
    found = [line for path in sorted(folder.iterdir()) for line in _look(path)]
    return found if any(folder.iterdir()) else ["there are no packages"]


def _look(path: Path) -> list[str]:
    if path.suffix != ".whl":
        return _in_file(path.name, path.read_bytes())
    with zipfile.ZipFile(path) as wheel:
        inside = {name: wheel.read(name) for name in wheel.namelist() if not name.endswith("/")}
    found = [line for name, data in inside.items() for line in _in_file(name, data)]
    found += [f"{name}: a list of what is inside, that nobody has looked at"
              for name in inside if ".dist-info/sboms/" in name]
    if not any(".dist-info/licenses/LICENSE" in name for name in inside):
        found.append("it does not carry its licence")
    return [f"{path.name}: {line}" for line in found]


def _in_file(name: str, data: bytes) -> list[str]:
    """The same as in a file of the repository. What is compiled is not skipped:
    the texts that can be read in it are looked at."""
    try:
        if hidden.project(data):
            found, unread = public.in_file(name, data)
            return [*found, *unread]
        hidden.look(data)
    except hidden.Unreadable:
        texts = [run.decode("latin-1") for run in _ONE_BYTE.findall(data)]
        texts += [run[::2].decode("latin-1") for run in _TWO_BYTES.findall(data)]
        said = dict.fromkeys((kind, what) for _, kind, what in public.in_text("\n".join(texts)))
        return [*public.in_file(name, b"")[0], *(f"{name} (compiled): {kind}: {what}" for kind, what in said),
                *(f"{name} (compiled): {newer}" for newer in _too_new(data))]
    return public.in_file(name, data)[0]


def _too_new(data: bytes) -> list[str]:
    """What is compiled for Linux carries the versions of glibc that it needs."""
    newest = max(((int(first), int(second)) for first, second in _GLIBC.findall(data)), default=GLIBC)
    needed, promised = (".".join(map(str, version)) for version in (newest, GLIBC))
    return [f"it needs glibc {needed}, and {promised} is promised"] if newest > GLIBC else []

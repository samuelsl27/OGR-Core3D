# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""For the tests of projects that are not as they have to be: to take one apart and to put it
together in another way, and to change what it says of itself."""
from __future__ import annotations

import struct
import zipfile
from collections.abc import Callable
from pathlib import Path


def remade(path: Path, change: Callable[[dict[str, bytes]], object], **more: object) -> Path:
    """The project in ``path``, with what is inside changed, as another program would pack it."""
    with zipfile.ZipFile(path) as whole:
        inside = {name: whole.read(name) for name in whole.namelist()}
    change(inside)
    with zipfile.ZipFile(path, "w", **{"compression": zipfile.ZIP_DEFLATED, **more}) as whole:
        for name, data in inside.items():
            entry = zipfile.ZipInfo("x")
            entry.filename = name  # as it is, also if it is not one that Python would write
            entry.compress_type = more.get("compression", zipfile.ZIP_DEFLATED)
            whole.writestr(entry, data)
    return path


def says(path: Path, name: str, **fields: int) -> Path:
    """With something else in what the directory of the ZIP says of ``name``: ``size``,
    ``pressed`` (its size there), ``crc``, ``flags`` or ``method``."""
    where = {"flags": (8, "<H"), "method": (10, "<H"), "crc": (16, "<I"), "pressed": (20, "<I"), "size": (24, "<I")}
    data = bytearray(path.read_bytes())
    at = data.rindex(name.encode()) - 46
    assert data[at:at + 4] == b"PK\x01\x02"
    for field, value in fields.items():
        struct.pack_into(where[field][1], data, at + where[field][0], value)
    path.write_bytes(data)
    return path

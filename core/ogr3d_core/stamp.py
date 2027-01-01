# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""The stamp of the code of a piece of an engine.

An engine says the stamp of the code each of its pieces was compiled from. This
is the same count over the folder, so comparing them says whether what is
compiled is still what is written. ``engine/base/src/stamp.rs`` does it in Rust and
says what goes in: whoever changes one changes the other.
"""
from __future__ import annotations

from pathlib import Path

__all__: list[str] = []  # for this repository only: not promised


def of(folder: Path) -> str:
    """The stamp of the piece in ``folder``: 16 digits, in base 16."""
    names = ["Cargo.toml", "build.rs", *(path.relative_to(folder).as_posix() for path in (folder / "src").rglob("*")
                                         if path.name.endswith((".rs", ".json")))]
    return count(b"".join(name.encode("utf-8") + b"\0" + (folder / name).read_bytes().replace(b"\r", b"") + b"\0"
                          for name in sorted(names)))


def count(data: bytes) -> str:
    """FNV-1a of 64 bits (Fowler, Noll and Vo; RFC 9923)."""
    total = 0xCBF29CE484222325
    for byte in data:
        total = (total ^ byte) * 0x100000001B3 & 0xFFFFFFFFFFFFFFFF
    return f"{total:016x}"

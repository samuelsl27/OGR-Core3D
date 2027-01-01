# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""The folder where the copies of a project are while it is open.

Each copy is called there by its SHA-256, so the same file is only there once, and one that
is not used any more is still there if what was done is undone.
"""
from __future__ import annotations

import errno
import hashlib
import os
import re
import tempfile
import unicodedata
from pathlib import Path
from typing import BinaryIO, NamedTuple

from . import notices
from .kinds import Where
from .notices import Refused

__all__: list[str] = []  # for this repository only: not promised

_PIECE = 1 << 20
#: How long the name of a copy can be inside the project, without its identity.
_LONG = 60


class Copy(NamedTuple):
    """What is known of a file after reading it whole."""

    bytes: int
    sha256: str


class Desk:
    """A folder of its own for the copies of a project. It is made with the first one, and
    it is taken away when it is closed."""

    def __init__(self) -> None:
        self._folder: tempfile.TemporaryDirectory | None = None

    def path(self, sha256: str) -> Path:
        """Where the copy with that SHA-256 is."""
        if self._folder is None:
            self._folder = tempfile.TemporaryDirectory(prefix="ogr3d-", ignore_cleanup_errors=True)
        return Path(self._folder.name, sha256)

    def bring(self, path: str, where: Where) -> Copy:
        """Copy a file, and say what it is: of what has been copied, for the file can
        change afterwards. Raises ``Refused`` if it cannot be, and then it leaves nothing."""
        _has_to_be(path, where)
        half = self.path("half")
        try:
            try:
                with open(half, "wb") as into:
                    copy = _read(path, into)
                if not copy.bytes:
                    raise Refused(notices.EMPTY_FILE.notice(where, path=path))
                os.replace(half, self.path(copy.sha256))
            finally:
                half.unlink(missing_ok=True)
        except OSError as error:
            raise _not_read(error, path, where) from None
        return copy

    def close(self) -> None:
        """Take the folder away, with what is in it."""
        if self._folder is not None:
            self._folder.cleanup()
            self._folder = None


def is_same(path: str, as_this: Copy, where: Where) -> bool:
    """Whether a file is the one that was copied. Raises ``Refused`` if it cannot be read."""
    _has_to_be(path, where)
    try:
        return os.path.getsize(path) == as_this.bytes and _read(path, None) == as_this
    except OSError as error:
        raise _not_read(error, path, where) from None


def inside(identity: str, name: str) -> str:
    """What the copy of a file is called inside the project: its identity, and of its name
    what any system can write, for who opens the project with something else."""
    plain = "".join(one for one in unicodedata.normalize("NFKD", name) if not unicodedata.combining(one))
    plain = re.sub("[^A-Za-z0-9.-]+", "-", plain).rstrip(".")
    stem, ending = os.path.splitext(plain)
    if len(ending) <= _LONG // 4:
        plain = stem[:_LONG - len(ending)] + ending
    return f"files/{identity}_{plain[:_LONG]}"


def _has_to_be(path: str, where: Where) -> None:
    if not os.path.isfile(path):
        raise Refused(notices.NO_FILE.notice(where, path=path))


def _read(path: str, into: BinaryIO | None) -> Copy:
    """Read a file once, and copy it if there is where to."""
    size, sha256 = 0, hashlib.sha256()
    with open(path, "rb", buffering=0) as source:
        while piece := source.read(_PIECE):
            size += len(piece)
            sha256.update(piece)
            if into is not None:
                into.write(piece)
    return Copy(size, sha256.hexdigest())


def _not_read(error: OSError, path: str, where: Where) -> Refused:
    full = error.errno in (errno.ENOSPC, errno.EDQUOT)
    return Refused((notices.NO_ROOM if full else notices.FILE_NOT_READ).notice(where, path=path))

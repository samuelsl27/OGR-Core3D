# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""The file of a project, and the folder where its copies are while it is open.

The file is a ZIP with the model, as text, and a copy of each file that was brought. In the
folder each copy is called by its SHA-256, so the same file is only there once, and one that
is not used any more is still there if what was done is undone.
"""
from __future__ import annotations

import copy as copying
import errno
import hashlib
import os
import re
import secrets
import shutil
import struct
import tempfile
import time
import unicodedata
import zipfile
import zlib
from collections.abc import Callable, Iterable
from contextlib import suppress
from pathlib import Path
from typing import BinaryIO, NamedTuple

from . import notices, review, written
from .kinds import Where, shown
from .model import File, Model
from .notices import Refused
from .written import Read

__all__: list[str] = []  # for this repository only: not promised

#: What the model is called inside the file of a project.
MODEL = "model.json"

_PIECE = 1 << 20
#: How much is pressed of what is saved: more takes four times longer, to leave it in two thirds.
_LEVEL = 1
#: How long to wait, in seconds, each time that a file is taken by another program.
_WAITS = (0.05, 0.1, 0.2, 0.4, 0.8)
_FULL = (errno.ENOSPC, errno.EDQUOT)
#: How long the text of a model can be, in bytes: what is longer would fill the memory.
_LONGEST = 1 << 28
#: What a ZIP starts with, and what its end starts with if it has nothing to say after it.
_START, _END, _END_LONG = b"PK\x03\x04", b"PK\x05\x06", 22
#: What a ZIP says of each thing that is not read here: it is ciphered, in one way or in
#: another, or it is only what changes of another file.
_NOT_READ = 0x01 | 0x40 | 0x20
#: What Python raises with a ZIP that is not right.
_BAD = (zipfile.BadZipFile, zlib.error, struct.error, NotImplementedError, EOFError, UnicodeDecodeError)
#: From how many letters on a path is long for Windows: it admits 259, and 247 in a folder.
_LONG_PATH = 240
#: How long the name of a copy can be inside the project, without its identity.
_LONG = 60


class Copy(NamedTuple):
    """What is known of a file after reading it whole."""

    bytes: int
    sha256: str


class Mark(NamedTuple):
    """How a project was left: its size, and its end, where a ZIP says all that it has with
    the sum of each thing. Its day is not enough: a program that copies folders changes it."""

    size: int
    end_at: int
    end: str


class Places:
    """Where the files of a script are looked for: folders, and projects that have them.
    Raises ``Refused`` if one of them is not there."""

    def __init__(self, places: str | os.PathLike[str] | Iterable[str | os.PathLike[str]]) -> None:
        self._all = [os.path.abspath(one) for one in ([places] if isinstance(places, str | os.PathLike) else places)]
        self._projects: dict[str, tuple[Model, Desk]] = {}
        for one in self._all:
            if not os.path.exists(reach(one)):
                raise Refused(notices.NO_SUCH_PLACE.notice(path=one))

    def find(self, path: str, as_this: Copy, where: Where) -> tuple[str, str]:
        """The file that is ``as_this``, and if there is none, one that is called like
        ``path``: where it is, and what it is called there. If ``path`` has a folder, it is
        looked for there before. Raises ``Refused`` if there is none."""
        folder, name = os.path.split(path)
        places = [*([os.path.abspath(folder)] if folder or not self._all else []), *self._all]
        for look in (self._same, self._called):
            for place in places:
                if found := look(place, name, as_this):
                    return found
        raise Refused(notices.NOT_FOUND.notice(where, name=name, places=tuple(places)))

    def _same(self, place: str, name: str, as_this: Copy) -> tuple[str, str] | None:
        """The one that has the same inside. Only those of its size are read."""
        if os.path.isfile(reach(place)):
            return self._in_project(place, lambda one: (one.bytes, one.sha256) == as_this)
        try:
            with os.scandir(reach(place)) as all_of_them:
                there = sorted((one.name != name, one.name) for one in all_of_them
                               if one.is_file() and one.stat().st_size == as_this.bytes)
        except OSError:
            return None
        for _, one in there:
            with suppress(Refused):  # it cannot be read
                if is_same(os.path.join(place, one), as_this, ()):
                    return os.path.join(place, one), one
        return None

    def _called(self, place: str, name: str, as_this: Copy) -> tuple[str, str] | None:
        if os.path.isfile(reach(place)):
            return self._in_project(place, lambda one: review.same(one.name) == review.same(name))
        path = os.path.join(place, name)
        return (path, name) if os.path.isfile(reach(path)) else None

    def _in_project(self, place: str, right: Callable[[File], bool]) -> tuple[str, str] | None:
        if place not in self._projects:
            desk = Desk()
            try:
                self._projects[place] = load(place, desk)[0].model, desk
            except BaseException:
                desk.close()
                raise
        model, desk = self._projects[place]
        return next(((str(desk.path(one.sha256)), one.name) for one in model.files if right(one) and desk.has(one.sha256)), None)

    def close(self) -> None:
        for _, desk in self._projects.values():
            desk.close()
        self._projects.clear()


class Desk:
    """A folder of its own for the copies of a project. It is made with the first one, and
    it is taken away when it is closed. ``places`` is where the files of a script are looked
    for: see :class:`Places`."""

    def __init__(self, places: str | os.PathLike[str] | Iterable[str | os.PathLike[str]] = ()) -> None:
        self.places = Places(places)
        self._folder: tempfile.TemporaryDirectory | None = None
        #: The SHA-256 that should have those that came damaged in their project.
        self.damaged: set[str] = set()

    def path(self, sha256: str) -> Path:
        """Where the copy with that SHA-256 is."""
        if self._folder is None:
            self._folder = tempfile.TemporaryDirectory(prefix="ogr3d-", ignore_cleanup_errors=True)
        return Path(self._folder.name, sha256)

    def has(self, sha256: str) -> bool:
        """Whether the copy with that SHA-256 is there, and is right."""
        return sha256 not in self.damaged and self.path(sha256).exists()

    def not_right(self, files: Iterable[File]) -> set[str]:
        """The SHA-256 of those of ``files`` whose copy came damaged, or has gone from here."""
        return {one.sha256 for one in files if not self.has(one.sha256)}

    def bring(self, path: str, where: Where) -> Copy:
        """Copy a file, and say what it is: of what has been copied, for the file can
        change afterwards. Raises ``Refused`` if it cannot be, and then it leaves nothing."""
        _has_to_be(path, where)
        try:
            with open(reach(path), "rb", buffering=0) as source:
                copy = self._take(source)
        except OSError as error:
            raise _not_read(error, path, where) from None
        if not copy.bytes:
            raise Refused(notices.EMPTY_FILE.notice(where, path=path))
        return copy

    def unpack(self, source: BinaryIO, size: int, one: File) -> None:
        """Copy ``one``, which is in a project and says that it has ``size`` bytes. If it is
        damaged, what can be read of it is kept as it is, so that saving the project does not
        lose it."""
        if self._take(source, one.sha256, size) != (one.bytes, one.sha256):
            self.damaged.add(one.sha256)

    def _take(self, source: BinaryIO, called: str | None = None, most: int | None = None) -> Copy | None:
        """Copy what there is in ``source``, up to ``most`` bytes, and call it by its SHA-256
        or as it is said. If it cannot be read to its end it gives nothing."""
        half = self.path("half")
        try:
            with open(half, "wb") as into:
                try:
                    copy = _read(source, into, most)
                except _BAD:
                    copy = None
                some = into.tell()
            if some:
                called = called or copy.sha256
                os.replace(half, self.path(called))
                self.damaged.discard(called)
        finally:
            half.unlink(missing_ok=True)
        return copy

    def room(self) -> int:
        """How many bytes still fit in the disk where it is."""
        return shutil.disk_usage(self.path("").parent)[2]

    def close(self) -> None:
        """Take the folder away, with what is in it."""
        self.places.close()
        if self._folder is not None:
            self._folder.cleanup()
            self._folder = None


def reach(path: str) -> str:
    """``path`` as the system has to be asked for it. In Windows a long one is only admitted
    if it has been told so, and if not, when it is asked for in this way."""
    if os.name != "nt" or path.startswith(("\\\\?\\", "\\\\.\\")):
        return path
    whole = os.path.abspath(path)
    if len(whole) < _LONG_PATH:
        return path
    return rf"\\?\UNC{whole[1:]}" if whole.startswith("\\\\") else rf"\\?\{whole}"


def is_same(path: str, as_this: Copy, where: Where) -> bool:
    """Whether a file is the one that was copied. Raises ``Refused`` if it cannot be read."""
    _has_to_be(path, where)
    try:
        with open(reach(path), "rb", buffering=0) as source:
            return os.path.getsize(reach(path)) == as_this.bytes and _read(source) == as_this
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


# ------------------------------------------------------------ the file of a project


def load(path: str, desk: Desk) -> tuple[Read, Mark]:
    """What the project in ``path`` has, with its copies already in ``desk``, and how it was.
    Raises ``Refused``, which says why, if it cannot be opened."""
    _has_to_be(path, ())
    name = os.path.basename(path)
    try:
        with open(reach(path), "rb") as file:
            _looks_like_one(file)
            with zipfile.ZipFile(file) as whole:
                mark = _mark(file, whole.start_dir)
                entries = _entries(whole)
                name = MODEL
                read = written.read(_text(whole, entries[MODEL]))
                _only_these(entries, {one.inside for one in read.model.files})
                if read.model.files and sum(one.file_size for one in entries.values()) > desk.room():
                    raise OSError(errno.ENOSPC, "")
                for one in read.model.files:
                    name = one.inside
                    _unpack(whole, entries.get(name), one, desk)
    except OSError as error:
        raise _not_read(error, path, ()) from None
    except Refused as error:
        raise Refused(error.notice._replace(where=(("project", path), *error.notice.where))) from None
    except _BAD:
        raise Refused(notices.BADLY_PACKED.notice((("project", path),), name=name)) from None
    return read, mark


def _unpack(whole: zipfile.ZipFile, entry: zipfile.ZipInfo | None, one: File, desk: Desk) -> None:
    """Copy a file of the project. If it is damaged the project is opened all the same, but
    not if it has more than it says. One that is spoilt can also go on after its end, but then
    what there is up to there is not what the ZIP says: if it is, somebody has made it so."""
    if entry is None:
        desk.damaged.add(one.sha256)
        return
    try:
        source = _unpacked(whole, entry)
    except (zipfile.BadZipFile, ValueError):  # what is written just before it is spoilt, or where it is
        desk.damaged.add(one.sha256)
        return
    with source:
        desk.unpack(source, entry.file_size, one)
        try:
            more = bool(source.read(1))
        except _BAD:
            more = False
    if more and entry.CRC == (_sum(desk.path(one.sha256)) if entry.file_size else 0):
        raise zipfile.BadZipFile


def _sum(path: Path) -> int:
    """The sum of a file, as a ZIP has it."""
    found = 0
    with open(path, "rb", buffering=0) as source:
        while piece := source.read(_PIECE):
            found = zlib.crc32(piece, found)
    return found


def _looks_like_one(file: BinaryIO) -> None:
    """It starts and ends as a ZIP, with nothing before nor after."""
    start = file.read(len(_START) + 26 + len(MODEL))
    file.seek(max(0, file.seek(0, os.SEEK_END) - _END_LONG))
    end = file.read()
    if not start.startswith(_START) or not (end.startswith(_END) or start.endswith(MODEL.encode())):
        raise Refused(notices.NOT_A_MODEL.notice())
    if not end.startswith(_END):
        raise Refused(notices.CUT_SHORT.notice())


def _entries(whole: zipfile.ZipFile) -> dict[str, zipfile.ZipInfo]:
    """What is inside, by its name as it is there. Each one is only once, and they begin
    where the file does."""
    found = {one.orig_filename: one for one in whole.infolist()}
    if MODEL not in found:
        raise Refused(notices.NOT_A_MODEL.notice())
    if len(found) < len(whole.infolist()) or min(one.header_offset for one in found.values()):
        raise zipfile.BadZipFile
    return found


def _only_these(entries: dict[str, zipfile.ZipInfo], copies: set[str]) -> None:
    """There is nothing but the model and its copies: what is not known would be lost when it
    is saved, and can be there to do harm."""
    for name in entries:
        if name not in (MODEL, "files/") and name not in copies:
            raise Refused(notices.STRANGER_INSIDE.notice(name=shown(name)))


def _text(whole: zipfile.ZipFile, entry: zipfile.ZipInfo) -> bytes:
    """The model, as it is written."""
    if entry.file_size > _LONGEST:
        raise Refused(notices.TOO_LONG.notice())
    with _unpacked(whole, entry) as source:
        text = source.read()
    if len(text) != entry.file_size or zlib.crc32(text) != entry.CRC:
        raise zipfile.BadZipFile
    return text


def _unpacked(whole: zipfile.ZipFile, entry: zipfile.ZipInfo) -> BinaryIO:
    """What is in a place of the ZIP, up to a byte more than it says that it has. Python
    stops where it says, and then it cannot be known that there was more."""
    if entry.flag_bits & _NOT_READ or entry.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
        raise NotImplementedError
    more = copying.copy(entry)
    more.file_size += 1
    del more.CRC  # it would be of one byte less: who asks for it looks at it
    return whole.open(more)


def save(path: str, text: str, files: tuple[File, ...], desk: Desk, was: Mark | None, over: bool) -> Mark:
    """Write a project: ``text``, which is its model, and the copies of ``files``, which are
    in ``desk``. It is written at the side, and takes the place of what was in ``path`` when
    it is whole. ``was`` is how this project left what is there, or ``None`` if it is not its
    own; with ``over``, whatever there is can be lost. Raises ``Refused`` if it cannot be
    written, and then what was there is as it was."""
    if os.path.islink(reach(path)):  # it is not the link that has to be changed
        path = os.path.realpath(path)
    there = reach(path)
    if os.path.exists(there) and not os.access(there, os.W_OK):
        raise Refused(notices.PROTECTED.notice(path=path))
    if not over:
        _has_to_be_its_own(path, was)
    half = reach(os.path.join(os.path.dirname(path), f"{os.path.basename(path)[:50]}.{secrets.token_hex(4)}.tmp"))
    try:
        with open(half, "x+b") as into:
            mark = _mark(into, _pack(into, text.encode("utf-8"), files, desk))
            into.flush()
            os.fsync(into.fileno())
        if not over:  # again, for it has taken a while
            _has_to_be_its_own(path, was)
        if os.path.exists(there):
            shutil.copymode(there, half)
        _patiently(os.replace, half, there)
    except OSError as error:
        raise _not_saved(error, path) from None
    finally:
        with suppress(OSError):  # if it took its place, it is not there
            _patiently(os.unlink, half)
    return mark


def _mark(file: BinaryIO, end_at: int) -> Mark:
    """The mark of a file, with its end from ``end_at`` on."""
    size = file.seek(0, os.SEEK_END)
    file.seek(end_at)
    return Mark(size, end_at, hashlib.sha256(file.read()).hexdigest())


def _has_to_be_its_own(path: str, was: Mark | None) -> None:
    """There is nothing in ``path``, or it is as this project left it."""
    there = reach(path)
    if not os.path.exists(there):
        return
    if was is None:
        raise Refused(notices.NOT_ITS_OWN.notice(path=path))
    try:
        with open(there, "rb") as file:
            same = os.path.getsize(there) == was.size and _mark(file, was.end_at) == was
    except OSError:
        raise Refused(notices.TAKEN.notice(path=path)) from None
    if not same:
        raise Refused(notices.CHANGED_OUTSIDE.notice(path=path))


def _patiently(work: Callable[..., object], *given: str) -> None:
    """In Windows an antivirus, or a program that copies a folder somewhere else, has a file
    for a moment when it has just been made."""
    for wait in _WAITS if os.name == "nt" else ():
        try:
            work(*given)
            return
        except PermissionError:
            time.sleep(wait)
    work(*given)


def _not_saved(error: OSError, path: str) -> Refused:
    if error.errno in _FULL:
        return Refused(notices.NO_ROOM_TO_SAVE.notice(path=path))
    if isinstance(error, PermissionError):
        if error.filename2 is None:  # it was not taking the place of the other one
            return Refused(notices.FOLDER_FORBIDDEN.notice(path=os.path.dirname(path)))
        return Refused(notices.TAKEN.notice(path=path))
    return Refused(notices.NOT_SAVED.notice(path=path, why=error.strerror or str(error)))


def _pack(into: BinaryIO, text: bytes, files: tuple[File, ...], desk: Desk) -> int:
    """Write the ZIP, and say where its end begins."""
    with zipfile.ZipFile(into, "w") as whole:
        with whole.open(_entry(MODEL, len(text), pressed=True), "w") as place:
            place.write(text)
        for one in files:
            path, damaged = desk.path(one.sha256), one.sha256 in desk.damaged
            if damaged and not path.exists():
                continue  # there was nothing of it in the project either
            lost = Refused(notices.COPY_LOST.notice((("files", one.name),), (one.id,)))
            try:
                source = open(path, "rb", buffering=0)
            except OSError:
                raise lost from None
            with source:
                size = os.path.getsize(path)
                with whole.open(_entry(one.inside, size, _can_be_pressed(source, size)), "w") as place:
                    copy = _read(source, place)
            if copy != (one.bytes, one.sha256) and not damaged:
                raise lost
    return whole.start_dir


def _entry(name: str, size: int, pressed: bool) -> zipfile.ZipInfo:
    """A place in the ZIP. It says neither the day nor the system it was made in, so that the
    same model is always the same file."""
    entry = zipfile.ZipInfo(name)  # without a day, it is the first one that a ZIP can say
    entry.create_system = 3
    entry.external_attr = 0o644 << 16
    entry.file_size = size  # from 4 GB on it is written in another way, and has to be known before
    entry.compress_type = zipfile.ZIP_DEFLATED if pressed else zipfile.ZIP_STORED
    entry.compress_level = _LEVEL
    return entry


def _can_be_pressed(source: BinaryIO, size: int) -> bool:
    """Whether it is worth the time to press it: a piece of its middle says what is saved. Of
    a file that already was, nothing is."""
    source.seek(max(0, size - _PIECE // 4) // 2)
    some = source.read(_PIECE // 4)
    source.seek(0)
    return len(zlib.compress(some, _LEVEL)) < 0.8 * len(some)


def _has_to_be(path: str, where: Where) -> None:
    if not os.path.isfile(reach(path)):
        raise Refused(notices.NO_FILE.notice(where, path=path))


def _read(source: BinaryIO, into: BinaryIO | None = None, most: int | None = None) -> Copy:
    """Read a file once, up to ``most`` bytes, and copy it if there is where to."""
    size, sha256 = 0, hashlib.sha256()
    while piece := source.read(_PIECE if most is None else min(_PIECE, most - size)):
        size += len(piece)
        sha256.update(piece)
        if into is not None:
            into.write(piece)
    return Copy(size, sha256.hexdigest())


def _not_read(error: OSError, path: str, where: Where) -> Refused:
    return Refused((notices.NO_ROOM if error.errno in _FULL else notices.FILE_NOT_READ).notice(where, path=path))

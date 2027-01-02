# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""What an image or a PDF says without showing it: author, program, comments. And what a
project has inside.

PNG and JPEG, their fields of text, their EXIF and their colour profile. PDF, its
strings and its metadata, also inside packed objects; what is drawn on the page
is not looked at. A project, all the texts of its model, and its copies, which are files
like any other. Any other binary file cannot be looked at, and it is said.
Standard library only.
"""
from __future__ import annotations

import io
import json
import re
import struct
import zipfile
import zlib
from collections.abc import Iterator

__all__: list[str] = []  # for this repository only: not promised

#: Runs of characters that can be read, in the middle of numbers.
_READABLE = re.compile(r"[^\x00-\x1f\x7f-\x9f]{3,}")


#: What a project is called inside, and how long is what a ZIP says before each thing that
#: it has, of each one at its end, and at its very end.
_MODEL, _BEFORE, _EACH, _END = "model.json", 30, 46, 22


class Unreadable(Exception):
    """The file holds data that cannot be looked at."""


class _Pairs(list):
    """A record of a model, with all that is written in it, also what is twice."""


def project(data: bytes) -> tuple[list[tuple[str, str]], list[tuple[str, bytes]]] | None:
    """What there is in a project: ``(where, text)`` for each text of its model, and
    ``(name, data)`` for each copy. Or None if ``data`` is not one. Raises
    :class:`Unreadable` if it has something else, or cannot be read."""
    if not data.startswith(b"PK\3\4") or data[_BEFORE:_BEFORE + len(_MODEL)] != _MODEL.encode():
        return None
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as whole:
            entries = whole.infolist()
            packed = sum(_BEFORE + len(one.orig_filename) + one.compress_size for one in entries)
            if len(data) != packed + sum(_EACH + len(one.orig_filename) for one in entries) + _END:
                raise Unreadable("a project with something more than its model and its copies")
            inside = [(one.orig_filename, whole.read(one)) for one in entries]
        said = json.loads(inside[0][1].decode("utf-8"), object_pairs_hook=_Pairs)
    except (zipfile.BadZipFile, zlib.error, ValueError, NotImplementedError, RuntimeError, EOFError) as error:
        raise Unreadable("a project that is broken") from error
    return [(" ".join([f"{_MODEL},", *way]), text) for way, text in _texts(said, ())], inside[1:]


def _texts(said: object, way: tuple[str, ...]) -> Iterator[tuple[tuple[str, ...], str]]:
    """Each text of a model, with the way to it. The names of its data are texts too."""
    if isinstance(said, str):
        yield way, said
    elif isinstance(said, _Pairs):
        for name, one in said:
            yield way, name
            yield from _texts(one, (*way, name))
    elif isinstance(said, list):
        for number, one in enumerate(said, 1):
            yield from _texts(one, (*way, str(number)))


def look(data: bytes) -> list[tuple[str, str]] | None:
    """``(field, text)`` for each hidden text of a binary file, or None if ``data``
    is a text. Raises :class:`Unreadable` if some of it cannot be looked at."""
    for start, fields in ((b"\x89PNG\r\n\x1a\n", _png), (b"\xff\xd8\xff", _jpeg), (b"%PDF", _pdf)):
        if data.startswith(start):
            return [(field, _text(body)) for field, body in fields(data)]
    if b"\0" in data[:8192]:
        raise Unreadable("a binary file of a kind that is not known")
    return None


def _text(body: bytes) -> str:
    """What can be read of ``body``, one run on each line. Without its zeros, so
    that a text of two bytes for each letter is read like the others."""
    body = body.replace(b"\0", b"")
    try:
        text = body.decode("utf-8")
    except UnicodeDecodeError:
        text = body.decode("latin-1")
    return "\n".join(_READABLE.findall(text))


def _inflate(body: bytes, where: str) -> bytes:
    try:
        return zlib.decompressobj().decompress(body)
    except zlib.error as error:
        raise Unreadable(f"{where} cannot be unpacked") from error


def _png(data: bytes):
    at, kind = 8, b""
    while kind != b"IEND":
        if at + 12 > len(data):
            raise Unreadable("a PNG that ends too soon")
        size, kind = struct.unpack(">I4s", data[at:at + 8])
        body = data[at + 8:at + 8 + size]
        at += 12 + size
        if kind not in (b"tEXt", b"zTXt", b"iTXt", b"iCCP", b"eXIf"):
            continue
        where = "PNG " + kind.decode("ascii")
        if kind == b"eXIf":
            yield where, body
            continue
        keyword, _, rest = body.partition(b"\0")
        if kind in (b"zTXt", b"iCCP"):
            rest = _inflate(rest[1:], where)
        elif kind == b"iTXt":
            packed, others = rest[:1] == b"\1", rest[2:].split(b"\0", 2)
            others[-1] = _inflate(others[-1], where) if packed else others[-1]
            rest = b"\n".join(others)
        yield where, keyword + b"\n" + rest
    if at != len(data):
        raise Unreadable("a PNG with something after its end")


def _jpeg(data: bytes):
    at = 2
    while True:
        if at + 4 > len(data) or data[at] != 0xFF:
            raise Unreadable("a JPEG that ends too soon or is broken")
        marker, size = struct.unpack(">xBH", data[at:at + 4])
        if marker == 0xDA:  # from here on, the image
            break
        if marker == 0xFE or 0xE0 <= marker <= 0xEF:
            yield "JPEG comment" if marker == 0xFE else f"JPEG APP{marker - 0xE0}", data[at + 4:at + 2 + size]
        at += 2 + size
    if not data.endswith(b"\xff\xd9"):
        raise Unreadable("a JPEG with something after its end")


#: An object with a stream: its dictionary, never across another object.
_STREAM = re.compile(rb"\bobj\b((?:(?!\bobj\b).)*?)\bstream\r?\n(.*?)endstream", re.DOTALL)
_STRING = re.compile(rb"\(((?:[^()\\]|\\.|\((?:[^()\\]|\\.)*\))*)\)|<([0-9A-Fa-f\s]+)>", re.DOTALL)
_ESCAPE = re.compile(rb"\\([0-7]{1,3}|.)", re.DOTALL)
_FILTER = re.compile(rb"/Filter\s*(?:\[([^\]]*)\]|(/\w+))")


def _pdf(data: bytes):
    if b"/Encrypt" in data:
        raise Unreadable("a PDF with a password")
    outside, at = [], 0
    for match in _STREAM.finditer(data):
        dictionary, body = match.groups()
        outside.append(data[at:match.start(2)])
        at = match.end(2)
        kind = re.search(rb"/Type\s*/(Metadata|ObjStm)\b", dictionary)
        if not kind:
            continue
        packed = _FILTER.search(dictionary)
        if packed:
            if (packed.group(1) or packed.group(2)).strip() != b"/FlateDecode" or b"/Predictor" in dictionary:
                raise Unreadable("a PDF with its data packed in a way that is not known")
            body = _inflate(body, "a PDF whose data")
        yield "PDF metadata", body if kind.group(1) == b"Metadata" else _strings(body)
    outside.append(data[at:])
    yield "PDF", _strings(b"".join(outside))


def _strings(body: bytes) -> bytes:
    """The strings of a piece of a PDF, one on each line: the rest is its syntax."""
    def written(match) -> bytes:
        said = match.group(1)
        return bytes((int(said, 8) & 255,)) if said[:1].isdigit() else said
    found = []
    for plain, digits in _STRING.findall(body):
        digits = b"".join(digits.split())
        found.append(bytes.fromhex((digits + b"0" * (len(digits) % 2)).decode()) if digits
                     else _ESCAPE.sub(written, plain))
    return b"\n".join(found)

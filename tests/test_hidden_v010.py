# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T6; RF-27): what an image or a PDF says without showing it.
The files are made here, byte by byte, with a made-up name inside."""
from __future__ import annotations

import struct
import zlib

from _trees import tree
from ogr3d_core.checks import hidden, names, public

SAMPLE = names.sample()
SAID = SAMPLE.encode("ascii")
WIDE = b"\xfe\xff" + SAMPLE.encode("utf-16-be")


def png(*chunks: tuple[bytes, bytes]) -> bytes:
    out = b"\x89PNG\r\n\x1a\n"
    for kind, body in ((b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0)), *chunks,
                       (b"IDAT", zlib.compress(b"\0\0")), (b"IEND", b"")):
        out += struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    return out


def jpeg(*segments: tuple[int, bytes]) -> bytes:
    out = b"\xff\xd8"
    for marker, body in segments:
        out += bytes((0xFF, marker)) + struct.pack(">H", len(body) + 2) + body
    return out + b"\xff\xda\x00\x02\x12\x34\xff\xd9"


def pdf(*objects: bytes) -> bytes:
    body = b"".join(b"%d 0 obj\n%s\nendobj\n" % (n, o) for n, o in enumerate(objects, 1))
    return b"%PDF-1.7\n" + body + b"trailer\n<</Size 9>>\n%%EOF\n"


def stream(dictionary: bytes, body: bytes) -> bytes:
    return b"<<" + dictionary + b"/Length %d>>\nstream\n" % len(body) + body + b"\nendstream"


WITH_THE_NAME = {
    "text.png": png((b"tEXt", b"Author\0" + SAID)),
    "packed.png": png((b"zTXt", b"Comment\0\0" + zlib.compress(SAID))),
    "world.png": png((b"iTXt", b"XML:com.adobe.xmp\0\0\0\0\0<x>" + SAID + b"</x>")),
    "world_packed.png": png((b"iTXt", b"Title\0\1\0es\0T\0" + zlib.compress(SAID))),
    "exif.png": png((b"eXIf", b"II*\0" + SAMPLE.encode("utf-16-le"))),
    "profile.png": png((b"iCCP", b"p\0\0" + zlib.compress(b"\0\0desc" + SAID))),
    "comment.jpg": jpeg((0xFE, SAID)),
    "exif.jpg": jpeg((0xE0, b"JFIF\0"), (0xE1, b"Exif\0\0II*\0\1\0" + SAID + b"\0")),
    "info.pdf": pdf(b"<</Producer(" + SAID + b")>>"),
    "wide.pdf": pdf(b"<</Author(" + WIDE + b")>>"),
    "octal.pdf": pdf(b"<</Author(" + b"".join(b"\\%03o" % c for c in WIDE) + b")>>"),
    "hex.pdf": pdf(b"<</Author<" + WIDE.hex().encode() + b">>>"),
    "xmp.pdf": pdf(stream(b"/Type/Metadata/Subtype/XML", b"<x>" + SAID + b"</x>")),
    "xmp_packed.pdf": pdf(stream(b"/Type /Metadata/Filter /FlateDecode", zlib.compress(b"<x>" + SAID + b"</x>"))),
    "objects.pdf": pdf(stream(b"/Type/ObjStm/N 1/First 4/Filter/FlateDecode",
                              zlib.compress(b"9 0 <</Author(" + SAID + b")>>"))),
    "list.pdf": pdf(stream(b"/Type/Metadata/Filter[ /FlateDecode ]", zlib.compress(SAID))),
}
CLEAN = {
    "a.png": png((b"tEXt", b"Software\0a program")),
    "a.jpg": jpeg((0xE0, b"JFIF\0")),
    # its dictionaries are full of slashes, and a page may hold any byte
    "a.pdf": pdf(b"<</S/Transparency/Producer(a \\(good\\) program)>>",
                 stream(b"/Filter/DCTDecode", b"\1(" + SAID + b")\2")),
}
UNREADABLE = {
    "cut.png": WITH_THE_NAME["text.png"][:60],
    "broken.png": png((b"zTXt", b"Comment\0\0not packed")),
    "more.png": png() + b"and more",
    "cut.jpg": jpeg((0xFE, SAID))[:12],
    "more.jpg": jpeg() + b"and more",
    "locked.pdf": pdf(b"<</Author(x)>>") + b"trailer\n<</Encrypt 5 0 R>>\n",
    "other.pdf": pdf(stream(b"/Type/Metadata/Filter/LZWDecode", b"\x80\x0b\x60")),
    "two.pdf": pdf(stream(b"/Type/Metadata/Filter[/ASCIIHexDecode/FlateDecode]", b"00")),
    "broken.pdf": pdf(stream(b"/Type/ObjStm/Filter/FlateDecode", b"not packed")),
    "unknown.bin": b"\0\1\2\3",
}


class TestHidden:
    def test_a_name_in_each_kind_of_data(self):
        with tree(WITH_THE_NAME) as root:
            found, warned = public.problems(root), public.warnings(root)
        assert not warned, warned
        for name in WITH_THE_NAME:
            mine = [line for line in found if line.startswith(name + " (")]
            assert len(mine) == 1 and "forbidden name: " in mine[0], (name, mine)
        assert len(found) == len(WITH_THE_NAME), found

    def test_an_address_and_a_path_too(self):
        text = b"someone" + b"@example.org C" + b":/work"
        with tree({"a.png": png((b"tEXt", b"Author\0" + text)), "a.pdf": pdf(b"<</Author(" + text + b")>>")}) as root:
            found = public.problems(root)
        assert [line.split(": ")[1] for line in found] == ["address", "path of a computer"] * 2, found

    def test_clean_ones(self):
        with tree(CLEAN) as root:
            assert (public.problems(root), public.warnings(root)) == ([], [])

    def test_it_warns_of_what_it_cannot_read(self):
        with tree(UNREADABLE) as root:
            warned = public.warnings(root)
        assert [line.split(":")[0] for line in warned] == sorted(UNREADABLE), warned

    def test_a_text_is_not_hidden_data(self):
        assert hidden.look(b"plain text") is None
        assert hidden.look("años, en otra codificación".encode("cp1252")) is None

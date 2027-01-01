# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T26; RF-7, RF-11): a file that is not a project, or that somebody has
made to do harm, is not opened. It is said what happens, and nothing is written anywhere."""
from __future__ import annotations

import hashlib
import io
import tempfile
import zipfile
import zlib
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

from _notices import refused
from _packed import remade, says
from ogr3d_core import archive, project
from ogr3d_core.addon import Addon

PROGRAM = Addon("example_slope", "0.1.0", ".exs")
TERRAIN = b"".join(b"%d.5 %d.0 120.0\n" % (680120 + one, 4160310 + one) for one in range(3000))
COPY = "files/f1_a.xyz"
DISK = "C" + ":"  # of no computer: put together here, for a whole path cannot be in what is public


@contextmanager
def _good() -> Iterator[Path]:
    """A project that is right, in a folder that is at the end as it was, but for what the
    test has put in its place."""
    with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as top:
        folder, temporary = Path(top, "one", "two"), Path(top, "temporary")
        folder.mkdir(parents=True)
        temporary.mkdir()
        (folder / "a.xyz").write_bytes(TERRAIN)
        with project.new(PROGRAM) as one:
            one.do("file.bring", path=folder / "a.xyz", unit="m")
            one.do("piece.add", name="Terreno", role="terrain", file="a.xyz")
            one.save(folder / "a.exs")
        with mock.patch.object(tempfile, "tempdir", str(temporary)):
            yield folder / "a.exs"
        assert sorted(each.relative_to(top).as_posix() for each in Path(top).rglob("*")) == [
            "one", "one/two", "one/two/a.exs", "one/two/a.xyz", "temporary"]


def _why(path: Path) -> str:
    """Why it is not opened, having looked that it says which one it is and how to go on."""
    said = refused(project.open, PROGRAM, path)
    assert str(path) in said.text() and said.how and "  " not in said.text()
    return said.name


class TestNotAProject:
    def test_something_else(self):
        picture, other = b"\x89PNG\r\n\x1a\n" + bytes(200), io.BytesIO()
        with zipfile.ZipFile(other, "w") as whole:
            whole.writestr("word/document.xml", "<x/>")
        nothing = b"PK\x05\x06" + bytes(18)  # a ZIP with nothing in it
        for inside in (b"", b"x", b"title: a talus\n" * 50, picture, other.getvalue(), nothing, TERRAIN, b"PK\x03\x04", b"PK\x03\x04" * 30):
            with _good() as path:
                path.write_bytes(inside)
                assert _why(path) == "not_a_model", inside[:20]

    def test_it_is_cut(self):
        with _good() as path:
            whole = path.read_bytes()
            for size in (40, 200, len(whole) // 2, len(whole) - 100, len(whole) - 22, len(whole) - 1):
                path.write_bytes(whole[:size])
                assert _why(path) == "cut_short", size

    def test_the_model_is_not_in_it_or_is_twice(self):
        with _good() as path:
            remade(path, lambda inside: inside.update({"Model.json": inside.pop("model.json")}))
            assert _why(path) == "not_a_model"
        with _good() as path:
            with zipfile.ZipFile(path, "a") as whole, mock.patch("warnings.warn"):
                whole.writestr("model.json", "{}")
            assert _why(path) == "badly_packed"


class TestToDoHarm:
    def test_it_wants_to_write_outside_its_folder(self):
        for name in ("../../evil.txt", "..\\..\\evil.txt", "files/../../../evil.txt", "/evil.txt", f"{DISK}/evil.txt", "C:evil.txt",
                     "//server/evil.txt".replace("/", "\\"), "files/../evil.txt", "files\\..\\evil.txt", "evil.txt", "files/f1_a.xyz/evil.txt",
                     "files/f9_evil.txt", "files/CON", "files/f1_a.xyz:evil", "files/f1_a.xyz\0evil", "MODEL.JSON"):
            with _good() as path:  # and it looks that there is nothing new anywhere
                remade(path, lambda inside: inside.update({name: b"evil"}))
                assert _why(path) == "stranger_inside", name

    def test_it_says_which_one_is_not_known(self):
        with _good() as path:
            remade(path, lambda inside: inside.update({"evil.txt": b""}))
            assert refused(project.open, PROGRAM, path).text() == (
                f"Project «{path}»: It has something inside that is not of a project: «evil.txt». If you have packed it yourself, take "
                "that out. If not, do not trust it.")

    def test_the_model_itself_says_that_its_copy_is_outside(self):
        for name in ("../../evil.txt", "/evil.txt", f"{DISK}/evil.txt", "files/../../evil.txt", "files/f2_a.xyz", "model.json", "files/",
                     "files/f1_a/b.xyz", "files/f1_a\\\\b.xyz", "files/f1_ñ.xyz", "a.xyz"):
            with _good() as path:
                def change(inside):
                    inside["model.json"] = inside["model.json"].replace(COPY.encode(), name.encode())
                    inside[name.replace("\\\\", "\\")] = inside.pop(COPY) if name != "model.json" else inside["model.json"]
                remade(path, change)
                assert _why(path) == "not_inside", name

    def test_the_folder_can_be_said_too(self):
        # as some programs do when a folder is packed
        with _good() as path:
            remade(path, lambda inside: inside.update({"files/": b""}))
            with project.open(PROGRAM, path) as one:
                assert one.told == () and one.copy_of("a.xyz").read_bytes() == TERRAIN

    def test_the_model_says_that_it_is_less_than_it_is(self):
        with _good() as path:
            with zipfile.ZipFile(path) as whole:
                size, text = whole.getinfo("model.json").file_size, whole.read("model.json")
            for less, crc in ((size - 1, zlib.crc32(text[:-1])), (10, zlib.crc32(text[:10])), (size - 1, zlib.crc32(text))):
                says(path, "model.json", size=less, crc=crc)
                assert _why(path) == "badly_packed", less

    def test_a_copy_is_more_than_it_says(self):
        for compression in (zipfile.ZIP_DEFLATED, zipfile.ZIP_STORED):
            for size in (0, 1, 100, len(TERRAIN) - 1):
                with _good() as path:
                    remade(path, lambda inside: None, compression=compression)
                    says(path, COPY, size=size, crc=zlib.crc32(TERRAIN[:size]))
                    assert _why(path) == "badly_packed", size
                # and also if the model goes along with it
                if not size:
                    continue  # the model cannot say that there is nothing in it
                with _good() as path:
                    def less(inside):
                        inside["model.json"] = inside["model.json"].replace(b'"bytes": %d' % len(TERRAIN), b'"bytes": %d' % size).replace(
                            hashlib.sha256(TERRAIN).hexdigest().encode(), hashlib.sha256(TERRAIN[:size]).hexdigest().encode())
                    remade(path, less, compression=compression)
                    says(path, COPY, size=size, crc=zlib.crc32(TERRAIN[:size]))
                    assert _why(path) == "badly_packed", size

    def test_no_more_is_ever_written_than_what_it_says(self):
        bomb = bytes(50_000_000)  # a few kilobytes, when it is packed
        with _good() as path:
            remade(path, lambda inside: inside.update({COPY: bomb}))
            says(path, COPY, size=len(TERRAIN), crc=zlib.crc32(bytes(len(TERRAIN))))
            read, done = archive._read, []
            with mock.patch.object(archive, "_read", lambda *given: done.append(read(*given)) or done[-1]):
                refused(project.open, PROGRAM, path)
            assert [each.bytes for each in done] == [len(TERRAIN)]

    def test_a_model_that_would_fill_the_memory(self):
        with _good() as path, mock.patch.object(archive, "_LONGEST", 500):
            assert _why(path) == "too_long"
        with _good() as path:
            says(path, "model.json", size=archive._LONGEST + 1)
            assert _why(path) == "too_long"

    def test_it_does_not_fill_the_disk(self):
        with _good() as path, mock.patch.object(archive.shutil, "disk_usage", return_value=(10**12, 10**12, len(TERRAIN) - 1)):
            assert _why(path) == "no_room"
        with _good() as path:
            with mock.patch.object(archive.hashlib, "sha256", side_effect=OSError(28, "full")):
                assert _why(path) == "no_room"


class TestPackedInAnotherWay:
    def test_ways_that_are_not_read_here(self):
        for compression in (zipfile.ZIP_BZIP2, zipfile.ZIP_LZMA):
            with _good() as path:
                remade(path, lambda inside: None, compression=compression)
                assert _why(path) == "badly_packed"
        for fields in ({"flags": 1}, {"flags": 0x40}, {"flags": 0x20}, {"method": 99}, {"method": 9}):
            for name in ("model.json", COPY):
                with _good() as path:
                    says(path, name, **fields)
                    assert _why(path) == "badly_packed", (name, fields)

    def test_with_something_before_or_after(self):
        with _good() as path:
            path.write_bytes(path.read_bytes() + b"more")
            assert _why(path) == "cut_short"
        for before in (b"#!/bin/sh\n", b"PK\x03\x04"):
            with _good() as path:
                path.write_bytes(before + path.read_bytes())
                assert _why(path) in ("not_a_model", "badly_packed"), before

    def test_the_model_is_spoilt_inside(self):
        with _good() as path:
            data = bytearray(path.read_bytes())
            for at in range(60, 300, 7):
                spoilt = data.copy()
                spoilt[at] ^= 0x55
                path.write_bytes(spoilt)
                assert _why(path) == "badly_packed", at

    def test_nothing_in_it_is_run(self):
        # a copy is only copied, whatever it is
        with _good() as path:
            (path.parent / "a.xyz").write_bytes(b"raise SystemExit\n")
            with project.new(PROGRAM) as one:
                one.do("file.bring", path=path.parent / "a.xyz", unit="m")
                one.save(path, over=True)
            with project.open(PROGRAM, path) as two:
                assert two.copy_of("a.xyz").read_bytes() == b"raise SystemExit\n"

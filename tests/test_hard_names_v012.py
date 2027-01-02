# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T28; RF-1, RF-13): names with accents, in other scripts and with signs
that Windows does not admit, and folders of more than 260 letters, go there and come back.
Also in a Windows that has not been told to admit long ones."""
from __future__ import annotations

import ctypes
import json
import os
import shutil
import tempfile
import unicodedata
from collections.abc import Iterator
from contextlib import contextmanager, nullcontext
from pathlib import Path

from _notices import refused
from _packed import remade
from ogr3d_core import archive, project
from ogr3d_core.addon import Addon

PROGRAM = Addon("example_slope", "0.1.0", ".exs")
TERRAIN = b"680120.5 4160310.0 120.0\n" * 50
WINDOWS = os.name == "nt"
#: Of no computer: they are put together here, for a whole path cannot be in what is public.
DISK, SERVER = "C" + ":", "\\" + r"\server\share"


@contextmanager
def _folder() -> Iterator[Path]:
    top = tempfile.mkdtemp(prefix="ogr3d-test-")
    try:
        yield Path(top)
    finally:
        shutil.rmtree(archive.reach(top) if not WINDOWS else "\\\\?\\" + top)


@contextmanager
def _without_long_ones() -> Iterator[None]:
    """As in a Windows where they have not been turned on: it is asked of each program when
    it starts, and kept in a bit of what the system knows of it."""
    system, kernel = ctypes.WinDLL("ntdll"), ctypes.WinDLL("kernel32")
    system.RtlAreLongPathsEnabled.restype = ctypes.c_ubyte
    kernel.GetCurrentProcess.restype = ctypes.c_void_p
    known = (ctypes.c_void_p * 6)()
    assert system.NtQueryInformationProcess(ctypes.c_void_p(kernel.GetCurrentProcess()), 0, known, ctypes.sizeof(known), None) == 0
    bits = ctypes.c_ubyte.from_address(known[1] + 3)
    before = bits.value
    bits.value = before & 0x7F
    try:
        assert not system.RtlAreLongPathsEnabled()
        yield
    finally:
        bits.value = before


def _there_and_back(folder: Path, name: str, file: str) -> None:
    """Bring a file that is there, save the project there, open it and save it again."""
    with open(archive.reach(str(folder / file)), "wb") as into:
        into.write(TERRAIN)
    with project.new(PROGRAM) as one:
        one.do("file.bring", path=folder / file, unit="m")
        one.save(folder / name)
        one.do("project.set", title="Otra")
        one.save()
        assert one.path == folder / f"{name}.exs"
    with project.open(PROGRAM, folder / f"{name}.exs") as two:
        assert two.told == () and two.model == one.model
        called = two.model.files[0].name
        assert called == unicodedata.normalize("NFC", file).strip() and two.copy_of(file).read_bytes() == TERRAIN
        assert two.is_same(file, folder / file)
        two.save()
        assert refused(project.new(PROGRAM).save, folder / f"{name}.exs").name == "not_its_own"
    assert sorted(os.listdir(archive.reach(str(folder)))) == sorted((file, f"{name}.exs"))


class TestNames:
    def test_in_any_script(self):
        names = ["Año 1, ladera ñ", "Ladera (norte) & sur; 50 % #1", "斜面", "Склон", "منحدر", "talus 🏔", "a.b.c", " con espacios "]
        for name in (*names, unicodedata.normalize("NFD", names[0])):  # as a Mac writes it
            with _folder() as folder:
                _there_and_back(folder, name, f"{name}.xyz")

    def test_signs_that_windows_does_not_admit(self):
        # of a file they come from another system, and of a piece or a material from anywhere
        hard = 'a<b>:c/d\\e|f?g*"h". '
        with _folder() as folder, project.new(PROGRAM) as one:
            (folder / "a.xyz").write_bytes(TERRAIN)
            one.do("file.bring", path=folder / "a.xyz", unit="m")
            one.do("material.add", name=hard)
            one.do("piece.add", name=hard, role="layer", material=hard)
            one.save(folder / "a.exs")
            for name in (hard.strip(), "CON", "nul.xyz", "..", "../a.xyz", DISK + "\\a.xyz", "x" * 5000):
                def called(inside):
                    said = json.loads(inside["model.json"])
                    said["files"][0]["name"] = name
                    inside["model.json"] = json.dumps(said).encode()
                remade(folder / "a.exs", called)
                with project.open(PROGRAM, folder / "a.exs") as one:
                    assert one.told == () and one.model.files[0].name == name
                    assert one.copy_of(name).read_bytes() == TERRAIN
                    assert (one.model.pieces[0].name, one.model.materials[0].name) == (hard.strip(), hard.strip())
                    one.save()
            assert sorted(each.name for each in folder.iterdir()) == ["a.exs", "a.xyz"]

    def test_a_project_cannot_be_called_like_that(self):
        with _folder() as folder, project.new(PROGRAM) as one:
            (folder / "a").write_bytes(b"something")
            one.save(folder / "b.exs")
            names = ["a\0b"] + (["a:b", "a?", "a*b", 'a"b', "a<b", "a|b", "CON", "nul.exs", "lpt1", "a\nb", "b.exs:c"] if WINDOWS else [])
            for name in names:
                said = refused(one.save, f"{folder}{os.sep}{name}")
                assert said.name == "name_not_admitted" and "\0" not in said.text() and "\n" not in said.text(), name
            assert sorted(each.name for each in folder.iterdir()) == ["a", "b.exs"] and (folder / "a").read_bytes() == b"something"
            assert refused(project.open, PROGRAM, folder / "a\0b").name == "no_file"


class TestLongFolders:
    def test_more_than_260_letters(self):
        for each in (nullcontext, _without_long_ones) if WINDOWS else (nullcontext,):
            with _folder() as top, each():
                # a Mac does not admit more than 1024, with the folder where they are made
                for folder in (top.joinpath(*["carpeta muy larga " + "ñ" * 40] * 6), top.joinpath(*["b" * 50] * 15)):
                    os.makedirs(archive.reach(str(folder)))
                    assert len(str(folder)) > 260
                    _there_and_back(folder, "Ladera norte", "Terreno.xyz")

    def test_just_at_the_limit(self):
        # what is written at the side has a longer name than the project
        for each in (nullcontext, _without_long_ones) if WINDOWS else (nullcontext,):
            with _folder() as top, each():
                for size in (*range(225, 262, 3), 259, 260):
                    folder = top / "a" / ("b" * (size - len(str(top)) - 12))
                    os.makedirs(archive.reach(str(folder)))
                    assert len(str(folder / "c.exs")) in range(size - 5, size + 1)
                    _there_and_back(folder, "c", "d.xyz")

    def test_what_is_said_is_what_was_written(self):
        with _folder() as top:
            folder = top.joinpath(*["a" * 50] * 6)
            assert refused(project.open, PROGRAM, folder / "a.exs").text().startswith(f"There is no file {folder / 'a.exs'}.")
            with project.new(PROGRAM) as one:
                assert refused(one.save, folder / "a.exs").text().startswith(f"There is no folder {folder}.")

    def test_how_windows_is_asked_for_them(self):
        if not WINDOWS:
            assert archive.reach("a" * 300) == "a" * 300
            return
        long = "\\".join(["a" * 50] * 6)
        for path, asked in ((rf"{DISK}\{long}", rf"\\?\{DISK}\{long}"), (rf"{SERVER}\{long}", rf"\\?\UNC{SERVER[1:]}\{long}"),
                            (rf"{DISK}\b\..\{long}/c", rf"\\?\{DISK}\{long}\c"), (rf"\\?\{DISK}\{long}", rf"\\?\{DISK}\{long}"),
                            (rf"{DISK}\short", rf"{DISK}\short"), ("short", "short"), (long, rf"\\?\{os.getcwd()}\{long}")):
            assert archive.reach(path) == asked, path

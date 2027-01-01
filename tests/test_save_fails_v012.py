# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T24; RF-9): if saving fails, whatever it fails for, the project that was
there is as it was, nothing is left at its side, and it is said what happened."""
from __future__ import annotations

import errno
import io
import os
import stat
import subprocess
import sys
import tempfile
import threading
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

from _notices import caught, refused
from ogr3d_core import archive, project
from ogr3d_core.addon import Addon

PROGRAM = Addon("example_slope", "0.1.0", ".exs")
TERRAIN = b"680120.5 4160310.0 120.0\n" * 20_000
WINDOWS = os.name == "nt"


@contextmanager
def _saved() -> Iterator[tuple[project.Project, Path]]:
    """A project with a file, saved, and changed since."""
    with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as top, project.new(PROGRAM) as one:
        folder = Path(top, "here")
        folder.mkdir()
        (Path(top) / "a.xyz").write_bytes(TERRAIN)
        one.do("file.bring", path=Path(top) / "a.xyz", unit="m")
        one.save(folder / "a.exs")
        one.do("project.set", title="Otra cosa")
        yield one, folder


@contextmanager
def _as_it_was(folder: Path) -> Iterator[None]:
    """What is in the folder before is what is in it after, byte by byte."""
    before = {each.name: each.read_bytes() for each in folder.iterdir()}
    yield
    assert {each.name: each.read_bytes() for each in folder.iterdir()} == before


class _Fails(io.FileIO):
    """A file that fails when it has been given ``after`` bytes."""

    after, error = 0, OSError()

    def write(self, data) -> int:
        if self.tell() + len(data) > self.after:
            raise self.error
        return super().write(data)


def _failing(after: int, error: BaseException) -> Callable:
    """``open``, for the code that saves, with what it writes failing after some bytes."""
    def opened(path, mode="r", **more):
        if "x" not in mode:
            return open(path, mode, **more)
        file = _Fails(path, mode.replace("b", ""))
        file.after, file.error = after, error
        return file
    return mock.patch.object(archive, "open", opened, create=True)


@contextmanager
def _forbidden(folder: Path) -> Iterator[None]:
    """A folder where nothing new can be written, really."""
    if WINDOWS:
        subprocess.run(["icacls", str(folder), "/deny", "*S-1-1-0:(WD,AD)"], check=True, capture_output=True)
    else:
        folder.chmod(0o555)
    try:
        yield
    finally:
        if WINDOWS:
            subprocess.run(["icacls", str(folder), "/remove:d", "*S-1-1-0"], check=True, capture_output=True)
        else:
            folder.chmod(0o755)


class TestItFails:
    def test_the_disk_is_full(self):
        whole = len(TERRAIN)
        for code in (errno.ENOSPC, errno.EDQUOT):
            for after in (0, 10, 400, 2000, whole):  # before the model, in it, in the copy and never
                with _saved() as (one, folder), _as_it_was(folder) if after < whole else mock.MagicMock():
                    with _failing(after, OSError(code, "full")):
                        if after < whole:
                            said = refused(one.save)
                            assert said.name == "no_room_to_save" and str(folder / "a.exs") in said.text(), after
                        else:
                            one.save()

    def test_the_disk_is_broken(self):
        with _saved() as (one, folder), _as_it_was(folder), _failing(500, OSError(errno.EIO, "it is broken")):
            said = refused(one.save)
            assert said.name == "not_saved" and "it is broken" in said.text() and "it is broken" in said.text("es")

    def test_it_is_stopped_in_the_middle(self):
        for error in (KeyboardInterrupt(), MemoryError()):
            with _saved() as (one, folder), _as_it_was(folder), _failing(500, error):
                assert caught(one.save, error=type(error)) is error

    def test_the_computer_goes_off(self):
        # then it cannot tidy up, and what it was writing is left at the side, called like the project
        order = ("import os, sys; from ogr3d_core import archive, project; from ogr3d_core.addon import Addon; "
                 "one = project.open(Addon('example_slope', '0.1.0', '.exs'), sys.argv[1]); one.do('project.set', title='B'); "
                 "archive.os.fsync = lambda _: os._exit(7); one.save()")
        with _saved() as (_, folder):
            before = (folder / "a.exs").read_bytes()
            around = {**os.environ, "PYTHONPATH": os.pathsep.join(sys.path), **dict.fromkeys(("TEMP", "TMP", "TMPDIR"), str(folder.parent))}
            assert subprocess.run([sys.executable, "-c", order, folder / "a.exs"], timeout=60, env=around).returncode == 7
            assert (folder / "a.exs").read_bytes() == before
            assert [each.name[:6] for each in folder.iterdir() if each.name != "a.exs"] == ["a.exs."]

    def test_it_is_all_in_the_disk_before_it_takes_its_place(self):
        # without that, if the light goes out the new one can have taken its place with nothing in it
        done = []
        with _saved() as (one, _):
            with (mock.patch.object(archive.os, "fsync", side_effect=lambda _: done.append("written")),
                  mock.patch.object(archive.os, "replace", side_effect=lambda *_: done.append("placed"))):
                one.save()
        assert done == ["written", "placed"]

    def test_it_is_not_allowed_in_that_folder(self):
        with _saved() as (one, folder), _as_it_was(folder), _forbidden(folder):
            for where in (folder / "a.exs", folder / "b.exs"):
                said = refused(one.save, where)
                assert said.name == "folder_forbidden" and str(folder) in said.text()
            assert one.path == folder / "a.exs"

    def test_it_is_protected(self):
        with _saved() as (one, folder), _as_it_was(folder):
            (folder / "a.exs").chmod(stat.S_IREAD)
            try:
                assert refused(one.save).name == "protected"
            finally:
                (folder / "a.exs").chmod(stat.S_IREAD | stat.S_IWRITE)

    def test_another_program_has_it(self):
        with _saved() as (one, folder):
            before = (folder / "a.exs").read_bytes()
            with open(folder / "a.exs", "rb") as other, mock.patch.object(archive, "_WAITS", (0.01, 0.01)):
                if WINDOWS:
                    with _as_it_was(folder):
                        assert refused(one.save).name == "taken"
                else:  # there the other one goes on reading what it opened
                    one.save()
                assert other.read() == before
            one.save()
            assert (folder / "a.exs").read_bytes() != before

    def test_another_program_does_not_even_let_it_be_read(self):
        if not WINDOWS:
            return  # there it cannot be done
        import _winapi
        with _saved() as (one, folder), _as_it_was(folder):
            for over in (False, True):
                other = _winapi.CreateFile(str(folder / "a.exs"), _winapi.GENERIC_READ, 0, 0, _winapi.OPEN_EXISTING, 0, 0)
                try:
                    with mock.patch.object(archive, "_WAITS", (0.01,)):
                        assert refused(one.save, over=over).name == "taken"
                    assert refused(project.open, PROGRAM, folder / "a.exs").name == "file_not_read"
                finally:
                    _winapi.CloseHandle(other)

    def test_it_waits_for_one_that_has_it_for_a_moment(self):
        # an antivirus, or a folder that is copied to another place as soon as it changes
        with _saved() as (one, folder):
            other = open(folder / "a.exs", "rb")
            threading.Timer(0.2, other.close).start()
            one.save()
            with project.open(PROGRAM, folder / "a.exs") as two:
                assert two.model == one.model

    def test_a_copy_has_been_lost_in_the_meantime(self):
        # the system, or somebody, has cleaned the temporary files
        for spoil in (lambda path: path.unlink(), lambda path: path.write_bytes(b"x" + TERRAIN[1:]), lambda path: path.write_bytes(b"")):
            with _saved() as (one, folder):
                spoil(one.copy_of("a.xyz"))
                with _as_it_was(folder):
                    said = refused(one.save)
                    assert said.name == "copy_lost" and said.about == ("f1",) and "«a.xyz»" in said.text()
                # and bringing it again is enough
                one.do("file.change", file="a.xyz", path=folder.parent / "a.xyz")
                one.save()
                with project.open(PROGRAM, folder / "a.exs") as two:
                    assert two.copy_of("a.xyz").read_bytes() == TERRAIN


class TestItDoesNotFail:
    def test_who_can_read_it_is_still_the_same(self):
        if WINDOWS:
            return  # there it is the folder that says it
        with _saved() as (one, folder):
            (folder / "a.exs").chmod(0o640)
            one.save()
            assert stat.S_IMODE((folder / "a.exs").stat().st_mode) == 0o640

    def test_a_link_goes_on_being_one(self):
        with _saved() as (one, folder):
            try:
                (folder / "link.exs").symlink_to(folder / "a.exs")
            except OSError:
                return  # Windows does not let everybody make them
            one.save(folder / "link.exs")
            assert (folder / "link.exs").is_symlink()
            with project.open(PROGRAM, folder / "a.exs") as two:
                assert two.model == one.model

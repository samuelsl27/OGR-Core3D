# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T27; RF-57): a project with a copy that is damaged is opened, it is said
which one it is, it is not calculated, and changing it for a good one is enough."""
from __future__ import annotations

import tempfile
import zipfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from _notices import refused
from _packed import remade
from ogr3d_core import project, review
from ogr3d_core.addon import Addon
from ogr3d_core.notices import Level

PROGRAM = Addon("example_slope", "0.1.0", ".exs")
TERRAIN = b"".join(b"%d.5 %d.0 120.0\n" % (680120 + one, 4160310 + one) for one in range(3000))
POINTS = TERRAIN[::-1]
COPY = "files/f1_a.xyz"


@contextmanager
def _good(compression: int = zipfile.ZIP_DEFLATED) -> Iterator[Path]:
    """A project with two files, packed by another program."""
    with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder, project.new(PROGRAM) as one:
        for name, inside in (("a.xyz", TERRAIN), ("b.xyz", POINTS)):
            Path(folder, name).write_bytes(inside)
            one.do("file.bring", path=Path(folder, name), unit="m")
        one.do("piece.add", name="Terreno", role="terrain", file="a.xyz")
        one.save(Path(folder, "a.exs"))
        yield remade(Path(folder, "a.exs"), lambda inside: None, compression=compression)


def _spoil(path: Path, at: int = 100) -> Path:
    """One byte of the first copy is another one, as when a disk fails."""
    with zipfile.ZipFile(path) as whole:
        at += whole.getinfo(COPY).header_offset + 30 + len(COPY)
    data = bytearray(path.read_bytes())
    data[at] ^= 0x10
    path.write_bytes(data)
    return path


class TestOpened:
    def test_it_says_which_one(self):
        for compression in (zipfile.ZIP_DEFLATED, zipfile.ZIP_STORED):
            with _good(compression) as path, project.open(PROGRAM, _spoil(path)) as one:
                assert [(said.name, said.level, said.about) for said in one.told] == [("damaged_copy", Level.STOPS, ("f1",))]
                assert one.told[0].text() == (
                    "Files «a.xyz»: Its copy is damaged, and is not the file that was brought. Bring the same file again in its place. If "
                    "you do not have it, look for an earlier copy of the project.")
                assert one.copy_of("b.xyz").read_bytes() == POINTS

    def test_every_way_of_being_damaged(self):
        ways = {"it is another one": lambda inside: inside.update({COPY: b"something else"}),
                "it is longer": lambda inside: inside.update({COPY: TERRAIN + b"x"}),
                "there is nothing in it": lambda inside: inside.update({COPY: b""}),
                "it is not there": lambda inside: inside.pop(COPY)}
        for way, change in ways.items():
            with _good() as path, project.open(PROGRAM, remade(path, change)) as one:
                assert [said.name for said in one.told] == ["damaged_copy"], way

    def test_wherever_it_is_spoilt(self):
        # a byte that is not right can make it end before, or go on after where it ended
        for at in range(0, 2500, 90):
            with _good() as path, project.open(PROGRAM, _spoil(path, at)) as one:
                assert [said.name for said in one.told] == ["damaged_copy"], at

    def test_what_says_where_it_is_can_be_spoilt_too(self):
        for before in (1, 20, 30 + len(COPY)):  # in its name, and before it
            with _good() as path, project.open(PROGRAM, _spoil(path, -before)) as one:
                assert [said.name for said in one.told] in (["damaged_copy"], []), before

    def test_it_is_not_given_to_be_read(self):
        with _good() as path, project.open(PROGRAM, _spoil(path)) as one:
            said = refused(one.copy_of, "a.xyz")
            assert (said.name, said.level) == ("damaged_copy", Level.REFUSES)


class TestPutRight:
    def test_with_the_same_file(self):
        with _good() as path, project.open(PROGRAM, _spoil(path)) as one:
            before = one.model
            assert one.is_same("a.xyz", path.parent / "a.xyz")  # so it can be looked for
            for order, data in (("file.change", {"file": "a.xyz"}), ("file.bring", {"unit": "m"})):
                with project.open(PROGRAM, path) as two:
                    said = two.do(order, path=path.parent / "a.xyz", **data)
                    assert [each.name for each in said] == ["copy_put_right"], order
                    assert two.model == before and two.undo() == () and two.copy_of("a.xyz").read_bytes() == TERRAIN
            one.do("file.bring", path=path.parent / "a.xyz", unit="m")
            one.save()
            with project.open(PROGRAM, path) as two:
                assert two.told == () and two.copy_of("a.xyz").read_bytes() == TERRAIN

    def test_with_another_one_and_undoing_it(self):
        with _good() as path, project.open(PROGRAM, _spoil(path)) as one:
            (path.parent / "new.xyz").write_bytes(TERRAIN * 2)
            one.do("file.change", file="a.xyz", path=path.parent / "new.xyz")
            assert one.copy_of("new.xyz").read_bytes() == TERRAIN * 2
            one.save()
            with project.open(PROGRAM, path) as two:
                assert two.told == () and review.impossible(two.model) == ()
            one.undo()
            assert refused(one.copy_of, "a.xyz").name == "damaged_copy"
            one.save()
            with project.open(PROGRAM, path) as two:
                assert [said.name for said in two.told] == ["damaged_copy"]

    def test_taking_it_out(self):
        with _good() as path, project.open(PROGRAM, _spoil(path)) as one:
            one.do("file.remove", file="a.xyz")
            one.save()
            with project.open(PROGRAM, path) as two:
                assert [said.name for said in two.told] == ["not_there"]  # the piece that came from it


class TestSavedAsItIs:
    def test_nothing_is_lost_and_it_goes_on_being_said(self):
        other = b"something else that somebody put there"
        for change in (lambda inside: inside.update({COPY: other}), lambda inside: inside.pop(COPY)):
            with _good() as path, project.open(PROGRAM, remade(path, change)) as one:
                one.do("project.set", title="Otra")
                one.save()
                with zipfile.ZipFile(path) as whole:
                    assert whole.testzip() is None
                    left = [whole.read(name) for name in whole.namelist() if name == COPY]
                    assert left in ([other], [])
                with project.open(PROGRAM, path) as two:
                    assert [said.name for said in two.told] == ["damaged_copy"] and two.model == one.model

    def test_what_could_be_read_of_it(self):
        with _good(zipfile.ZIP_STORED) as path, project.open(PROGRAM, _spoil(path)) as one:
            one.save()
            with zipfile.ZipFile(path) as whole:
                left = whole.read(COPY)
            assert len(left) == len(TERRAIN) and sum(a != b for a, b in zip(left, TERRAIN)) == 1

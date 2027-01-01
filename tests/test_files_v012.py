# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T20 and T21; RF-13 to RF-16, RF-28): a file that is brought to a project
is copied, and what it was is written with the copy; it is known if another one is the same;
it is changed by a newer one, and what came from it comes from the new one; and it stays
there until an order takes it out."""
from __future__ import annotations

import datetime
import hashlib
import os
import tempfile
import unittest.mock
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from _notices import refused
from ogr3d_core import archive, project, review, written
from ogr3d_core.addon import Addon
from ogr3d_core.model import File, Gone
from ogr3d_core.notices import Level

PROGRAM = Addon("example_slope", "0.1.0", ".exs")
TERRAIN = b"680120.5 4160310.0 120.0\n680870.5 4160990.0 131.5\n"


@contextmanager
def _at_work() -> Iterator[tuple[project.Project, Path]]:
    """A new project, and a folder to put files in."""
    with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder, project.new(PROGRAM) as one:
        yield one, Path(folder)


def _file(folder: Path, name: str, inside: bytes = TERRAIN) -> Path:
    folder.mkdir(exist_ok=True)
    (folder / name).write_bytes(inside)
    return folder / name


class TestBring:
    def test_what_is_kept_with_it(self):
        with _at_work() as (one, folder):
            assert one.do("file.bring", path=_file(folder, "Terreno.xyz"), unit="m", from_=(120.5, 310.0), to=(870.5, 990.0)) == ()
            assert one.model.files == (File("f1", "Terreno.xyz", "files/f1_Terreno.xyz", len(TERRAIN),
                                            hashlib.sha256(TERRAIN).hexdigest(), datetime.date.today().isoformat(), "m",
                                            (120.5, 310.0), (870.5, 990.0)),)
            assert one.copy_of("terreno.xyz").read_bytes() == TERRAIN
            # and not the folder it was in
            assert folder.name not in written.write(one.model, "example_slope", "0.1.0")

    def test_the_copy_does_not_change_with_the_file(self):
        with _at_work() as (one, folder):
            path = _file(folder, "a.xyz")
            one.do("file.bring", path=str(path), unit="m")
            path.write_bytes(b"something else")
            assert one.copy_of("a.xyz").read_bytes() == TERRAIN
            path.unlink()
            assert one.copy_of("a.xyz").read_bytes() == TERRAIN and review.impossible(one.model) == ()

    def test_the_day_can_be_said(self):
        # so that a script gives the same model another day
        with _at_work() as (one, folder):
            one.do("file.bring", path=_file(folder, "a.xyz"), unit="ft", day="2026-12-24")
            assert (one.model.files[0].day, one.model.files[0].unit) == ("2026-12-24", "ft")

    def test_what_cannot_be_brought(self):
        with _at_work() as (one, folder):
            good, before = _file(folder, "a.xyz"), one.model
            for data, name in (({"path": good}, "missing_field"), ({"unit": "m"}, "missing_field"),
                               ({"path": good, "unit": "yd"}, "not_an_option"), ({"path": folder / "b.xyz", "unit": "m"}, "no_file"),
                               ({"path": "", "unit": "m"}, "no_file"), ({"path": folder, "unit": "m"}, "no_file"),
                               ({"path": _file(folder, "nothing.xyz", b""), "unit": "m"}, "empty_file"),
                               ({"path": good, "unit": "m", "from_": (1, 2)}, "missing_field"),
                               ({"path": good, "unit": "m", "to": (1, 2)}, "missing_field"),
                               ({"path": good, "unit": "m", "from_": (1, 9), "to": (5, 2)}, "backwards"),
                               ({"path": good, "unit": "m", "from_": (1, 9, 3), "to": (5, 2)}, "not_a_point")):
                said = refused(one.do, "file.bring", **data)
                assert said.name == name and "Order «file.bring»" in said.text(), data
            assert one.model is before

    def test_it_says_what_is_wrong(self):
        with _at_work() as (one, folder):
            path = folder / "b.xyz"
            assert refused(one.do, "file.bring", path=path, unit="m").text() == (
                f"Order «file.bring», path: There is no file {path}. Look whether its name and its folder are right.")
            for error, name in ((PermissionError(13, "no"), "file_not_read"), (OSError(28, "full"), "no_room"),
                                (OSError(5, "broken"), "file_not_read")):
                with unittest.mock.patch.object(archive.hashlib, "sha256", side_effect=error):
                    assert refused(one.do, "file.bring", path=_file(folder, "a.xyz"), unit="m").name == name, error

    def test_half_a_copy_is_not_left(self):
        with _at_work() as (one, folder):
            one.do("file.bring", path=_file(folder, "a.xyz"), unit="m")
            work = one.copy_of("a.xyz").parent
            with unittest.mock.patch.object(archive.os, "replace", side_effect=OSError(28, "full")):
                assert refused(one.do, "file.bring", path=_file(folder, "b.xyz", b"other"), unit="m").name == "no_room"
            assert len(list(work.iterdir())) == 1


class TestTwice:
    def test_the_same_one_is_one_copy(self):
        with _at_work() as (one, folder):
            one.do("file.bring", path=_file(folder, "a.xyz"), unit="m")
            before = one.model
            said, = one.do("file.bring", path=_file(folder, "b.xyz"), unit="m", day="2020-01-01")
            assert (said.name, said.level) == ("already_here", Level.TELLS) and "a.xyz" in said.text()
            assert one.model is before or one.model == before
            assert one.undo() == ("file.bring",) and one.undo() == ()

    def test_the_same_one_in_another_unit_is_not_let_go_by(self):
        with _at_work() as (one, folder):
            one.do("file.bring", path=_file(folder, "a.xyz"), unit="m")
            said = refused(one.do, "file.bring", path=folder / "a.xyz", unit="ft")
            assert said.name == "already_otherwise" and "a.xyz" in said.text() and len(one.model.files) == 1

    def test_two_that_are_called_the_same(self):
        with _at_work() as (one, folder):
            one.do("file.bring", path=_file(folder / "x", "Terreno.xyz"), unit="m")
            said, = one.do("file.bring", path=_file(folder / "y", "terreno.xyz", b"another"), unit="m")
            assert said.text() == ("Files «terreno (2).xyz»: There was already another one called Terreno.xyz. "
                                   "This one is called terreno (2).xyz here.")
            one.do("file.bring", path=_file(folder / "z", "TERRENO.xyz", b"and another"), unit="m")
            assert [each.name for each in one.model.files] == ["Terreno.xyz", "terreno (2).xyz", "TERRENO (3).xyz"]
            assert [each.inside for each in one.model.files] == ["files/f1_Terreno.xyz", "files/f2_terreno-2-.xyz",
                                                                 "files/f3_TERRENO-3-.xyz"]
            assert one.copy_of("Terreno.xyz").read_bytes() == TERRAIN and one.copy_of("terreno (2).xyz").read_bytes() == b"another"

    def test_the_name_inside(self):
        for name, inside in (("Año «1».xyz", "Ano-1-.xyz"), ("斜面", "-"), ("a/../b", "a-..-b"), ("x" * 300 + ".xyz", "x" * 56 + ".xyz"),
                             (".hidden", ".hidden"), ("a.", "a"), ("a. .", "a.-"), ("x." + "y" * 300, "x." + "y" * 58)):
            assert archive.inside("f7", name) == f"files/f7_{inside}", name


class TestSame:
    def test_it_is_known_if_it_is_the_same(self):
        # RF-14
        with _at_work() as (one, folder):
            one.do("file.bring", path=_file(folder, "a.xyz"), unit="m")
            assert one.is_same("a.xyz", folder / "a.xyz") and one.is_same("A.XYZ", str(_file(folder, "other name.txt")))
            changed = bytes([TERRAIN[0] ^ 1]) + TERRAIN[1:]
            for inside in (changed, TERRAIN + b"\n", b""):
                assert not one.is_same("a.xyz", _file(folder, "b.xyz", inside)), inside
            assert refused(one.is_same, "a.xyz", folder / "c.xyz").name == "no_file"
            assert refused(one.is_same, "b.xyz", folder / "a.xyz").name == "no_such"


class TestClose:
    def test_nothing_is_left(self):
        with _at_work() as (one, folder):
            one.do("file.bring", path=_file(folder, "a.xyz"), unit="m")
            work = one.copy_of("a.xyz").parent
            assert work.is_dir() and os.listdir(folder) == ["a.xyz"]
            one.close()
            assert not work.exists() and (folder / "a.xyz").exists()
            one.close()  # twice is the same as once

    def test_without_files_there_is_no_folder(self):
        with unittest.mock.patch.object(archive.tempfile, "TemporaryDirectory", side_effect=AssertionError):
            with project.new(PROGRAM) as one:
                one.do("material.add", name="A")


class TestChange:
    def _three(self, one: project.Project, folder: Path) -> None:
        one.do("file.bring", path=_file(folder, "a.xyz"), unit="ft", from_=(1, 2), to=(3, 4))
        for name in ("Terreno", "Roca"):
            one.do("piece.add", name=name, role="layer", file="a.xyz")
        one.do("piece.add", name="Agua", role="water")

    def test_what_came_from_it_comes_from_the_new_one(self):
        with _at_work() as (one, folder):
            self._three(one, folder)
            before = one.model
            assert one.do("file.change", file="a.xyz", path=_file(folder, "b.xyz", b"newer"), day="2027-02-03") == ()
            assert one.model.pieces == before.pieces and review.impossible(one.model) == () and one.model.last == before.last
            # in the same unit, for it is read in the same way. Between which coordinates is not known until it is said
            assert one.model.files == (File("f1", "b.xyz", "files/f1_b.xyz", 5, hashlib.sha256(b"newer").hexdigest(),
                                            "2027-02-03", "ft", None, None),)
            assert one.copy_of("b.xyz").read_bytes() == b"newer"
            one.undo()
            assert one.model == before and one.copy_of("a.xyz").read_bytes() == TERRAIN
            one.redo()
            assert one.copy_of("b.xyz").read_bytes() == b"newer"

    def test_by_one_with_its_own_name(self):
        with _at_work() as (one, folder):
            self._three(one, folder)
            assert one.do("file.change", file="a.xyz", path=_file(folder, "a.xyz", b"newer"), from_=(5, 6), to=(7, 8)) == ()
            assert one.model.files[0].name == "a.xyz" and one.model.files[0].from_ == (5.0, 6.0)

    def test_by_the_same_one_it_is_not_a_step(self):
        with _at_work() as (one, folder):
            self._three(one, folder)
            before = one.model
            said, = one.do("file.change", file="a.xyz", path=folder / "a.xyz", day="2020-01-01")
            assert said.name == "already_here" and one.model == before

    def test_by_one_that_cannot_be_read(self):
        with _at_work() as (one, folder):
            self._three(one, folder)
            before = one.model
            assert refused(one.do, "file.change", file="a.xyz", path=folder / "c.xyz").name == "no_file"
            assert refused(one.do, "file.change", file="c.xyz", path=folder / "a.xyz").name == "no_such"
            assert one.model is before


class TestRemove:
    def test_one_that_nobody_uses_stays_until_it_is_taken_out(self):
        # RF-16
        with _at_work() as (one, folder):
            one.do("file.bring", path=_file(folder, "a.xyz"), unit="m")
            one.do("piece.add", name="Terreno", role="terrain", file="a.xyz")
            one.do("piece.remove", piece="Terreno")
            assert [each.name for each in one.model.files] == ["a.xyz"] and one.copy_of("a.xyz").exists()
            assert one.do("file.remove", file="a.xyz") == () and one.model.files == () and one.model.gone == ()
            one.undo()
            assert one.copy_of("a.xyz").read_bytes() == TERRAIN

    def test_one_that_is_used(self):
        with _at_work() as (one, folder):
            one.do("file.bring", path=_file(folder, "a.xyz"), unit="m")
            one.do("piece.add", name="Terreno", role="terrain", file="a.xyz")
            said, = one.do("file.remove", file="a.xyz")
            assert said.text().startswith("Files «a.xyz»: It was being used, and now it is missing in: Pieces «Terreno», file.")
            assert one.model.gone == (Gone("f1", "a.xyz"),)
            one.do("file.bring", path=folder / "a.xyz", unit="m")  # and it is another one
            assert one.model.files[0].id == "f2" and [each.name for each in review.impossible(one.model)] == ["not_there"]

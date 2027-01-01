# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T23; RF-1 to RF-5, RF-12, RF-59): a project goes in a single file, which
anything that opens a ZIP can open, and comes back with the same model and the same copies."""
from __future__ import annotations

import os
import random
import subprocess
import tempfile
import zipfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from _models import small
from _notices import caught, refused
from ogr3d_core import project, written
from ogr3d_core.addon import Addon

PROGRAM = Addon("example_slope", "0.1.0", ".exs")
OTHER = Addon("example_rocks", "2.0.0", ".exr")
TERRAIN = b"".join(b"%d.5 %d.0 120.0\n" % (680120 + one, 4160310 + one) for one in range(9000))
NOISE = random.Random(1).randbytes(200_000)  # as a file that is already compressed


@contextmanager
def _folder() -> Iterator[Path]:
    with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder:
        yield Path(folder)


def _fill(one: project.Project, folder: Path) -> project.Project:
    """Something of everything, and two files."""
    for name, inside in (("Terreno.xyz", TERRAIN), ("nube de puntos.laz", NOISE)):
        (folder / name).write_bytes(inside)
        one.do("file.bring", path=folder / name, unit="m", from_=(680120.5, 4160310.0), to=(689120.5, 4169310.0), day="2027-01-01")
    one.do("project.set", title="Ladera norte", comments="Una línea\ny otra")
    one.do("material.add", name="Arcilla", unit_weight=19.1)
    one.do("material.add", name="Arena", unit_weight=0.1 + 0.2, saturated_unit_weight=20.5)
    one.do("piece.add", name="Terreno", role="terrain", file="Terreno.xyz")
    one.do("piece.add", name="Suelo", role="layer", material="Arcilla")
    return one


class TestThereAndBack:
    def test_the_same_model_and_the_same_copies(self):
        with _folder() as folder:
            with _fill(project.new(PROGRAM), folder) as one:
                assert one.path is None and one.save(folder / "a.exs") == () and one.path == folder / "a.exs"
                before = one.model
            with project.open(PROGRAM, str(folder / "a.exs")) as two:
                assert two.model == before and two.told == () and two.path == folder / "a.exs"
                assert two.copy_of("Terreno.xyz").read_bytes() == TERRAIN
                assert two.copy_of("nube de puntos.laz").read_bytes() == NOISE
                assert two.undo() == ()  # the steps are not kept in it
                two.do("piece.add", name="Agua", role="water")
                two.save()
            with project.open(PROGRAM, folder / "a.exs") as three:
                assert [piece.id for piece in three.model.pieces] == ["p1", "p2", "p3"]

    def test_one_with_nothing_and_one_that_is_not_finished(self):
        with _folder() as folder:
            for number, orders in enumerate(((), (("piece.add", {"name": "Suelo", "role": "layer"}),))):
                with project.new(PROGRAM) as one:
                    for name, data in orders:
                        one.do(name, **data)
                    one.save(folder / f"{number}.exs")
                    with project.open(PROGRAM, folder / f"{number}.exs") as two:
                        assert two.model == one.model and two.told == ()

    def test_what_is_in_the_file(self):
        with _folder() as folder, _fill(project.new(PROGRAM), folder) as one:
            one.save(folder / "a.exs")
            with zipfile.ZipFile(folder / "a.exs") as whole:
                assert whole.testzip() is None
                assert whole.namelist() == ["model.json", "files/f1_Terreno.xyz", "files/f2_nube-de-puntos.laz"]
                assert whole.read("model.json").decode("utf-8") == written.write(one.model, "example_slope", "0.1.0")
                # what is already compressed is not compressed again
                assert [each.compress_type for each in whole.infolist()] == [zipfile.ZIP_DEFLATED, zipfile.ZIP_DEFLATED, zipfile.ZIP_STORED]
            assert (folder / "a.exs").stat().st_size < len(NOISE) + len(TERRAIN) // 2

    def test_twice_the_same_file_byte_by_byte(self):
        with _folder() as folder, _fill(project.new(PROGRAM), folder) as one:
            one.save(folder / "a.exs")
            os.utime(one.copy_of("Terreno.xyz"), (1e9, 1e9))  # and another day
            one.save(folder / "b.exs")
            with project.open(PROGRAM, folder / "b.exs") as two:
                two.save(folder / "c.exs")
            first = (folder / "a.exs").read_bytes()
            assert first == (folder / "b.exs").read_bytes() == (folder / "c.exs").read_bytes()

    def test_something_else_opens_it(self):
        # the tar that Windows has opens ZIP files, and is not made with the same code
        windows = os.environ.get("SYSTEMROOT")
        order = [rf"{windows}\System32\tar.exe", "-xf", "a.exs", "-C", "out"] if windows else ["unzip", "-q", "a.exs", "-d", "out"]
        with _folder() as folder, _fill(project.new(PROGRAM), folder) as one:
            one.save(folder / "a.exs")
            (folder / "out").mkdir()
            subprocess.run(order, cwd=folder, check=True, capture_output=True, timeout=60)
            assert (folder / "out/files/f1_Terreno.xyz").read_bytes() == TERRAIN
            assert (folder / "out/files/f2_nube-de-puntos.laz").read_bytes() == NOISE
            assert written.read((folder / "out/model.json").read_bytes()).model == one.model


class TestWhileItIsOpen:
    def test_it_can_be_undone_after_saving(self):
        with _folder() as folder, _fill(project.new(PROGRAM), folder) as one:
            before = one.model
            one.do("file.remove", file="Terreno.xyz")
            one.save(folder / "a.exs")
            assert one.undo() == ("file.remove",) and one.model == before
            one.save()  # and the copy that had been taken out is there again
            with project.open(PROGRAM, folder / "a.exs") as two:
                assert two.model == before and two.copy_of("Terreno.xyz").read_bytes() == TERRAIN

    def test_its_folder_goes_away_when_it_is_closed(self):
        with _folder() as folder:
            with _fill(project.new(PROGRAM), folder) as one:
                one.save(folder / "a.exs")
            with project.open(PROGRAM, folder / "a.exs") as two:
                work = two.copy_of("Terreno.xyz").parent
                assert sorted(each.name for each in work.iterdir()) == sorted(each.sha256 for each in two.model.files)
            assert not work.exists() and sorted(each.name for each in folder.iterdir()) == ["Terreno.xyz", "a.exs", "nube de puntos.laz"]

    def test_it_is_not_saved_in_the_middle_of_a_step(self):
        with _folder() as folder, project.new(PROGRAM) as one:
            with one.step():
                one.do("project.set", title="A")
                assert "in the middle" in str(caught(one.save, folder / "a.exs", error=RuntimeError))
            assert list(folder.iterdir()) == []


class TestWhere:
    def test_a_new_one_has_the_extension_of_its_program(self):
        with _folder() as folder, project.new(PROGRAM) as one:
            for given, kept in (("a", "a.exs"), ("b.exs", "b.exs"), ("c.EXS", "c.EXS"), ("d.v2", "d.v2.exs"), ("e.exr", "e.exr.exs")):
                with project.new(PROGRAM) as one:
                    one.save(folder / given)
                    assert one.path == folder / kept and one.path.is_file(), given

    def test_that_of_another_program_stays_in_its_file(self):
        with _folder() as folder:
            with project.new(OTHER) as one:
                one.do("piece.add", name="Ladera", role="terrain")
                one.save(folder / "a")
            with project.open(PROGRAM, folder / "a.exr") as two:
                two.do("piece.add", name="Suelo", role="layer")
                two.save()
                assert two.path == folder / "a.exr"
                two.save(folder / "b")  # it goes on having the one that it had
                assert two.path == folder / "b.exr"
            assert sorted(each.name for each in folder.iterdir()) == ["a.exr", "b.exr"]
            with project.open(OTHER, folder / "a.exr") as three:
                assert [piece.name for piece in three.model.pieces] == ["Ladera", "Suelo"]

    def test_what_another_program_left_is_said_and_kept(self):
        with _folder() as folder:
            one = project.Project(PROGRAM, small()._replace(files=(), pieces=small().pieces[1:]))
            one.save(folder / "a.exs")
            with project.open(PROGRAM, folder / "a.exs") as two:
                assert [said.name for said in two.told] == ["other_groups"]  # one that it does not ask for
            with project.open(OTHER, folder / "a.exs") as three:
                assert [said.name for said in three.told] == ["other_programs", "other_groups"]
                three.do("project.set", title="Otra")
                three.save()
            with project.open(PROGRAM, folder / "a.exs") as four:
                assert (four.model.programs, four.model.groups) == (one.model.programs, one.model.groups)

    def test_a_place_where_it_cannot_go(self):
        with _folder() as folder, project.new(PROGRAM) as one:
            (folder / "b.exs").mkdir()
            for where, name in ((None, "no_place"), (folder / "none" / "a.exs", "no_folder"), (f"{folder}{os.sep}", "is_a_folder"),
                                (folder / "b.exs", "is_a_folder"), ("", "no_place")):
                assert refused(one.save, *([] if where is None else [where])).name == name, where
            assert one.path is None and [each.name for each in folder.iterdir()] == ["b.exs"]
            assert refused(one.save, folder / "none" / "a.exs").text() == (
                f"There is no folder {folder / 'none'}. Make it first, or choose another one.")

    def test_where_it_is_does_not_change_with_the_folder_of_the_moment(self):
        with _folder() as folder, project.new(PROGRAM) as one:
            here = os.getcwd()
            try:
                os.chdir(folder)
                one.save("a.exs")
            finally:
                os.chdir(here)
            assert one.path.is_absolute() and one.save() == () and os.path.samefile(one.path, folder / "a.exs")


class TestOpen:
    def test_one_that_is_not_there(self):
        with _folder() as folder:
            assert refused(project.open, PROGRAM, folder / "a.exs").name == "no_file"
            assert refused(project.open, PROGRAM, folder).name == "no_file"

    def test_it_says_which_project_and_which_line(self):
        with _folder() as folder:
            with project.new(PROGRAM) as one:
                one.save(folder / "a.exs")
            with zipfile.ZipFile(folder / "b.exs", "w") as whole:
                whole.writestr("model.json", '{\n "format": 1,\n "saved_by": oh\n}')
            said = refused(project.open, PROGRAM, folder / "b.exs")
            assert said.name == "not_well_written" and said.text().startswith(f"Project «{folder / 'b.exs'}», line 3: ")
            assert said.text("es").startswith(f"Proyecto «{folder / 'b.exs'}», línea 3: ")

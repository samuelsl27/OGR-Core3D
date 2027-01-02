# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T36; RF-43, RF-62): a script gives the same model another day and in
another folder. It finds each file by what it has inside and then by its name, in a folder
or in a project, and says if one of them, or the project it starts from, is not the same."""
from __future__ import annotations

import contextlib
import datetime
import io
import os
import runpy
import subprocess
import sys
import tempfile
import unittest.mock
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path

from _notices import caught, refused
from _programs import ANCHORS
from ogr3d_core import archive, orders, project
from ogr3d_core.model import Model
from ogr3d_core.notices import Level, Notice, Refused

ROOT = Path(__file__).resolve().parents[1]
TERRAIN, OTHER = b"680120.5 4160310.0 120.0\n", b"680120.5 4160310.0 121.0\n"
HEAD = (680200.0, 4160500.0, 90.0)


@contextmanager
def _folder() -> Iterator[Path]:
    with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder:
        yield Path(folder)


def _put(folder: Path, name: str, inside: bytes = TERRAIN) -> Path:
    folder.mkdir(exist_ok=True)
    (folder / name).write_bytes(inside)
    return folder / name


def _work(one: project.Project, file: Path) -> None:
    """Something of everything."""
    one.do("project.set", title="Ladera norte")
    one.do("file.bring", path=file, unit="m")
    with one.step():
        one.do("material.add", name="Arcilla", unit_weight=19)
        one.do("material.example_strength", material="Arcilla", cohesion=12)
    one.do("piece.add", name="Terreno", role="layer", material="Arcilla", file=file.name)
    one.do("example_anchors.anchor.add", name="A1", head=HEAD, where={"pieces": ["Terreno"], "facing": "up"}, length=2)
    one.do("notice.accept", notice="example_anchors.loose")


def _run(script: str, folder: Path) -> tuple[Model, str]:
    """The model that a script leaves, kept in ``folder`` and run there, and what it says.
    Its own script has the same orders."""
    path = folder / "again.py"
    path.write_text(script, encoding="utf-8")
    with contextlib.redirect_stderr(io.StringIO()) as said:
        left = runpy.run_path(str(path))
    assert left["one"].script().split("as one:\n")[1] == script.split("as one:\n")[1]
    return left["one"].model, said.getvalue()


@contextmanager
def _made(name: str = "a.xyz") -> Iterator[tuple[Path, Model, str]]:
    """A folder with a file, and a project made with it: its model and its script."""
    with _folder() as folder, project.new(ANCHORS, seen_in="imperial_psf", author="Ana", company="Estudio") as one:
        _work(one, _put(folder / "first", name))
        yield folder, one.model, one.script()


class TestAgain:
    def test_another_day_and_in_another_folder(self):
        with _made() as (folder, model, script):
            _put(folder / "second", "a.xyz")
            with unittest.mock.patch.object(orders, "_today", return_value="2031-05-06"):
                again, said = _run(script, folder / "second")
            assert again == model and model.files[0].day == datetime.date.today().isoformat()
            assert "a.xyz" not in said and "It is seen in ft" in said  # what each order says is said again
            # and it is saved there
            with project.open(ANCHORS, folder / "second" / "project.exa") as one:
                assert one.model == model and one.copy_of("a.xyz").read_bytes() == TERRAIN

    def test_what_there_is_where_it_is_saved_is_not_lost(self):
        with _made() as (folder, _, script):
            _put(folder / "first", "project.exa", b"of somebody")
            assert caught(_run, script, folder / "first").notice.name == "not_its_own"
            assert (folder / "first" / "project.exa").read_bytes() == b"of somebody"

    def test_from_a_project_that_was_opened(self):
        with _made() as (folder, _, _):
            with project.new(ANCHORS) as one:
                _work(one, folder / "first" / "a.xyz")
                one.save(folder / "p")
            with project.open(ANCHORS, folder / "p.exa") as one:
                one.do("material.set", material="Arcilla", name="Limo")
                one.do("example_anchors.anchor.set", anchor="A1", length=9)
                script, model = one.script(), one.model
                again, said = _run(script, folder)
                assert again == model and said == "" and (folder / "p (2).exa").exists()
                # now it is saved on top of the one it started from
                one.save()
            (folder / "p (2).exa").unlink()
            with contextlib.suppress(Refused):  # Arcilla is not there any more
                again, said = None, ""
                again, said = _run(script, folder)
            assert again is None

    def test_from_another_project(self):
        with _folder() as folder:
            for title in ("A", "B"):
                with project.new(ANCHORS) as one:
                    one.do("project.set", title=title)
                    one.save(folder / title)
            with project.open(ANCHORS, folder / "A.exa") as one:
                one.do("material.add", name="Roca")
                script = one.script()
            os.replace(folder / "B.exa", folder / "A.exa")
            again, said = _run(script, folder)
            assert again.project.title == "B" and [each.name for each in again.materials] == ["Roca"]
            assert said.startswith("It is not the project that it started from")

    def test_the_orders_are_undone_as_then(self):
        with _made() as (folder, _, script):
            with project.new(ANCHORS, look_in=folder / "first") as one:
                inside = script.split("as one:\n")[1].rsplit("    one.save", 1)[0]
                exec("if True:\n" + inside, {"one": one})
                assert one.undo() == ("notice.accept",) and one.undo() and one.undo()
                assert one.undo() == ("material.add", "material.example_strength")

    def test_run_as_a_program(self):
        # what it says can have letters that the console does not know
        with _made("斜面.xyz") as (folder, model, script):
            _put(folder / "second", "b.xyz")
            path = folder / "second" / "again.py"
            path.write_text(script, encoding="utf-8")
            paths = os.pathsep.join(str(ROOT / one) for one in ("core", "engine/python", "tests"))
            done = subprocess.run([sys.executable, str(path)], cwd=ROOT, capture_output=True, timeout=120,
                                  env={**os.environ, "PYTHONPATH": paths, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"})
            assert done.returncode == 0 and done.stdout == b"" and b"b.xyz" in done.stderr, done.stderr
            with project.open(ANCHORS, folder / "second" / "project.exa") as one:
                assert one.model == model


class TestFiles:
    """Where a file is found, and what is said of it."""

    def _again(self, place: object, inside: bytes = TERRAIN, name: str = "a.xyz", **more: object) -> tuple[Model, bytes, list[Notice]]:
        copy = archive._read(io.BytesIO(inside))
        told = []
        with project.new(ANCHORS, look_in=place, tell=told.append) as one:
            gave = one.do("file.bring", path=name, unit="m", day="2027-01-01", bytes=copy.bytes, sha256=copy.sha256, **more)
            assert told[1:] == list(gave)
            return one.model, one.copy_of(Path(name).name).read_bytes(), told[1:]

    def test_by_what_is_inside_although_its_name_has_changed(self):
        with _folder() as folder:
            good, _, _ = self._again([_put(folder / "x", "a.xyz").parent])
            _put(folder / "y", "a.xyz", OTHER)  # of the same size
            _put(folder / "y", "moved.xyz")
            model, inside, (said,) = self._again(folder / "y")
            assert model == good and inside == TERRAIN
            assert said.level is Level.TELLS and said.text() == (
                "Files «a.xyz»: It has been found with another name: moved.xyz. It is the same file, and here it keeps its name.")

    def test_by_its_name_if_it_is_not_the_same(self):
        with _folder() as folder:
            _put(folder, "a.xyz", OTHER)
            model, inside, (said,) = self._again(folder)
            assert inside == OTHER and model.files[0].name == "a.xyz" and model.files[0].bytes == len(OTHER)
            assert said.level is Level.WARNS and said.text() == (
                "Files «a.xyz»: It is not the file that was brought then: it has the same name, and something else inside. "
                "Look whether it is the one that you want.")

    def test_in_a_project(self):
        with _folder() as folder:
            with project.new(ANCHORS) as one:
                one.do("file.bring", path=_put(folder / "x", "z.xyz"), unit="ft")
                one.do("file.bring", path=_put(folder / "x", "a.xyz", OTHER), unit="ft")
                one.save(folder / "p")
            model, inside, said = self._again(folder / "p.exa")
            assert inside == TERRAIN and model.files[0].name == "a.xyz" and model.files[0].unit == "m"
            assert [each.name for each in said] == ["found_as"] and "z.xyz" in said[0].text()
            _, inside, said = self._again(folder / "p.exa", b"none of them")
            assert inside == OTHER and [each.name for each in said] == ["not_that_file"]

    def test_a_damaged_copy_is_not_taken(self):
        with _folder() as folder:
            with project.new(ANCHORS) as one:
                one.do("file.bring", path=_put(folder / "x", "a.xyz"), unit="m")
                one.save(folder / "p")
            whole = (folder / "p.exa").read_bytes()
            assert whole.count(TERRAIN) == 1
            (folder / "p.exa").write_bytes(whole.replace(TERRAIN, OTHER))
            assert caught(self._again, folder / "p.exa").notice.name == "not_found"
            _, inside, said = self._again([folder / "p.exa", folder / "x"])
            assert inside == TERRAIN and said == []

    def test_what_is_inside_goes_before_the_order_of_the_places(self):
        with _folder() as folder:
            _put(folder / "x", "a.xyz", OTHER), _put(folder / "y", "b.xyz")
            _, inside, said = self._again([folder / "x", str(folder / "y")])
            assert inside == TERRAIN and [each.name for each in said] == ["found_as"]

    def test_two_that_were_called_the_same(self):
        with _folder() as folder:
            with project.new(ANCHORS) as one:
                for where, inside in (("x", TERRAIN), ("y", OTHER)):
                    one.do("file.bring", path=_put(folder / where, "a.xyz", inside), unit="m", day="2027-01-01")
                with project.new(ANCHORS, look_in=(folder / "x", folder / "y")) as two:
                    for step in one._done:
                        for said in step.orders:
                            two.do(said.order, **said.data)
                    assert two.model == one.model and [each.name for each in two.model.files] == ["a.xyz", "a (2).xyz"]

    def test_the_folder_that_is_said_with_it(self):
        # somebody has changed the script
        with _folder() as folder:
            _put(folder / "x", "a.xyz"), _put(folder / "y", "a.xyz", OTHER)
            _, inside, said = self._again(folder / "y", name=str(folder / "x" / "a.xyz"))
            assert inside == TERRAIN and said == []
            _, inside, said = self._again((), name=str(folder / "y" / "a.xyz"))
            assert inside == OTHER and [each.name for each in said] == ["not_that_file"]

    def test_it_is_not_anywhere(self):
        with _folder() as folder:
            _put(folder / "x", "b.xyz", OTHER)
            said = caught(self._again, folder / "x").notice
            assert said.name == "not_found" and said.text() == (
                f"Order «file.bring», path: a.xyz has not been found. It has been looked for in: {folder / 'x'}.")

    def test_a_place_that_is_not_there(self):
        with _folder() as folder:
            for make in (lambda: project.new(ANCHORS, look_in=folder / "x"), lambda: project.new(ANCHORS, look_in=[folder, str(folder / "x")])):
                said = refused(make)
                assert said.name == "no_such_place" and str(folder / "x") in said.text()
            # and one that is a file, and not a project
            assert caught(self._again, _put(folder, "b.xyz", OTHER)).notice.name == "not_a_model"

    def test_half_of_what_is_needed(self):
        with _folder() as folder, project.new(ANCHORS) as one:
            path = _put(folder, "a.xyz")
            for half in ({"bytes": 3}, {"sha256": "0" * 64}):
                assert refused(one.do, "file.bring", path=path, unit="m", **half).name == "missing_field"

    def test_a_file_that_is_changed(self):
        with _folder() as folder:
            with project.new(ANCHORS) as one:
                one.do("file.bring", path=_put(folder / "x", "a.xyz"), unit="m")
                one.do("file.change", file="a.xyz", path=_put(folder / "x", "b.xyz", OTHER))
                script, model = one.script(), one.model
            _put(folder / "y", "c.xyz"), _put(folder / "y", "d.xyz", OTHER)
            again, said = _run(script, folder / "y")
            assert again == model and said.count("It has been found with another name") == 2

    def test_nothing_is_left(self):
        with _folder() as folder:
            with project.new(ANCHORS) as one:
                one.do("file.bring", path=_put(folder / "x", "a.xyz"), unit="m")
                one.save(folder / "p")
            work = folder / "work"
            work.mkdir()
            with unittest.mock.patch.object(tempfile, "tempdir", str(work)):
                self._again(folder / "p.exa")
                caught(self._again, folder / "p.exa", b"another", "b.xyz")
            assert list(work.iterdir()) == []


class TestTell:
    def test_each_notice_as_it_comes(self):
        told: list[Notice] = []
        tell: Callable[[Notice], None] = told.append
        with _folder() as folder:
            with project.new(ANCHORS, tell=tell) as one:
                assert told == list(one.told) and len(told) == 1
                one.do("material.add", name="Arcilla")
                one.do("piece.add", name="Suelo", role="layer", material="Arcilla")
                one.do("material.remove", material="Arcilla")
                assert [each.name for each in told[1:]] == ["left_without"]
                one.save(folder / "p")
            told.clear()
            with project.open(ANCHORS, folder / "p.exa", tell=tell) as one:
                assert told == list(one.told) and told

    def test_why_it_stops_in_the_language_of_the_script(self):
        # Python says it too, in English, with the line of the script
        told: list[Notice] = []
        with _folder() as folder:
            with project.new(ANCHORS, tell=told.append) as one:
                for stops in (lambda: one.do("material.remove", material="A"), lambda: one.do("not.there"), one.save):
                    said = refused(stops)
                    assert told[-1] == said
                assert len(told) == 4
                with contextlib.suppress(Refused), one.step(), one.step():
                    one.do("material.remove", material="A")
                assert len(told) == 5
            for make in (lambda: project.open(ANCHORS, folder / "p.exa", tell=told.append),
                         lambda: project.new(ANCHORS, seen_in="yards", tell=told.append),
                         lambda: project.new(ANCHORS, look_in=folder / "x", tell=told.append)):
                said = refused(make)
                assert told[-1] == said
            with project.new(ANCHORS) as one:
                one.do("file.bring", path=_put(folder / "x", "a.xyz"), unit="m")
                script = one.script("es")
            (folder / "again.py").write_text(script, encoding="utf-8")
            with contextlib.redirect_stderr(io.StringIO()) as said:
                caught(runpy.run_path, str(folder / "again.py"))
            assert f"No se ha encontrado a.xyz. Se ha buscado en: {folder}." in said.getvalue()

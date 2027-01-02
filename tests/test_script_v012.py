# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T35; RF-42, RF-62): what was done in a project is given as a program in
Python, with all the orders that still stand, and with what they took from outside."""
from __future__ import annotations

import ast
import datetime
import hashlib
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path

from _notices import caught
from _programs import ANCHORS, PLAIN
from ogr3d_core import orders, project
from ogr3d_core.addon import Addon

TERRAIN = b"680120.5 4160310.0 120.0\n"
SHA256 = hashlib.sha256(TERRAIN).hexdigest()

WHOLE = f'''\
# Lo que se hizo en un proyecto, orden por orden, para repetirlo. Escrito con example_anchors 0.1.0.
# Los números van en m, kN, kPa, s, t, kJ y grados, y la compresión es positiva, se vea en las
# unidades que se vea.
import sys
from pathlib import Path

from ogr3d_core import project
from _programs import ANCHORS as PROGRAM

HERE = Path(__file__).parent
# Dónde se buscan sus archivos: en carpetas o en proyectos que los lleven. Primero por lo que tienen
# dentro, y después por su nombre. Para traer otro archivo, cambia su «path» y quita «bytes» y
# «sha256».
LOOK_IN = [HERE]
# Dónde se guarda. Si ya hay un archivo ahí, no se pisa.
SAVE_AS = HERE / "proyecto.exa"


def say(notice):
    print(notice.text("es"), file=sys.stderr)


with project.new(
    PROGRAM,
    seen_in="imperial_psf",
    author="Ana",
    company="Estudio Sur",
    look_in=LOOK_IN,
    tell=say,
) as one:
    one.do(
        "file.bring",
        path="terreno.xyz",
        unit="m",
        day="2027-01-01",
        bytes={len(TERRAIN)},
        sha256="{SHA256}",
    )
    one.do("material.add", name="Arcilla", unit_weight=19)
    with one.step():
        one.do("material.example_strength", material="Arcilla", cohesion=12.5, friction_angle=None)
        one.do("piece.add", name="Terreno", role="layer", material="Arcilla", file="terreno.xyz")
    one.do(
        "example_anchors.anchor.add",
        name="A1",
        head=[680200, 4160500.25, 90],
        where={{"pieces": ["Terreno"], "dip": [60, 90], "dip_direction": [350, 10], "facing": "up"}},
        length=12,
    )
    one.save(SAVE_AS)
'''


@contextmanager
def _folder() -> Iterator[Path]:
    with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder:
        yield Path(folder)


def _done(script: str) -> list[tuple[str, dict]]:
    """The orders that a script gives, read from it without running it."""
    found = []
    for node in ast.walk(ast.parse(script)):
        if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "do":
            found.append((node.lineno, node.args[0].value, {one.arg: ast.literal_eval(one.value) for one in node.keywords}))
    return [(name, data) for _, name, data in sorted(found, key=lambda one: one[0])]


class TestScript:
    def test_all_of_it(self):
        with _folder() as folder, project.new(ANCHORS, seen_in="imperial_psf", author="Ana", company="Estudio Sur") as one:
            (folder / "terreno.xyz").write_bytes(TERRAIN)
            one.do("file.bring", path=folder / "terreno.xyz", unit="m", day="2027-01-01")
            one.do("material.add", name="Arcilla", unit_weight=19)
            with one.step():
                one.do("material.example_strength", material="arcilla", cohesion=12.5, friction_angle=None)
                one.do("piece.add", name="Terreno", role="layer", material="Arcilla", file="terreno.xyz")
            one.do("example_anchors.anchor.add", name="A1", head=(680200, 4160500.25, 90), length=12,
                   where={"pieces": ["Terreno"], "dip": (60, 90), "dip_direction": (350, 10), "facing": "up"})
            assert one.script("es") == WHOLE
            assert one.script().startswith("# What was done in a project, order by order, to do it again.")
            assert 'notice.text("en")' in one.script() and 'HERE / "project.exa"' in one.script()
            assert _done(one.script()) == _done(WHOLE)

    def test_the_orders_that_stand_and_no_others(self):
        # also if there are more than 200
        with project.new(PLAIN) as one:
            for number in range(300):
                one.do("material.add", name=f"M{number}")
            one.do("project.set", title="one that is undone")
            for _ in range(11):
                one.undo()
            one.redo()
            one.do("material.set", material="M3")  # it changes nothing
            assert [data["name"] for _, data in _done(one.script())] == [f"M{number}" for number in range(291)]
            assert one.undo() and one.redo()

    def test_where_it_starts(self):
        with _folder() as folder:
            with project.new(ANCHORS) as one:
                one.do("material.add", name="Arcilla")
                one.save(folder / "norte")
            stamps = []
            for turn in range(2):
                with project.open(ANCHORS, folder / "norte.exa") as one:
                    script = one.script("es")
                    assert _done(script) == [] and 'START = HERE / "norte.exa"' in script and "# El proyecto del que se parte." in script
                    opened = next(node for node in ast.walk(ast.parse(script)) if getattr(getattr(node, "func", None), "attr", "") == "open")
                    stamps.append({each.arg: each.value for each in opened.keywords}["stamp"].value)
                    one.do("material.add", name="Roca")
                    one.save(folder / f"sur{turn}")
                    assert _done(one.script()) == [("material.add", {"name": "Roca"})]
                    # it says where it started from, and is not saved on top of any of them
                    assert 'START = HERE / "norte.exa"' in one.script() and 'SAVE_AS = HERE / "sur%d (2).exa"' % turn in one.script()
                    one.undo()
            assert stamps[0] == stamps[1] and len(stamps[0]) == 64
            with project.open(ANCHORS, folder / "sur1.exa") as one:
                assert stamps[0] not in one.script()

    def test_no_folder_is_said(self):
        with _folder() as folder, project.new(ANCHORS) as one:
            for name in ("a.xyz", "b.xyz"):
                (folder / name).write_bytes(name.encode())
            one.do("file.bring", path=folder / "a.xyz", unit="m")
            one.do("file.change", file="a.xyz", path=str(folder / "b.xyz"), day="2027-02-03")
            one.save(folder / "p.exa")
            assert folder.name not in one.script() and _done(one.script())[1] == ("file.change", {
                "file": "a.xyz", "path": "b.xyz", "day": "2027-02-03", "bytes": 5, "sha256": hashlib.sha256(b"b.xyz").hexdigest()})

    def test_what_somebody_writes_is_never_run(self):
        # a project can come from anywhere
        hard = ['"', "'''\"\"\"", "\\", 'x")\nimport os  # {0} %s', "a\r\nb\tc", "\u202e gnp.exe", "Ñandú 斜面 😀", "{name}", "\\N{DIGIT ONE}", "# x"]
        with project.new(ANCHORS, author='"); import os #', company="\\") as one:
            shape = ast.dump(ast.parse(one.script()))
            for text in hard:
                one.do("project.set", comments=text)
            names = [text for text in hard if text.isprintable()]
            for name in names:
                one.do("material.add", name=name)
            script = one.script()
            assert _done(script) == [("project.set", {"comments": text}) for text in hard] + [("material.add", {"name": name}) for name in names]
            assert all(letter.isprintable() or letter == "\n" for letter in script)
            one.undo()
            while one.undo():
                pass
            assert ast.dump(ast.parse(one.script())) == shape

    def test_the_name_of_the_project_too(self):
        # in Linux a file can be called like that
        bad = 'a"\nimport os\n"'
        with project.new(ANCHORS) as one:
            one._path = f"/home/{bad}.exa"
            one._start = one._start._replace(name=f"{bad}.exa")
            tree = ast.parse(one.script())
            assert [node.names[0].name for node in ast.walk(tree) if isinstance(node, ast.Import)] == ["sys"]
            assert f"{bad}.exa" in [node.value for node in ast.walk(tree) if isinstance(node, ast.Constant)]

    def test_in_the_middle_of_a_step(self):
        with project.new(ANCHORS) as one, one.step():
            caught(one.script, error=RuntimeError)


class TestProgram:
    def test_the_script_finds_it(self):
        for wrong in ("", "_programs.NOT_THERE", "not_there.ANCHORS", "_programs.PLAIN"):
            with project.new(replace(ANCHORS, python=wrong)) as one:
                assert "ogr3d_core.addon.Addon.python" in str(caught(one.script, error=ValueError)), wrong

    def test_what_cannot_be_written_there(self):
        for wrong in ("ANCHORS", "a b.C", "a.b;import os", "a.", ".a", "a..b", "a.class", "a.b\n", "a.é b"):
            caught(Addon, "example_rocks", "1", ".exr", python=wrong, error=ValueError)


class TestTaken:
    def test_what_an_order_took_from_outside(self):
        with _folder() as folder, project.new(ANCHORS) as one:
            (folder / "a.xyz").write_bytes(TERRAIN)
            _, said = orders.perform(one._orders["file.bring"], one.model, {"path": str(folder / "a.xyz"), "unit": "m"}, one._desk)
            assert said.data == {"path": "a.xyz", "unit": "m", "day": datetime.date.today().isoformat(), "bytes": len(TERRAIN), "sha256": SHA256}

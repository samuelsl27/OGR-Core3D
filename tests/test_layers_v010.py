# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T17 and T18; RF-24, RF-25): the core knows nothing of the
window, and the three layers name no program."""
from __future__ import annotations

from pathlib import Path

import _layers
from _trees import tree

ROOT = Path(__file__).resolve().parents[1]
QT = "PySide" + "6"


def _core(text: str) -> tuple[list, list]:
    """What is seen in the code and what is noted on loading it, of a small core."""
    with tree({"core/small/__init__.py": "", "core/small/inside/__init__.py": "",
               "core/small/inside/a.py": "import json\n" + text}) as root:
        return _layers.imports(root), _layers.loads(root / "core", "small")


class TestCore:
    def test_this_repository_as_it_is_written(self):
        found = _layers.imports(ROOT)
        assert not found, found

    def test_this_repository_as_it_loads(self):
        found = _layers.loads(ROOT / "core", "ogr3d_core", ROOT / "engine" / "python")
        assert not found, found

    def test_only_the_examples_need_the_engine_to_load(self):
        """A window has to open to say that the engine is missing. The examples are made when
        they are loaded, of kinds that the engine describes, and nothing else loads them."""
        found = _layers.loads(ROOT / "core", "ogr3d_core")
        assert found and all(one.startswith("ogr3d_core.examples") and "No module named 'ogr3d_engine'" in one for one in found), found

    def test_a_script_that_is_kept_there_is_not_run(self):
        with tree({"core/small/__init__.py": "", "core/small/made/a.py": f"import {QT}\n"}) as root:
            assert _layers.loads(root / "core", "small") == []
            assert _layers.imports(root) == [f"core/small/made/a.py:1: it uses {QT}"]

    def test_a_good_one(self):
        assert _core("from . import __name__\nimport small.inside\n") == ([], [])

    def test_qt_or_the_window_written_in_the_code(self):
        for line, name in ((f"from {QT}.QtCore import QObject", f"{QT}.QtCore"), (f"import {QT}", QT),
                           ("import ogr_ui.themes", "ogr_ui.themes"), ("from ogr3d_gui import x", "ogr3d_gui")):
            seen, noted = _core(line + "\n")
            assert seen == [f"core/small/inside/a.py:2: it uses {name}"], (line, seen)
            assert noted == [f"small.inside.a loads {name.split('.')[0]}"], (line, noted)

    def test_inside_a_function_it_is_seen(self):
        assert len(_core(f"def f():\n    import {QT}\n")[0]) == 1

    def test_loaded_by_stealth_it_is_noted(self):
        text = "import importlib\ntry:\n    importlib.import_module('PySide' + '6.QtGui')\nexcept ImportError:\n    pass\n"
        assert _core(text) == ([], [f"small.inside.a loads {QT}"])

    def test_the_engine_does_not_know_the_core(self):
        with tree({"engine/python/e/__init__.py": "import ogr3d_core\n"}) as root:
            assert _layers.imports(root) == ["engine/python/e/__init__.py:1: it uses ogr3d_core"]


class TestNames:
    def test_this_repository(self):
        found = _layers.programs(ROOT)
        assert not found, found

    def test_the_four_in_all_their_forms(self):
        forms = ["Slip3D", "slip_3D", "OGR-Slip-3D", "ogr_slip3d", "OGR Slip", "MySlip3DWindow", "FEM3D", "fem 3D", "OgrFem",
                 "OGR Move", "OGR-Move3D", "Move3D", "move-3D", "MoveBlock", "MOVE_BLOCK", "OGR Move Block", "moveblock3D"]
        for folder in ("engine", "core", "gui"):
            with tree({f"{folder}/a.rs": "".join(f"x\n// as in {form}.\n" for form in forms)}) as root:
                found = _layers.programs(root)
            assert [line.split(": ")[0] for line in found] == [f"{folder}/a.rs:{2 * n + 2}" for n in range(len(forms))], found

    def test_the_name_of_a_file_too(self):
        with tree({"gui/ogr_slip3d/a.py": ""}) as root:
            assert len(_layers.programs(root)) == 1

    def test_what_is_not_one_of_them(self):
        text = ("move the point, moved, move(x), movement, remove 3D views, a block to move, slip surface, OGR FEM2D, "
                "OGR Slip2D, ogr_slip2d, OGR-Core3D, FEM, slip 3 days")
        with tree({"core/a.py": text, "docs/a.md": "Slip3D", "README.md": "FEM3D"}) as root:
            assert _layers.programs(root) == []

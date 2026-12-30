# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T1): the packages under test are those of this folder,
on the one Python version the project supports."""
from __future__ import annotations

import sys
from pathlib import Path

import ogr3d_core
import ogr3d_gui

ROOT = Path(__file__).resolve().parents[1]


class TestPackages:
    def test_python_is_the_supported_one(self):
        assert sys.version_info[:2] == (3, 14), sys.version

    def test_they_are_the_ones_of_this_folder(self):
        for package, folder in ((ogr3d_core, "core"), (ogr3d_gui, "gui")):
            where = Path(package.__file__).resolve()
            assert where == ROOT / folder / package.__name__ / "__init__.py", where

    def test_they_say_the_same_version(self):
        assert ogr3d_core.__version__ == ogr3d_gui.__version__

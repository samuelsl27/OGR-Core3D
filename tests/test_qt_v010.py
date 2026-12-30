# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T17; RF-30, RF-36): the code uses only the basic package of
Qt. The others are installed in the computers where it is developed."""
from __future__ import annotations

from pathlib import Path

from _trees import tree
from ogr3d_core.checks import qt

ROOT = Path(__file__).resolve().parents[1]
QT = "PySide" + "6"


class TestQt:
    def test_this_repository(self):
        found = qt.problems(ROOT)
        assert not found, found

    def test_the_basic_package_is_the_one_installed(self):
        assert {"QtCore", "QtGui", "QtWidgets", "QtTest"} <= qt.basic()
        assert not {"QtCharts", "QtWebEngineCore", "QtPdf"} & qt.basic()

    def test_what_is_in_it_passes(self):
        with tree({"a.py": f"import {QT}.QtCore\nfrom {QT} import QtGui, QtWidgets as w\n"
                           f"from {QT}.QtSvg import QSvgRenderer\nname = '{QT}.QtTest'\nfrom {QT} import __version__\n"}) as root:
            assert qt.problems(root) == []

    def test_what_is_not_is_named_however_it_is_asked_for(self):
        for line in (f"import {QT}.QtCharts", f"from {QT} import QtCore, QtCharts", f"from {QT}.QtCharts import QChart",
                     f"importlib.import_module('{QT}.QtCharts')"):
            with tree({"gui/a.py": "import importlib\n" + line + "\n"}) as root:
                found = qt.problems(root)
            assert found == ["gui/a.py:2: QtCharts is not in the basic package of Qt"], (line, found)

    def test_another_qt(self):
        for other in ("PyQt" + "6", "PySide" + "2"):
            with tree({"a.py": f"from {other}.QtCore import Qt\n"}) as root:
                assert qt.problems(root) == [f"a.py:1: {other} is not the Qt of the suite"]

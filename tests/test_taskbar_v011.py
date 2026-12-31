# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.1 (spec 001, T42; RF-37): Windows is told the name of the program and the order
that opens it, for its taskbar. What the bar shows is looked at by a person: here, what
the window says, with windows that are never shown. Elsewhere there is nothing to tell."""
from __future__ import annotations

import ctypes
import json
import os
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

from ogr3d_gui import taskbar

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = sys.platform == "win32"
NAME = "Tímido 3D"
#: A program that says the order that opens it, however it was opened.
SAYS = "import json; from ogr3d_gui import taskbar; print(json.dumps(taskbar.command()))\n"
#: The window of a program from when it would be shown until it ends, without showing it.
RUN = """
import json
from _window import PROGRAM
from ogr3d_gui import app, window
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication
from test_taskbar_v011 import said

def show(self):
    say = lambda: print(json.dumps(said(int(self.winId()))))
    say()
    QApplication.instance().aboutToQuit.connect(say)
    QTimer.singleShot(0, QApplication.instance().quit)

window.Window.show = show
app.run(PROGRAM)
"""


def said(window: int) -> list[str | None]:
    """The program, the name and the order that ``window`` says, asked to Windows."""
    with taskbar._store(window) as methods:
        get = ctypes.WINFUNCTYPE(ctypes.HRESULT, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)(methods.table[5])
        found = []
        for number in (taskbar._PROGRAM, taskbar._NAME, taskbar._ORDER):
            value = taskbar._Value()
            get(methods.this, ctypes.byref(taskbar._Key(taskbar._PROPERTIES, number)), ctypes.byref(value))
            found.append(value.text if value.kind else None)
            ctypes.WinDLL("ole32").PropVariantClear(ctypes.byref(value))
    return found


@contextmanager
def _a_window() -> Iterator[int]:
    """One of Windows itself, that nobody sees."""
    user = ctypes.WinDLL("user32")
    user.CreateWindowExW.restype = ctypes.c_void_p
    window = user.CreateWindowExW(0, "STATIC", "", 0, 0, 0, 0, 0, None, None, None, None)
    try:
        yield window
    finally:
        user.DestroyWindow(ctypes.c_void_p(window))


def _run(order: str | list[str], folder: str | None = None, **environment: str) -> list[object]:
    """What each line says of what ``order`` writes, opened in ``folder``."""
    here = os.pathsep.join(str(ROOT / one) for one in ("core", "gui", "engine/python", "tests"))
    done = subprocess.run(order, cwd=folder, env={**os.environ, "PYTHONPATH": here, **environment},
                          capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr
    return [json.loads(line) for line in done.stdout.splitlines()]


class TestTold:
    def test_what_is_told_is_what_windows_has(self):
        if WINDOWS:
            # that of the runner of the tests may be too long
            with patch.object(sys, "orig_argv", ["python", "-m", "made_up"]), _a_window() as window:
                assert said(window) == [None, None, None]
                taskbar.tell(window, "OpenGeoRock.Made Up", NAME)
                assert said(window) == ["OpenGeoRock.Made Up", NAME, taskbar.command()]
                taskbar.forget(window)
                assert said(window) == [None, None, None]

    def test_the_window_of_a_program_tells_it_and_takes_it_away_at_the_end(self):
        if WINDOWS:
            with tempfile.TemporaryDirectory(prefix="ogr3d_") as folder:
                Path(folder, "made_up.py").write_text(RUN, encoding="utf-8")
                first, last = _run([sys.executable, "made_up.py"], folder, QT_QPA_PLATFORM="windows")
            assert first[:2] == ["OpenGeoRock.Made Up", "Made Up"] and first[2].endswith("made_up.py"), first
            assert last == [None, None, None], last

    def test_an_order_that_is_too_long_is_not_told_and_the_program_opens(self):
        assert len(RUN) > 255
        if WINDOWS:
            assert _run([sys.executable, "-c", RUN], QT_QPA_PLATFORM="windows") == [[None, None, None]] * 2


class TestOrder:
    def test_it_opens_the_same_from_another_folder(self):
        with tempfile.TemporaryDirectory(prefix="ogr3d año ") as folder:
            Path(folder, "made up.py").write_text(SAYS, encoding="utf-8")
            order, = _run([sys.executable, "made up.py", "x y"], folder)
            assert Path(folder).name in order and order.endswith('made up.py" "x y"'), order
            if WINDOWS:
                assert _run(order) == [order]

    def test_a_module_is_asked_for_by_its_name(self):
        with tempfile.TemporaryDirectory(prefix="ogr3d_") as folder:
            Path(folder, "made_up.py").write_text(SAYS, encoding="utf-8")
            order, = _run([sys.executable, "-m", "made_up"], folder)
            assert order.endswith(" -m made_up"), order

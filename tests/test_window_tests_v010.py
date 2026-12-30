# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T32; RF-30, RF-32): what a program needs to test its window
leaves everything as it was, and its runner says it if a test does not."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from _trees import tree
from _window import PROGRAM
from ogr3d_gui import testing
from ogr_ui import i18n, themes
from PySide6.QtWidgets import QApplication

ROOT = Path(__file__).resolve().parents[1]
#: The runner of a made-up program that uses what is offered here.
RUNNER = f"""
import sys
from pathlib import Path
sys.path[:0] = {[str(ROOT / folder) for folder in ("core", "gui", "engine/python")]!r}
from ogr3d_core.checks import verdict
from ogr3d_gui import testing
sys.exit(verdict.cli(Path(__file__).resolve().parent, **testing.config()))
"""
TEST = """
from ogr3d_gui import testing
from ogr3d_gui.app import Program

PROGRAM = Program("Made Up", "2.0.1", (), {{}}, "Made Up")


class TestIt:
    def test_one(self):
        with testing.opened(PROGRAM) as window:
            window.use_language("es")
            window.use_theme("dark")
        {after}
"""


def _state() -> tuple:
    app = QApplication.instance() or QApplication([])
    return (i18n.current_language(), dict(i18n._DICTS["es"]), app.styleSheet(), app.palette().window().color().name(),
            app.style().objectName(), os.environ.get("OGR_SETTINGS_DIR"),
            len(app.topLevelWidgets()), app.translate("QPlatformTheme", "Cancel"))


class TestOpened:
    def test_it_leaves_everything_as_it_was(self):
        before = _state()
        with testing.opened(PROGRAM._replace(spanish={"a text": "un texto"})) as window:
            window.use_language("es")
            window.use_theme("dark")
            assert i18n.tr("a text") == "un texto" and themes.current_theme() == "dark"
            changed = _state()
        assert _state() == before
        assert all(one != other for one, other in zip(before[:4], changed[:4], strict=True))

    def test_also_when_the_test_fails(self):
        before = _state()
        try:
            with testing.opened(PROGRAM) as window:
                window.use_language("es")
                raise KeyError("on purpose")
        except KeyError:
            pass
        assert _state() == before


class TestRunner:
    def _run(self, after: str, platform: str = "") -> tuple[int, str]:
        ours = {name: value for name, value in os.environ.items() if name != "QT_QPA_PLATFORM"}
        with tree({"tests/_runner.py": RUNNER, "tests/test_a.py": TEST.format(after=after)}) as root:
            done = subprocess.run([sys.executable, str(root / "tests" / "_runner.py")], capture_output=True,
                                  encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL,
                                  env={**ours, "PYTHONIOENCODING": "utf-8",
                                       **({"QT_QPA_PLATFORM": platform} if platform else {})})
        return done.returncode, done.stdout + done.stderr

    def test_a_clean_one(self):
        code, said = self._run("")
        assert code == 0 and "Passed: 1" in said, said

    def test_it_says_what_was_left_changed(self):
        code, said = self._run('from ogr_ui import i18n; i18n.set_language("es")')
        assert code == 1 and "ogr_ui.i18n._LANG" in said, said

    def test_its_windows_are_not_seen_unless_it_is_asked(self):
        """One that is on the screen can be closed by somebody, or by Windows when it is
        busy, and the whole run ends with it, without a word."""
        name = "from PySide6.QtGui import QGuiApplication as A; assert A.platformName() == {!r}, A.platformName()"
        for platform, seen in (("", "offscreen"), ("minimal", "minimal")):
            code, said = self._run(name.format(seen), platform)
            assert code == 0, said

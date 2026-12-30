# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T37; RF-12, RF-13): the pictures of a window that GitHub makes in
Linux, to be looked at by a person. Whether it looks well is not said here."""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = [str(ROOT / folder) for folder in ("core", "gui", "engine/python", "tests")]


def _made(program: str, folder: str) -> subprocess.CompletedProcess:
    environment = {**os.environ, "PYTHONPATH": os.pathsep.join(FOLDERS), "QT_QPA_PLATFORM": "offscreen"}
    return subprocess.run([sys.executable, str(ROOT / "tools/pictures.py"), program, folder], env=environment,
                          capture_output=True, encoding="utf-8", timeout=60)


class TestPictures:
    def test_one_of_a_menu_and_one_of_about_in_each_language_and_theme(self):
        from PySide6.QtGui import QImage

        with tempfile.TemporaryDirectory(prefix="ogr3d_test_") as folder:
            done = _made("_window:PROGRAM", folder)
            assert done.returncode == 0, done.stdout + done.stderr
            made = {path.stem: QImage(str(path)) for path in Path(folder).iterdir()}
            assert sorted(made) == sorted(f"{language}-{theme}-{what}" for language in ("en", "es")
                                          for theme in ("light", "dark") for what in ("about", "menu"))
            assert all(image.width() > 300 for image in made.values())
            same = [pair for pair in combinations(sorted(made), 2) if made[pair[0]] == made[pair[1]]]
            assert not same, same

    def test_a_program_that_is_not_there(self):
        with tempfile.TemporaryDirectory(prefix="ogr3d_test_") as folder:
            done = _made("not_there:PROGRAM", folder)
            assert done.returncode != 0 and "not_there" in done.stderr and not list(Path(folder).iterdir())

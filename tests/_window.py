# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""A made-up program for the tests of the window, and to see it.

    python tests/_window.py            # open it
    python tests/_window.py broken     # the same, with an engine that is missing

It does not keep the language nor the theme that are chosen there.
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

if __name__ == "__main__":  # the runner of the tests does it for them
    sys.path[:0] = [str(Path(__file__).resolve().parents[1] / folder) for folder in ("core", "gui", "engine/python")]

from ogr3d_core.engines import Engine
from ogr3d_gui.app import Program, run

ENGINE = Engine("Made-up engine", "made_up_engine", "2.0.1")
PROGRAM = Program("Made Up", "2.0.1", (), {"Made-up engine": "Motor inventado"}, "Made Up")
#: The same, with an engine that is not installed.
BROKEN = PROGRAM._replace(engines=(ENGINE,))


def settle() -> None:
    """Let the window do what it has left for later."""
    from PySide6.QtWidgets import QApplication

    for _ in range(3):
        QApplication.processEvents()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="ogr3d_settings_") as settings:
        os.environ["OGR_SETTINGS_DIR"] = settings
        code = run(BROKEN if sys.argv[1:] == ["broken"] else PROGRAM)
    sys.exit(code)

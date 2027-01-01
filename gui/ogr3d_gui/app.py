# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""Open the window that the 3D programs share, for one of them."""
from __future__ import annotations

import os
import sys
from collections.abc import Mapping
from contextlib import suppress
from typing import NamedTuple

from ogr3d_core import engines, spanish
from ogr3d_core.engines import Engine
from ogr_ui import qt_catalog, themes
from ogr_ui.i18n import add_translations, set_language
from ogr_ui.user_prefs import Preferences
from PySide6.QtWidgets import QApplication

from . import taskbar, testing
from .spanish import ES
from .window import Window

__all__ = ["Program", "run"]


class Program(NamedTuple):
    """What a program says of itself: its name, its version, its own engines, its
    texts in Spanish (``{English: Spanish}``) and the name its preferences are kept
    under, which does not change even if that of the program does."""

    name: str
    version: str
    engines: tuple[Engine, ...]
    spanish: Mapping[str, str]
    settings: str


def run(program: Program) -> int:
    """Open the window of ``program`` and wait until it is closed. What it gives is for
    ``sys.exit``. An engine that is missing, or is not the one expected, does not
    stop it: the window says so."""
    _own_place_in_the_taskbar(program)
    app = QApplication.instance() or QApplication(sys.argv[:1])
    window = prepare(program)
    if app.platformName() == "windows":
        number = int(window.winId())
        with suppress(OSError):  # it is only its name there: the program opens without it
            taskbar.tell(number, _in_the_taskbar(program), program.name)
            app.aboutToQuit.connect(lambda: taskbar.forget(number))
    if os.environ.get(testing.TELL_WHEN_DRAWN):
        testing.tell_when_drawn(window)
    window.show()
    return app.exec()


def prepare(program: Program) -> Window:
    """The window of ``program`` with the language and the theme of the last time, or
    in English and light the first time, and not shown yet."""
    app = QApplication.instance()
    add_translations("es", spanish.ES)
    add_translations("es", ES)
    add_translations("es", dict(program.spanish))
    preferences = Preferences(program.settings, program.settings.lower().replace(" ", "-"))
    language = preferences.saved_language() or "en"
    set_language(language)
    qt_catalog.switch_qt_translator(app, language)  # the texts that Qt writes itself
    themes.install_style(app)
    themes.apply_theme(app, preferences.saved_theme() or "light")
    reports = [engines.check(engine) for engine in (engines.SHARED, *program.engines)]
    return Window(program.name, program.version, reports, preferences)


def _own_place_in_the_taskbar(program: Program) -> None:
    """Windows puts together what runs with the same Python, unless each one says who
    it is."""
    if sys.platform == "win32":
        import ctypes

        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(_in_the_taskbar(program))


def _in_the_taskbar(program: Program) -> str:
    """What Windows knows the program by. It is not shown."""
    return f"OpenGeoRock.{program.settings}"

# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""What a program needs to test its window, and what its runner of the tests needs.

Nothing of Qt is loaded until it is used, so a runner can ask for :func:`config`
before it knows which tests there are.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from PySide6.QtWidgets import QMainWindow

    from .app import Program

__all__ = ["config", "opened", "seconds_to_open"]

#: With it, :func:`ogr3d_gui.app.run` writes ``drawn`` when the window has been
#: drawn for the first time, and closes it.
TELL_WHEN_DRAWN = "OGR3D_TELL_WHEN_DRAWN"


def config() -> dict[str, object]:
    """What to give, besides its own, to ``ogr3d_core.checks.verdict.cli``: a folder of
    preferences for each run, what is done around the tests, and what the pieces of
    OGR GUI leave on purpose. Anything else that a test leaves changed is said. The
    windows are not seen, unless ``QT_QPA_PLATFORM`` says where they are drawn."""
    from ogr_core.testing import leaks, runner

    allowed = (
        leaks.Allow("mod:*.icon", leaks.ANY, "the icons that ogr_ui keeps; a change of theme empties it"),
        leaks.Allow("mod:ogr_ui.button_floor._floor", leaks.INSTALLED,
                    "the least width of a button, put in the application by the first theme"),
        leaks.Allow("mod:ogr_ui.themes._ORIGINAL_PALETTE", leaks.INSTALLED,
                    "the palette from before the first theme, to go back to it"),
    )
    return {"run_folders": {"OGR_SETTINGS_DIR": "settings"}, "allowed": allowed,
            "hooks": runner.Hooks(before_run=_out_of_sight, after_run=_delete_windows)}


@contextmanager
def opened(program: Program, settings: Path | None = None) -> Iterator[QMainWindow]:
    """The window of ``program``, shown as the first time it is opened, or with the
    preferences that there are in the folder ``settings``. After it, the language,
    the texts, the theme and the preferences are as they were."""
    import shiboken6
    from ogr_ui import i18n, qt_catalog, themes
    from ogr_ui.themes import suite_style
    from PySide6.QtWidgets import QApplication

    from .app import prepare

    app = QApplication.instance() or QApplication([])
    language, spanish = i18n.current_language(), dict(i18n._DICTS["es"])
    sheet, palette, styled = app.styleSheet(), app.palette(), suite_style.installed(app)
    folder = os.environ.get("OGR_SETTINGS_DIR")
    with tempfile.TemporaryDirectory(prefix="ogr3d_settings_") as empty:
        os.environ["OGR_SETTINGS_DIR"] = str(settings or empty)
        window = None
        try:
            window = prepare(program)
            window.show()
            app.processEvents()
            yield window
        finally:
            if window is not None:
                window.close()
                shiboken6.delete(window)
            if folder is None:
                del os.environ["OGR_SETTINGS_DIR"]
            else:
                os.environ["OGR_SETTINGS_DIR"] = folder
            i18n.set_language(language)
            i18n._DICTS["es"].clear()
            i18n._DICTS["es"].update(spanish)
            qt_catalog.switch_qt_translator(app, language)
            if not styled:
                themes.remove_style(app)
            app.setPalette(palette)
            app.setStyleSheet(sheet)
            themes.forget_color_scheme(app)


def seconds_to_open(order: Sequence[str]) -> float:
    """How long the program that ``order`` starts takes to open, from then until its
    window has been drawn. It is closed on its own. Raises ``RuntimeError`` if it ends,
    or a minute goes by, without having drawn it."""
    with tempfile.TemporaryDirectory(prefix="ogr3d_settings_") as settings:
        environment = {**os.environ, TELL_WHEN_DRAWN: "1", "OGR_SETTINGS_DIR": settings}
        before = time.perf_counter()
        with subprocess.Popen(list(order), stdout=subprocess.PIPE, stdin=subprocess.DEVNULL,
                              env=environment) as program:
            limit = threading.Timer(60, program.kill)
            limit.start()
            try:
                drawn = any(line.strip() == b"drawn" for line in program.stdout)
                taken = time.perf_counter() - before
                program.wait()
            finally:
                limit.cancel()
    if not drawn:
        raise RuntimeError("the window was not drawn")
    return taken


def tell_when_drawn(window: QMainWindow) -> None:
    """Write ``drawn`` once the first drawing of ``window`` has ended, and close."""
    from PySide6.QtCore import QEvent, QObject, QTimer

    class First(QObject):
        def eventFilter(self, watched: QObject, event: QEvent) -> bool:  # noqa: N802 (Qt's name)
            if event.type() == QEvent.Type.Paint:
                window.removeEventFilter(self)
                QTimer.singleShot(0, self.tell)
            return False

        def tell(self) -> None:
            print("drawn", flush=True)
            window.close()

    window.installEventFilter(First(window))


def _out_of_sight() -> None:
    """One that is on the screen gets in the way. If somebody closes it, or Windows does
    because it is busy and does not answer, the whole run ends with it."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def _delete_windows() -> None:
    """Delete the windows that are left while Python is whole. At its end it deletes
    them in any order, and in OGR Slip2D that closed the process in Linux."""
    if "PySide6.QtWidgets" not in sys.modules:
        return
    import shiboken6
    from PySide6.QtWidgets import QApplication

    for window in QApplication.topLevelWidgets() if QApplication.instance() else ():
        if shiboken6.isValid(window) and window.parent() is None:
            shiboken6.delete(window)

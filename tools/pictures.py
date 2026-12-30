# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""Pictures of the window of a program, for a person to look at: a menu and «About»,
in the two languages and the two themes.

    python tools/pictures.py <module>:<name of its Program> <folder>

It is for a system that is not at hand: GitHub makes them in Linux, on a screen that
is not real. The program is looked for as Python does, so ``PYTHONPATH`` says where
it is.
"""
from __future__ import annotations

import sys
from importlib import import_module
from pathlib import Path


def main(program: str, folder: Path) -> int:
    module, _, name = program.partition(":")
    shown = getattr(import_module(module), name)

    from ogr3d_gui import testing
    from ogr_ui.i18n import current_language, tr
    from PySide6.QtCore import QEventLoop, QTimer
    from PySide6.QtGui import QAction, QGuiApplication, QPainter
    from PySide6.QtWidgets import QApplication

    def settle() -> None:
        """What is on the screen is drawn a little later than Qt says."""
        wait = QEventLoop()
        QTimer.singleShot(300, wait.quit)
        wait.exec()

    def choose(text: str) -> None:
        next(one for one in window.findChildren(QAction) if one.text().replace("&", "") == text).trigger()

    def take(what: str) -> None:
        """What is seen in the screen, or without one, what each window draws."""
        settle()
        picture = QGuiApplication.primaryScreen().grabWindow(0)
        if picture.isNull():
            picture = window.grab()
            over = QApplication.activePopupWidget() or QApplication.activeModalWidget()
            if over is not None:
                with QPainter(picture) as painter:
                    painter.drawPixmap(over.pos() - window.pos(), over.grab())
        path = folder / f"{current_language()}-{theme}-{what}.png"
        if not picture.save(str(path)):
            raise OSError(f"{path} could not be written")
        print(f"  {path.name}  {picture.width()} x {picture.height()}")

    def take_about() -> None:
        take("about")
        QApplication.activeModalWidget().close()

    folder.mkdir(parents=True, exist_ok=True)
    with testing.opened(shown) as window:
        window.move(0, 0)
        print(f"{window.windowTitle()}, on {QGuiApplication.platformName()}, with {window.font().family()}:")
        for language in ("English", "Español"):
            choose(language)
            for theme in ("light", "dark"):
                choose(tr(theme.capitalize()))
                menus = window.menuBar().actions()
                window.menuBar().setActiveAction(menus[1])
                take("menu")
                menus[1].menu().close()
                QTimer.singleShot(0, take_about)
                menus[-1].menu().actions()[0].trigger()
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1], Path(sys.argv[2])))

# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""The window: its menus, and what changes in it with the language and the theme."""
from __future__ import annotations

from collections.abc import Callable, Sequence

from ogr3d_core.engines import Report
from ogr_ui import command_search, qt_catalog, themes
from ogr_ui.i18n import current_language, set_language, tr
from ogr_ui.user_prefs import Preferences
from PySide6.QtGui import QAction, QActionGroup, QKeySequence
from PySide6.QtWidgets import QApplication, QMainWindow, QMenu, QMenuBar, QVBoxLayout, QWidget

from .about import About
from .notice import Notice

__all__: list[str] = []  # for this repository only: not promised


class Window(QMainWindow):
    """The window of the program ``name``. Every text in it is written by a function
    of ``_texts``, so that changing the language is to call them again."""

    def __init__(self, name: str, version: str, reports: Sequence[Report], preferences: Preferences) -> None:
        super().__init__()
        self._name, self._version, self._reports, self._preferences = name, version, reports, preferences
        self._texts: list[Callable[[], None]] = []
        self.setWindowTitle(f"{name} {version}")
        self._make_menus()

        inside = QWidget()
        column = QVBoxLayout(inside)
        column.setContentsMargins(0, 0, 0, 0)
        self.notice = Notice([report for report in reports if report.problem], self.show_about)
        column.addWidget(self.notice)
        column.addStretch()
        self.setCentralWidget(inside)
        self._texts.append(self.notice.write)

        self._write()
        room = self.screen().availableSize()
        self.resize(min(1200, room.width() * 9 // 10), min(760, room.height() * 9 // 10))

    # ------------------------------------------------------------- the menus

    def _make_menus(self) -> None:
        bar = self.menuBar()
        file = self._menu(bar, lambda: tr("&File"))
        leave = self._action(file, lambda: tr("E&xit"), self.close)
        leave.setShortcut(QKeySequence("Ctrl+Q"))

        view = self._menu(bar, lambda: tr("&View"))
        self._choice(self._menu(view, lambda: tr("&Theme")), "Theme", themes.current_theme(), self.use_theme,
                     {"light": lambda: tr("Light"), "dark": lambda: tr("Dark")})
        # each language by its own name, so that whoever does not know the other finds it
        self._choice(self._menu(view, lambda: tr("&Language")), "Language", current_language(), self.use_language,
                     {"en": lambda: "English", "es": lambda: "Español"})
        view.addSeparator()
        find = command_search.install(self).action
        view.addAction(find)
        self._texts.append(lambda: find.setText(tr("Find Command...")))
        self._texts.append(lambda: find.setToolTip(tr("Find a menu command by its name and run it.")))

        about = self._action(self._menu(bar, lambda: tr("&Help")),
                             lambda: tr("&About {program}...").format(program=self._name), self.show_about)
        about.setProperty(command_search.TR_KEY, f"About {self._name}...")

    def _menu(self, where: QMenuBar | QMenu, text: Callable[[], str]) -> QMenu:
        menu = where.addMenu("")
        self._texts.append(lambda: menu.setTitle(text()))
        return menu

    def _action(self, menu: QMenu, text: Callable[[], str], do: Callable[[], object]) -> QAction:
        action = menu.addAction("")
        action.triggered.connect(lambda: do())
        self._texts.append(lambda: action.setText(text()))
        return action

    def _choice(self, menu: QMenu, word: str, now: str, use: Callable[[str], None],
                texts: dict[str, Callable[[], str]]) -> None:
        """A menu where one of its actions is the chosen one. ``word`` finds them too in
        the search, which looks at the names of the actions and not at those of the menus."""
        group = QActionGroup(menu)
        for value, text in texts.items():
            action = self._action(menu, text, lambda value=value: use(value))
            action.setCheckable(True)
            action.setChecked(value == now)
            action.setProperty(command_search.SEARCH_WORDS, word)
            group.addAction(action)

    # --------------------------------------------------------- what they do

    def use_language(self, code: str) -> None:
        """Change the language now, and keep it for the next time."""
        set_language(code)
        qt_catalog.switch_qt_translator(QApplication.instance(), code)
        self._write()
        self._preferences.save_language(code)

    def use_theme(self, name: str) -> None:
        """Change the theme now, and keep it for the next time."""
        themes.apply_theme(QApplication.instance(), name)
        self.notice.colour()
        self._preferences.save_theme(name)

    def show_about(self) -> None:
        """Say what this program is made of."""
        About(self._name, self._version, self._reports, self).exec()

    def _write(self) -> None:
        for write in self._texts:
            write()

# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T27 and T28; RF-8 to RF-10, RF-15): a made-up program opens the
window; every action is in a menu and in the search, and none is grey; the theme
and the language change without starting again, and no text is left behind."""
from __future__ import annotations

import re
from pathlib import Path

from _window import BROKEN, PROGRAM, settle
from ogr3d_gui import spanish, testing
from ogr_ui import command_search, themes
from ogr_ui.i18n import current_language, package_translations
from ogr_ui.testing import commands, menus, texts
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QLabel, QMenu, QPushButton

PACKAGE = Path(__file__).resolve().parents[1] / "gui" / "ogr3d_gui"
SKIP = ("spanish.py",)


def _said(window) -> list[str]:
    """Every text of the window, with those of its menus."""
    seen = [one.text() for kind in (QAction, QLabel, QPushButton) for one in window.findChildren(kind)]
    return [text for text in seen + [menu.title() for menu in window.findChildren(QMenu)] if text]


class TestWindow:
    def test_a_program_gives_its_name_and_its_version(self):
        with testing.opened(PROGRAM) as window:
            assert window.isVisible() and window.windowTitle() == "Made Up 2.0.1"
            assert window.notice.isHidden()

    def test_every_action_is_in_a_menu_and_in_the_search(self):
        with testing.opened(PROGRAM) as window:
            actions = {one.text(): one for one in window.findChildren(QAction) if one.text() and not one.menu()}
            assert len(actions) == 7 and not menus.unreachable(window, actions), actions
            found = {one.action for one in command_search.entries(window)}
            assert found == set(actions.values()), found

    def test_nothing_is_grey_and_no_menu_is_empty(self):
        with testing.opened(PROGRAM) as window:
            assert all(action.isEnabled() for action in menus.menu_actions(window))
            assert all(menu.actions() for menu in window.findChildren(QMenu) if menu.title())

    def test_each_one_does_something(self):
        with testing.opened(PROGRAM) as window:
            by_name = {command_search.plain(one.text()): one for one in menus.menu_actions(window)}
            by_name["Dark"].trigger()
            assert themes.current_theme() == "dark"
            by_name["Light"].trigger()
            assert themes.current_theme() == "light"
            by_name["Español"].trigger()
            assert current_language() == "es"
            by_name["English"].trigger()
            assert current_language() == "en"
            by_name["Find Command..."].trigger()
            assert window.findChild(command_search.CommandSearch).isVisible()
            commands.escape(window)
            by_name["Exit"].trigger()
            assert not window.isVisible()

    def test_the_keyboard_is_enough(self):
        with testing.opened(PROGRAM) as window:
            window.activateWindow()
            commands.press_ctrl_k(window)
            commands.type_in(window, "oscuro")
            assert commands.names(commands.shown(window)) == []  # it is in English
            commands.type_in(window, "theme")
            assert commands.names(commands.shown(window)) == ["Light", "Dark"]
            assert commands.choose(window, "Dark") and themes.current_theme() == "dark"
            QTest.keyClick(window, Qt.Key.Key_Q, Qt.KeyboardModifier.ControlModifier)
            settle()
            assert not window.isVisible()

    def test_no_two_access_keys_are_the_same(self):
        with testing.opened(PROGRAM) as window:
            for language in ("en", "es"):
                window.use_language(language)
                titles = [action.text() for action in window.menuBar().actions()]
                keys = [re.search("&(.)", title).group(1).lower() for title in titles]
                assert len(titles) == 3 and len(set(keys)) == 3, titles


class TestLanguage:
    def test_it_changes_now(self):
        with testing.opened(BROKEN) as window:
            english = _said(window)
            window.use_language("es")
            now = _said(window)
            # what is the same in both: the name of each language
            assert set(english) & set(now) == {"English", "Español"}, set(english) & set(now)
            assert "&Archivo" in now and "&Acerca de Made Up..." in now, now
            assert any(text.startswith("Motor inventado. ") for text in now), now
            assert QApplication.translate("QPlatformTheme", "Cancel") == "Cancelar"  # what Qt writes itself
            window.use_language("en")
            assert _said(window) == english

    def test_every_text_goes_through_the_translation(self):
        # the names of the languages, and the one that Windows is given for its taskbar
        left = [text for text in texts.counted(PACKAGE, skip=SKIP)
                if text[2] not in ("English", "Español", "OpenGeoRock.{}")]
        assert not left, left
        assert not texts.field_census(PACKAGE, skip=SKIP)

    def test_every_text_has_its_spanish(self):
        keys = texts.wrapped_keys(PACKAGE, skip=SKIP)
        ours = {**package_translations("es"), **spanish.ES}
        assert len(keys) > 20 and not texts.missing_translations(keys, ours), texts.missing_translations(keys, ours)
        assert not texts.identical_translations(spanish.ES)
        # none is left from a text that is not there any more, and none changes one of OGR GUI
        asked = keys | {"Shared engine"}
        assert spanish.ES.keys() <= asked, spanish.ES.keys() - asked
        assert not spanish.ES.keys() & package_translations("es").keys()

    def test_a_translation_keeps_the_gaps(self):
        for text, said in spanish.ES.items():
            assert set(re.findall(r"\{\w+\}", text)) == set(re.findall(r"\{\w+\}", said)), text
            assert text.count("&") == said.count("&"), text


class TestTheme:
    def test_it_changes_now(self):
        def seen(window) -> tuple:
            settle()
            image = window.grab().toImage()
            return image.pixelColor(20, image.height() - 20).lightness(), window.notice.styleSheet()

        with testing.opened(BROKEN) as window:
            light, notice = seen(window)
            window.use_theme("dark")
            dark, other = seen(window)
            assert light > 200 and dark < 80, (light, dark)
            assert notice != other
            window.use_theme("light")
            assert seen(window) == (light, notice)

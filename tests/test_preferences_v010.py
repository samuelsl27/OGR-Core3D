# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T29; RF-11, RF-12): English and light the first time, and after
it what was chosen, in each program its own."""
from __future__ import annotations

from _trees import tree
from _window import PROGRAM
from ogr3d_gui import testing
from ogr_ui import themes
from ogr_ui.i18n import current_language

OTHER = PROGRAM._replace(name="Another", settings="Another One")


def _opened(program, settings) -> tuple[str, str, list[str]]:
    """The language and the theme it opens with, and which ones the menus mark."""
    with testing.opened(program, settings) as window:
        marked = [one.text() for one in window.findChildren(type(window.menuBar().actions()[0])) if one.isChecked()]
        return current_language(), themes.current_theme(), sorted(marked)


class TestPreferences:
    def test_the_first_time(self):
        with tree({"nothing": ""}) as settings:
            assert _opened(PROGRAM, settings) == ("en", "light", ["English", "Light"])
            assert not list(settings.glob("*.ini"))  # opening it chooses nothing

    def test_it_remembers_and_each_program_has_its_own(self):
        with tree({"nothing": ""}) as settings:
            with testing.opened(PROGRAM, settings) as window:
                window.use_language("es")
                window.use_theme("dark")
            assert _opened(OTHER, settings) == ("en", "light", ["English", "Light"])
            with testing.opened(OTHER, settings) as window:
                window.use_theme("dark")
                window.use_theme("light")
            assert _opened(PROGRAM, settings) == ("es", "dark", ["Español", "Oscuro"])
            assert _opened(OTHER, settings) == ("en", "light", ["English", "Light"])
            assert {path.name for path in settings.glob("*.ini")} == {"made-up.ini", "another-one.ini"}

    def test_what_does_not_exist_any_more_is_not_used(self):
        for text in ("[General]\nlanguage=xx\ntheme=purple\n", "[General]\nlanguage=\ntheme=\n", "not an ini"):
            with tree({"made-up.ini": text}) as settings:
                assert _opened(PROGRAM, settings) == ("en", "light", ["English", "Light"]), text

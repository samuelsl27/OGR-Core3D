# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T31; RF-14): with an engine that is missing, or that is not the one
expected, the window opens, and says which one, both versions and what to do."""
from __future__ import annotations

from pathlib import Path

from _window import ENGINE, PROGRAM, settle
from ogr3d_core.engines import Problem, Report
from ogr3d_gui import messages, testing
from ogr3d_gui.notice import Notice
from ogr_ui.testing.columns import interface_fonts
from test_engines_v010 import ANSWERS, installed

HERE = Path("somewhere")


def _notice(text: str | None) -> tuple[bool, str]:
    """Whether the window opens, and what it says of the made-up engine."""
    with installed(text), testing.opened(PROGRAM._replace(engines=(ENGINE,))) as window:
        return window.isVisible(), "\n".join(line.text() for line in window.notice.lines
                                             if window.notice.isVisible() and "Made-up" in line.text())


class TestNotice:
    def test_the_right_one_says_nothing(self):
        assert _notice(ANSWERS.format("2.0.1", [])) == (True, "")

    def test_one_that_is_missing(self):
        assert _notice(None) == (True, (
            "Made-up engine. It cannot be loaded. Version expected: 2.0.1. Found: none. "
            "Install the program again, with the versions it asks for."))

    def test_one_of_another_version(self):
        assert _notice(ANSWERS.format("1.9.0", [])) == (True, (
            "Made-up engine. It is of another version. Expected: 2.0.1. Found: 1.9.0. "
            "Install the program again, with the versions it asks for."))

    def test_one_with_another_shared_code(self):
        opened, said = _notice(ANSWERS.format("2.0.1", [("ogr3d-base", "0.0.9", "1")]))
        assert opened and "another version of the shared code" in said and "Compiled with: 0.0.9" in said, said

    def test_where_the_code_is_it_is_compiled(self):
        for problem in Problem:
            report = Report(ENGINE, problem, "2.0.1", "2.0.0", "ogr3d-base", HERE)
            assert messages.problem(report).endswith("Compile it: AGENTS.md says how."), problem

    def test_it_has_a_sign_and_takes_to_the_details(self):
        asked = []
        with testing.opened(PROGRAM):
            notice = Notice([Report(ENGINE, Problem.MISSING, "2.0.1", "", "", None)], lambda: asked.append(1))
            notice.write()
            assert not notice._sign.pixmap().isNull() and notice._sign.accessibleName() == "Warning"
            notice.more.click()
            notice.deleteLater()
        assert asked == [1]

    def test_it_is_read_whole_in_a_narrow_window(self):
        with installed(ANSWERS.format("2.0.1", [("ogr3d-base", "0.0.9", "1")])), interface_fonts() as letters:
            assert letters
            with testing.opened(PROGRAM._replace(engines=(ENGINE,))) as window:
                for language in ("en", "es"):
                    window.use_language(language)
                    window.resize(500, 400)
                    settle()
                    for line in window.notice.lines:
                        assert line.height() >= line.heightForWidth(line.width()), (line.text(), line.size())

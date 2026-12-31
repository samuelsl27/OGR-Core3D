# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T30; RF-13): «About» says what the program is made of, fits in a
small screen, and what it copies is what is seen."""
from __future__ import annotations

import _rust
import ogr_ui
from _window import BROKEN, PROGRAM
from ogr3d_core import __version__, engines
from ogr3d_core.engines import Engine, Problem, Report
from ogr3d_gui import testing
from ogr3d_gui.about import About
from ogr_ui.testing.columns import interface_fonts
from PySide6.QtCore import qVersion
from PySide6.QtWidgets import QApplication, QLabel, QPushButton

#: 1366 x 768 at 150 %, without the taskbar of Windows (48) and the title (32).
ROOM = (1366 / 1.5, 768 / 1.5 - 48 - 32)
WRONG = tuple(Report(Engine(f"Engine number {n}", "x", "0.1.0"), Problem.SHARED, "0.1.0", "0.2.0", "ogr3d-base", None)
              for n in range(2))


def _seen(dialog: About) -> list[str]:
    labels = [label.text() for label in dialog.findChildren(QLabel)]
    return labels[:1] + [" ".join(pair) for pair in zip(labels[1::2], labels[2::2], strict=True)]


class TestAbout:
    def test_what_it_says(self):
        _rust.engine()
        for language, licence, author, engine in (("en", "Licence", "Author", "Shared engine"),
                                                  ("es", "Licencia", "Autor", "Motor común")):
            with testing.opened(PROGRAM) as window:
                window.use_language(language)
                seen = _seen(About(window._name, window._version, window._reports, window))
            assert seen[0] == "Made Up 2.0.1"
            assert seen[1].startswith(f"OGR Core3D: {__version__}, ") and engines.linked().as_posix() in seen[1], seen
            assert seen[2:5] == [f"{engine}: {__version__}", f"OGR GUI: {ogr_ui.__version__}", f"Qt: {qVersion()}"], seen
            assert seen[5].startswith(f"{licence}: AGPL-3.0-or-later."), seen
            assert seen[6:] == [f"{author}: Samuel Sáez López"], seen

    def test_an_engine_that_is_missing(self):
        with testing.opened(BROKEN) as window:
            seen = _seen(About(window._name, window._version, window._reports, window))
        said = next(line for line in seen if line.startswith("Made-up engine"))
        assert "2.0.1" in said and "Python says: No module named 'made_up_engine'" in said, said

    def test_what_is_copied_is_what_is_seen(self):
        with testing.opened(BROKEN) as window:
            clipboard = QApplication.clipboard()
            before = clipboard.text()
            try:
                dialog = About(window._name, window._version, window._reports, window)
                dialog.copy.click()
                assert clipboard.text().splitlines() == _seen(dialog)
                assert dialog.copy.text() == "Copied"
            finally:
                clipboard.setText(before)

    def test_no_button_has_an_icon(self):
        """Some Linux put their own ones, dark also in the dark theme."""
        with testing.opened(PROGRAM) as window:
            app = QApplication.instance()
            before = app.styleSheet()
            app.setStyleSheet(before + "QDialogButtonBox { dialogbuttonbox-buttons-have-icons: 1; }")
            try:
                dialog = About(window._name, window._version, window._reports, window)
                buttons = dialog.findChildren(QPushButton)
                assert len(buttons) == 2 and all(button.icon().isNull() for button in buttons)
            finally:
                app.setStyleSheet(before)

    def test_it_fits_in_a_small_screen(self):
        with testing.opened(PROGRAM) as window, interface_fonts() as letters:
            assert letters
            for language in ("en", "es"):
                window.use_language(language)
                for reports in (window._reports, WRONG):
                    dialog = About("Made Up", "2.0.1", reports, window)
                    dialog.show()
                    QApplication.processEvents()
                    size = dialog.size()
                    assert size.width() <= ROOM[0] and size.height() <= ROOM[1], (language, size, ROOM)
                    for label in dialog.findChildren(QLabel):
                        need = label.heightForWidth(label.width()) if label.wordWrap() else label.sizeHint().height()
                        assert label.height() >= need, (label.text(), label.size(), need)
                        assert label.wordWrap() or label.width() >= label.sizeHint().width(), label.text()
                    dialog.close()

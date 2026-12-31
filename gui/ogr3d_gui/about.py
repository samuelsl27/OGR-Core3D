# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""«About»: what the program is made of, and the same as text to copy."""
from __future__ import annotations

from collections.abc import Sequence

import ogr_ui
from ogr3d_core import __version__
from ogr3d_core.engines import Report, linked
from ogr_ui.i18n import tr
from PySide6.QtCore import Qt, qVersion
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (QApplication, QDialog, QDialogButtonBox, QGridLayout, QLabel, QPushButton, QVBoxLayout,
                               QWidget)

from .messages import problem

__all__: list[str] = []  # for this repository only: not promised

_WIDTH = 520


def parts(reports: Sequence[Report]) -> list[tuple[str, str]]:
    """Each thing the program is made of, and its version or what is wrong with it."""
    folder = linked()
    shared = (tr("{version}, linked: it is used from {folder}").format(version=__version__, folder=folder.as_posix())
              if folder else __version__)
    return [("OGR Core3D", shared),
            *((tr(report.engine.name), _engine(report)) for report in reports),
            ("OGR GUI", ogr_ui.__version__), ("Qt", qVersion()),
            (tr("Licence"), tr("AGPL-3.0-or-later. It comes with no warranty.")),
            (tr("Author"), "Samuel Sáez López")]


def _engine(report: Report) -> str:
    if not report.problem:
        return report.found
    said = problem(report)
    return said if report.found else f"{said} {tr('Python says: {error}').format(error=report.detail)}"


class About(QDialog):
    """The name of the program, its parts, and a button that copies all of it."""

    def __init__(self, name: str, version: str, reports: Sequence[Report], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(tr("About {program}").format(program=name))
        self._lines = [f"{name} {version}"]
        column, grid = QVBoxLayout(self), QGridLayout()
        title = self._label(self._lines[0])
        font = title.font()
        font.setPointSizeF(font.pointSizeF() * 1.5)
        title.setFont(font)
        column.addWidget(title)
        column.addLayout(grid)
        column.addStretch()
        grid.setColumnStretch(1, 1)
        for row, (what, value) in enumerate(parts(reports)):
            self._lines.append(f"{what}: {value}")
            grid.addWidget(self._label(what + ":"), row, 0, Qt.AlignmentFlag.AlignTop)
            grid.addWidget(self._label(value), row, 1)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        self.copy = QPushButton(tr("Copy"))
        self.copy.clicked.connect(self._copy)
        buttons.addButton(self.copy, QDialogButtonBox.ButtonRole.ActionRole)
        buttons.rejected.connect(self.reject)
        column.addWidget(buttons)
        close = buttons.button(QDialogButtonBox.StandardButton.Close)
        close.setIcon(QIcon())  # that of some Linux is dark also in the dark theme
        close.setDefault(True)
        close.setFocus()
        self.resize(_WIDTH, column.totalHeightForWidth(_WIDTH))

    @staticmethod
    def _label(text: str) -> QLabel:
        label = QLabel(text)
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        label.setWordWrap(len(text) > 30)  # a short one that wraps makes its column narrow
        return label

    def _copy(self) -> None:
        QApplication.clipboard().setText("\n".join(self._lines))
        self.copy.setText(tr("Copied"))

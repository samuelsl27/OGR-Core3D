# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""The strip at the top of the window that says which engine is missing or is not
the one expected. It cannot be closed: it goes away when it is put right."""
from __future__ import annotations

from collections.abc import Callable, Sequence

from ogr3d_core.engines import Report
from ogr_ui.i18n import tr
from ogr_ui.themes import theme_color
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QStyle, QVBoxLayout

from .messages import problem

__all__: list[str] = []  # for this repository only: not promised


class Notice(QFrame):
    """One line for each of ``reports``, and a button to see the rest with ``more``.
    Without reports it is not seen."""

    def __init__(self, reports: Sequence[Report], more: Callable[[], None]) -> None:
        super().__init__()
        self.setObjectName("notice")
        self.reports = reports
        self.lines = [QLabel() for _ in reports]
        self._sign, self.more = QLabel(), QPushButton()
        self.more.clicked.connect(lambda: more())
        row, column = QHBoxLayout(self), QVBoxLayout()
        row.addWidget(self._sign)
        row.addLayout(column, 1)
        row.addWidget(self.more)
        for line in self.lines:
            line.setTextFormat(Qt.TextFormat.PlainText)
            line.setWordWrap(True)
            column.addWidget(line)
        self.setVisible(bool(reports))
        self.colour()

    def write(self) -> None:
        """Its texts, in the language there is now."""
        for line, report in zip(self.lines, self.reports, strict=True):
            line.setText(f"{tr(report.engine.name)}. {problem(report)}")
        self._sign.setAccessibleName(tr("Warning"))
        self.more.setText(tr("Details..."))

    def colour(self) -> None:
        """Its colours, in the theme there is now."""
        size = self.style().pixelMetric(QStyle.PixelMetric.PM_SmallIconSize)
        icon = self.style().standardIcon(QStyle.StandardPixmap.SP_MessageBoxWarning)
        self._sign.setPixmap(icon.pixmap(size, size))
        self.setStyleSheet(f"#notice {{ background: {theme_color('note_bg')}; "
                           f"border: 0; border-bottom: 2px solid {theme_color('warning')}; }}"
                           f"#notice QLabel {{ color: {theme_color('ink')}; background: transparent; }}")

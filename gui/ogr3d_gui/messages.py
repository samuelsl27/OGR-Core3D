# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""What is said of an engine that is missing or is not the one expected."""
from __future__ import annotations

from ogr3d_core.engines import Problem, Report
from ogr_ui.i18n import tr

__all__: list[str] = []  # for this repository only: not promised


def problem(report: Report) -> str:
    """What is wrong with it, with the two versions, and what to do."""
    if report.problem is Problem.MISSING:
        said = tr("It cannot be loaded. Version expected: {expected}. Found: none.")
    elif report.problem is Problem.VERSION:
        said = tr("It is of another version. Expected: {expected}. Found: {found}.")
    elif report.problem is Problem.SHARED:
        said = tr("It was compiled with another version of the shared code. Installed: {expected}. "
                  "Compiled with: {found}.")
    else:
        said = tr("Version {found}. Its code has changed since it was compiled: {detail}.")
    to_do = (tr("Compile it: AGENTS.md says how.") if report.folder
             else tr("Install the program again, with the versions it asks for."))
    return said.format(expected=report.expected, found=report.found, detail=report.detail) + " " + to_do

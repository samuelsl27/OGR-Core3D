# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""What a program says of itself, and what it adds to a project."""
from __future__ import annotations

from typing import NamedTuple

__all__ = ["Addon"]


class Addon(NamedTuple):
    """A program, for the projects that it makes and opens. ``name`` is how it is called
    inside them, in small letters, and does not change even if the program is called
    something else. ``extension`` is that of its new projects, with its point."""

    name: str
    version: str
    extension: str

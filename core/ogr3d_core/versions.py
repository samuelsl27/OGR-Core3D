# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""How a version is written."""
from __future__ import annotations

import re

__all__: list[str] = []  # for this repository only: not promised


def as_python(version: str) -> str:
    """A version written by Rust as Python writes it: ``0.2.0-dev.0`` is
    ``0.2.0.dev0``, a development version on the way to 0.2.0. One that is
    already written that way does not change."""
    return re.sub(r"-dev\.(\d+)$", r".dev\1", version)

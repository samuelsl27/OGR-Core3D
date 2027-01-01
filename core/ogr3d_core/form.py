# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""What a project can hold, as the engine says it. It is written only once, in the
engine: here it is read."""
from __future__ import annotations

import json
from functools import cache

__all__: list[str] = []  # for this repository only: not promised


@cache
def common() -> dict:
    """What every project can hold. It is the same one each time: it is not changed."""
    import ogr3d_engine  # here, so that the core loads without it, and a window can say that it is missing

    return json.loads(ogr3d_engine.model_format())

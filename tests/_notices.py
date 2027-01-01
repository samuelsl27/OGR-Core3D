# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""For the tests of what is told about a model: to catch a notice, and to read in the
code of the core which texts it has."""
from __future__ import annotations

import ast
from collections.abc import Callable
from pathlib import Path

from ogr3d_core.notices import Notice, Refused


def caught(work: Callable, *given: object, error: type[Exception] = Refused, **named: object) -> Exception:
    """The error that ``work`` raises. It has to raise one, and of that class."""
    try:
        gave = work(*given, **named)
    except error as found:
        return found
    raise AssertionError(f"it was admitted, and gave {gave!r}")


def refused(work: Callable, *given: object, **named: object) -> Notice:
    """Why ``work`` is not admitted."""
    return caught(work, *given, **named).notice


def words(package: Path) -> set[str]:
    """Every text that the code of ``package`` gives to ``Words``. Each one has to be
    written there, and not worked out, so that it can be looked for."""
    found = set()
    for path in sorted(package.rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "Words":
                text = node.args[0]
                assert isinstance(text, ast.Constant), f"{path.name}:{node.lineno}: a text that is worked out"
                found.add(text.value)
    return found

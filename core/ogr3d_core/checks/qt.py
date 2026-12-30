# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""The code uses only the basic package of Qt, PySide6-Essentials.

It is what the programs hand out. The other packages of Qt are installed where
they are developed, so using one works there, and some of them have a licence
that the suite cannot take. Which modules are basic is asked to the package.
"""
from __future__ import annotations

import ast
import re
from functools import cache
from importlib import metadata
from pathlib import Path

from .files import repository_files

__all__ = ["problems"]

_MODULE = re.compile(r"PySide6\.(Qt\w+)(?:\..*)?")
_OTHERS = {"PySide2", "PyQt5", "PyQt6"}


@cache
def basic() -> frozenset[str]:
    """The modules of Qt that are in the basic package, as it is installed."""
    files = metadata.distribution("PySide6-Essentials").files or ()
    return frozenset(path.name.split(".")[0] for path in files
                     if path.parent.name == "PySide6" and path.suffix in (".pyd", ".so") and path.name.startswith("Qt"))


def problems(root: Path) -> list[str]:
    """``file:line: what is wrong`` for each use of something else. A name of module
    written as a text counts: it can be loaded that way."""
    found = []
    for path in repository_files(root):
        if path.suffix != ".py":
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            for name in _asked(node):
                module = _MODULE.fullmatch(name)
                if name.split(".")[0] in _OTHERS:
                    wrong = f"{name.split('.')[0]} is not the Qt of the suite"
                elif module and module.group(1) not in basic():
                    wrong = f"{module.group(1)} is not in the basic package of Qt"
                else:
                    continue
                found.append(f"{path.relative_to(root).as_posix()}:{node.lineno}: {wrong}")
    return found


def _asked(node: ast.AST) -> list[str]:
    if isinstance(node, ast.Import):
        return [alias.name for alias in node.names]
    if isinstance(node, ast.ImportFrom) and not node.level:
        return [node.module, *(f"{node.module}.{alias.name}" for alias in node.names if node.module == "PySide6")]
    if isinstance(node, ast.Constant) and isinstance(node.value, str) and _MODULE.fullmatch(node.value):
        return [node.value]
    return []

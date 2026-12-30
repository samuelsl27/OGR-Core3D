# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""Whether an engine is the one a program expects, and from where this repository
is being used.

An engine is a compiled package with two functions: ``version()``, and
``pieces()``, which gives the name, the version and the stamp of each piece it was
compiled from. The engine of a program has pieces of this repository inside.
"""
from __future__ import annotations

import importlib
import importlib.util
import tomllib
from enum import Enum
from pathlib import Path
from typing import NamedTuple

from . import __version__, stamp
from .versions import as_python

__all__ = ["Engine", "Problem", "Report", "SHARED", "check", "linked"]


class Engine(NamedTuple):
    """An engine that a program needs: its name for people, in English, the package
    that has it, and the version it has to be."""

    name: str
    module: str
    version: str


#: The engine of this repository.
SHARED = Engine("Shared engine", "ogr3d_engine", __version__)

#: How the names of the pieces of this repository begin.
_PIECES = "ogr3d-"


class Problem(Enum):
    """What is wrong with an engine."""

    MISSING = "it cannot be loaded"
    VERSION = "it is of another version"
    SHARED = "it was compiled with another version of the shared code"
    CODE = "its code has changed since it was compiled"


class Report(NamedTuple):
    """What was found. ``expected`` and ``found`` are versions of the engine, or of
    the shared code if that is the problem; ``found`` is empty if it could not be
    loaded. ``detail`` is what Python said, or the pieces whose code has changed.
    ``folder`` is where its Rust is, if it runs from there and is not installed:
    then it is compiled again, and otherwise it is installed again."""

    engine: Engine
    problem: Problem | None
    expected: str
    found: str
    detail: str
    folder: Path | None


def check(engine: Engine) -> Report:
    """Load ``engine`` and compare it with what is expected. It never fails: what goes
    wrong is in the report."""
    folder = None
    try:
        spec = importlib.util.find_spec(engine.module)
        folder = _rust(Path(spec.origin)) if spec and spec.origin else None
        module = importlib.import_module(engine.module)
        found = as_python(module.version())
        pieces = [(name, as_python(version), code) for name, version, code in module.pieces()]
    except Exception as error:  # a library that is missing can fail in any way
        return Report(engine, Problem.MISSING, engine.version, "", str(error) or type(error).__name__, folder)
    if found != engine.version:
        return Report(engine, Problem.VERSION, engine.version, found, "", folder)
    for name, version, _ in pieces:
        if name.startswith(_PIECES) and version != __version__:
            return Report(engine, Problem.SHARED, __version__, version, name, folder)
    now = _stamps({name for name, _, _ in pieces}, folder)
    changed = [name for name, _, code in pieces if now.get(name, code) != code]
    return Report(engine, Problem.CODE if changed else None, engine.version, found, ", ".join(changed), folder)


def linked() -> Path | None:
    """The folder of this repository, if it is used from there and is not installed:
    it is so here, and in a program that is linked with ``tools/link.py``."""
    root = Path(__file__).resolve().parents[2]
    return root if (root / "engine" / "Cargo.toml").is_file() else None


def _rust(module: Path) -> Path | None:
    """The folder of the Rust that ``module`` is compiled from, if it is among the
    files of its repository: the highest one, where all its pieces are."""
    near = reversed(module.resolve().parents[:3])
    return next((folder for folder in near if (folder / "Cargo.toml").is_file()), None)


def _stamps(pieces: set[str], folder: Path | None) -> dict[str, str]:
    """The stamp that each of ``pieces`` has now: that of the shared engine that is
    installed, or better that of the code, where there is code."""
    now = {}
    try:
        now = {name: code for name, _, code in importlib.import_module(SHARED.module).pieces()}
    except Exception:  # it has its own report
        pass
    root = linked()
    for rust in (root / "engine" if root else None, folder):
        for path in [rust / "Cargo.toml", *rust.glob("*/Cargo.toml")] if rust else []:
            name = tomllib.loads(path.read_text(encoding="utf-8")).get("package", {}).get("name")
            if name in pieces:
                now[name] = stamp.of(path.parent)
    return now

# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""Rust and the compiled engine, for the tests that need them. Without them they
say they were not done."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ENGINE = Path(__file__).resolve().parents[1] / "engine"
COMPILE = "maturin develop --release --skip-install -m engine/python/Cargo.toml"


def cargo(*order: str) -> subprocess.CompletedProcess:
    """Run cargo in ``engine/`` with the versions of ``Cargo.lock`` and no others."""
    program = shutil.which("cargo")
    if program is None:
        pytest.skip("there is no Rust in this computer, or it is not in the path")
    return subprocess.run([program, *order, "--locked"], cwd=ENGINE, capture_output=True, encoding="utf-8",
                          errors="replace", stdin=subprocess.DEVNULL,
                          # the door to Python is compiled for the one that is running
                          env={**os.environ, "PYO3_PYTHON": sys.executable})


def engine():
    """The engine as Python sees it."""
    if not list((ENGINE / "python" / "ogr3d_engine").glob("_native.*")):
        pytest.skip(f"the engine is not compiled. To compile it: {COMPILE}")
    import ogr3d_engine

    return ogr3d_engine


def program(piece: str = "ogr3d-cli", example: str = "") -> Path:
    """The engine from the command line, another program of the engine, or a small one
    that a piece has for its tests, compiled now if it has changed."""
    done = cargo("build", "-p", piece, *(("--example", example) if example else ()), "--message-format", "json")
    assert done.returncode == 0, done.stderr
    said = [json.loads(line) for line in done.stdout.splitlines()]
    return Path(next(one["executable"] for one in said if one.get("executable")))

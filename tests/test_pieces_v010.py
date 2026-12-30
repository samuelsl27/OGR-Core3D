# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T16; RF-22, RF-23): which piece of the engine may use which,
and none reaches Python but those that the list names."""
from __future__ import annotations

from pathlib import Path

import _layers
from _trees import tree

ROOT = Path(__file__).resolve().parents[1]
LIST = 'python = ["p-door"]\n[uses]\np-low = []\np-high = ["p-low"]\np-door = ["p-high", "p-low"]\n'
WORKSPACE = ('[workspace]\nmembers = ["low", "high", "door"]\n[workspace.dependencies]\n'
             'p-low = { path = "low" }\nrenamed = { path = "high", package = "p-high" }\n')
LOCK = {"p-low": [], "p-high": ["p-low"], "p-door": ["p-high", "p-low", "pyo3"], "pyo3": ["pyo3-ffi"], "pyo3-ffi": []}


def _found(low="", high="[dependencies]\np-low.workspace = true\n", list_=LIST, lock=LOCK) -> list:
    """What is found in a small engine of three pieces, with some change."""
    door = "[dependencies]\np-low = { path = '../low' }\nrenamed.workspace = true\npyo3 = '1'\n"
    pieces = {f"engine/{name}/Cargo.toml": f'[package]\nname = "p-{name}"\n{uses}'
              for name, uses in (("low", low), ("high", high), ("door", door))}
    locked = "".join(f'[[package]]\nname = "{name}"\nversion = "1.0.0"\ndependencies = {uses}\n'
                     for name, uses in lock.items())
    with tree({"engine/Cargo.toml": WORKSPACE, "engine/pieces.toml": list_, "engine/Cargo.lock": locked, **pieces}) as root:
        return _layers.pieces(root)


class TestPieces:
    def test_this_repository(self):
        found = _layers.pieces(ROOT)
        assert not found, found

    def test_a_good_one(self):
        assert _found() == []

    def test_one_that_is_not_allowed_is_named_however_it_is_asked_for(self):
        for uses in ("[dependencies]\nrenamed.workspace = true\n", "[dependencies]\np-high = { path = '../high' }\n",
                     "[build-dependencies]\np-high = { path = '../high' }\n",
                     "[dev-dependencies]\nx = { path = '../high', package = 'p-high' }\n",
                     "[target.'cfg(windows)'.dependencies]\np-high.path = '../high'\n"):
            assert _found(low=uses) == ["engine/low/Cargo.toml: p-low uses p-high, and pieces.toml does not let it"], uses

    def test_a_piece_and_the_list_have_to_agree(self):
        assert _found(list_=LIST.replace('p-high = ["p-low"]\n', "")) == ["engine/pieces.toml: p-high is not there"]
        assert _found(list_=LIST + "p-old = []\n") == ["engine/pieces.toml: there is no piece p-old"]

    def test_one_that_reaches_python_through_a_library(self):
        lock = {**LOCK, "p-high": ["p-low", "some-library 1.0.0"], "some-library": ["pyo3-ffi"]}
        assert _found(lock=lock) == ["p-high reaches Python: p-high > some-library > pyo3-ffi"]

    def test_one_that_asks_for_python_itself(self):
        found = _found(lock={**LOCK, "p-low": ["pyo3"]})
        assert found == ["p-low reaches Python: p-low > pyo3 > pyo3-ffi",
                         "p-high reaches Python: p-high > p-low > pyo3 > pyo3-ffi"], found

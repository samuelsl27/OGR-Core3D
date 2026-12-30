# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""What a program may use of this repository, with ``promised.toml``, which says it.

The rest can change without warning. The list is written by hand and goes in the
package, so that a program can look at it with nothing but what it has installed.
"""
from __future__ import annotations

import tomllib
from pathlib import Path
from typing import NamedTuple

__all__ = ["Promised", "load"]


class Promised(NamedTuple):
    """For each name, in full, what it is: what it takes, what it gives and its
    errors. In ``rust``, the first part of a name is the piece of the engine."""

    python: dict[str, str]
    rust: dict[str, str]


def load() -> Promised:
    """The list of the version that is installed."""
    data = tomllib.loads(Path(__file__).with_name("promised.toml").read_text(encoding="utf-8"))
    return read(data)


def read(data: dict) -> Promised:
    """The list in ``data``, without how its lines are cut."""
    return Promised(*({name: "\n".join(" ".join(line.split()) for line in said.strip().splitlines())
                       for name, said in data[language].items()} for language in Promised._fields))

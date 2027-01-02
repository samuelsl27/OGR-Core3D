# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""A project of each kind of calculation, to try what reads and writes projects. Their
numbers are made up, and so are their programs: they are not to be calculated.

Each one is made with its script, which looks for the terrain in its own folder. To make
one again, its script is run in a folder that has only the script and the terrain."""
from __future__ import annotations

from pathlib import Path
from typing import NamedTuple

from . import programs
from ..addon import Addon

__all__ = ["ALL", "Example"]


class Example(NamedTuple):
    """An example: the made-up program that it is of, its project, and the script that
    makes it."""

    name: str
    program: Addon
    project: Path
    script: Path


def _made(name: str, program: Addon) -> Example:
    folder = Path(__file__).with_name("made")
    return Example(name, program, folder / (name + program.extension), folder / f"{name}.py")


#: One of each kind of calculation.
ALL: tuple[Example, ...] = (
    _made("slope_stability", programs.SLOPE),
    _made("rockfall", programs.ROCKFALL),
    _made("runout", programs.RUNOUT),
    _made("stress_strain", programs.STRESS),
)

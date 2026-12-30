# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""The tests of OGR-Core3D, with the runner of the suite
(``ogr_core.testing.runner``) pointed at this repository.

    python tests/_runner.py              # everything
    python tests/_runner.py links        # the files whose name contains it
    python tests/_runner.py -k broken    # the tests whose name contains it
    python tests/_runner.py --jobs 4     # in four processes

The engine has to be compiled before, and again when its code changes. A test
says so, and with which order.

Each run ends saying whether it is good to publish, and why not.

OGR Core is here for its runner and its leak check only. It is installed from
the tag that the ``test`` extra of ``core/pyproject.toml`` asks for, and a run
on any other version is refused.
"""
from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path

_TESTS = Path(__file__).resolve().parent
_ROOT = _TESTS.parent
# This tree first, before an installed copy can answer for it.
sys.path[:0] = [str(_ROOT / folder) for folder in ("core", "gui", "engine/python")]

from ogr3d_core.checks import verdict  # noqa: E402
from ogr3d_gui import testing  # noqa: E402

#: The packages this repository contains, and the one it takes its runner from.
OWN = ("ogr3d_core", "ogr3d_engine", "ogr3d_gui")
SHARED = ("ogr_core",)
#: The name this repository's durations are kept under on the machine.
LABEL = "ogr-core3d"


def pinned() -> dict:
    """``{"ogr_core": version}``, from the tag in ``core/pyproject.toml``.

    The tag is written in full (``@refs/tags/v0.2.39``), so that a branch with
    the same name can never answer for it."""
    data = tomllib.loads((_ROOT / "core" / "pyproject.toml").read_text(encoding="utf-8"))
    for wanted in data["project"]["optional-dependencies"]["test"]:
        found = re.fullmatch(r"ogr-core @ git\+https://\S+@refs/tags/v(\d+\.\d+\.\d+)", wanted)
        if found:
            return {"ogr_core": found.group(1)}
    return {}


def config() -> dict:
    return {"own": OWN, "shared": SHARED, "pinned": pinned(), "label": LABEL, **testing.config()}


if __name__ == "__main__":
    if not pinned():
        print("core/pyproject.toml does not ask for ogr-core by a tag in its 'test' extra: "
              "there is nothing to check the runner's core against.")
        sys.exit(2)
    sys.exit(verdict.cli(_TESTS, **config()))

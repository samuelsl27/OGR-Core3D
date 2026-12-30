# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""The end of every run of the tests: whether it is good to publish, and why not.

A green run can be a part of the tests, or one where something could not be done
on this computer. Both are useful, and neither is good to publish. A test that
cannot be done says it with ``pytest.skip(reason)``.
"""
from __future__ import annotations

import argparse
import dataclasses
import os
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path

from ..engines import linked

__all__ = ["cli"]

#: The folder where each process of a run writes what it could not do.
_FOLDER = "OGR3D_NOT_DONE"


def cli(tests_dir: Path, argv: Sequence[str] | None = None, **config: object) -> int:
    """The runner of the suite (``ogr_core.testing.runner.cli``, with its options and
    its answer), and then the verdict."""
    from ogr_core.testing import runner

    argv = list(sys.argv[1:] if argv is None else argv)
    config["hooks"] = _watching(config.get("hooks") or runner.Hooks())
    options = argparse.ArgumentParser(add_help=False)
    options.add_argument("--jobs", "-j")
    for only in ("--child", "--write-slow-list"):
        options.add_argument(only, nargs="?", const="", dest="no_verdict")
    options.add_argument("--list", action="store_const", const="", dest="no_verdict")
    known, others = options.parse_known_args(argv)
    if known.no_verdict is not None:
        return runner.cli(tests_dir, argv, **config)
    if runner.dev_core_run():  # inherited from the run that started this one
        others.append("--dev-core")

    before = os.environ.get(_FOLDER)
    with tempfile.TemporaryDirectory(prefix="ogr3d_not_done_") as folder:
        os.environ[_FOLDER] = folder
        try:
            code = runner.cli(tests_dir, argv, **config)
        finally:
            if before is None:
                del os.environ[_FOLDER]
            else:
                os.environ[_FOLDER] = before
        not_done = {line for path in Path(folder).iterdir() for line in path.read_text("utf-8").splitlines()}
    reasons = ["something failed"] if code else []
    if others:
        reasons.append("it was not the whole suite as it is: " + " ".join(others))
    shared = linked()
    if shared and not Path(tests_dir).resolve().is_relative_to(shared):
        reasons.append("the shared repository is linked: it is used from its folder, and not from its tag")
    reasons += [f"not done: {reason}" for reason in sorted(not_done)]
    print("\nDO NOT PUBLISH:" if reasons else "\nGOOD TO PUBLISH: all of it ran, and all of it passed")
    for reason in reasons:
        print(f"  - {reason}")
    return code


def _watching(hooks):
    """``hooks`` that, besides, write down each test that says it cannot be done."""
    def before_run() -> None:
        import pytest  # the one of the runner, which has just put it there

        skip = pytest.skip

        def noted(reason: str = "") -> None:
            # a file for each process: two that write in the same one lose lines
            with open(Path(os.environ[_FOLDER], str(os.getpid())), "a", encoding="utf-8") as notes:
                notes.write(" ".join(reason.split()) + "\n")
            skip(reason)

        pytest.skip = noted
        if hooks.before_run is not None:
            hooks.before_run()

    return dataclasses.replace(hooks, before_run=before_run)

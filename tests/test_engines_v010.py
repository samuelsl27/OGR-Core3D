# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T26; RF-14): an engine that is right, one that is missing, one
of another version and one compiled from other code are told apart. With made-up
engines, which are packages of Python that answer the same."""
from __future__ import annotations

import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

import _rust
from _trees import tree, write
from ogr3d_core import __version__, engines, stamp
from ogr3d_core.engines import Engine, Problem

ROOT = Path(__file__).resolve().parents[1]
ANSWERS = "def version():\n    return {!r}\n\n\ndef pieces():\n    return {!r}\n"
WANTED = Engine("Made-up engine", "made_up_engine", "2.0.1")


@contextmanager
def installed(text: str | None, where: str = "made_up_engine", files: dict | None = None):
    """A folder where Python finds ``made_up_engine``, with ``text`` in it, or with
    nothing. After it, Python is as it was."""
    with tree({"nothing": "", **(files or {})}) as root:
        if text is not None:
            write(root, {f"{where}/__init__.py": text})
        path = str((root / where).parent)
        sys.path.insert(0, path)
        try:
            yield root
        finally:
            sys.path.remove(path)
            sys.modules.pop("made_up_engine", None)
            sys.path_importer_cache.pop(path, None)


def _check(text: str | None):
    with installed(text):
        return engines.check(WANTED)


class TestCheck:
    def test_the_one_expected(self):
        for version in ("2.0.1", "2.0.1-dev.0"):
            wanted = WANTED._replace(version=version.replace("-dev.", ".dev"))
            with installed(ANSWERS.format(version, [("made-up", version, "1"), ("ogr3d-base", __version__, "")][:1])):
                said = engines.check(wanted)
            assert said == (wanted, None, wanted.version, wanted.version, "", None), said

    def test_the_one_of_this_repository(self):
        _rust.engine()
        said = engines.check(engines.SHARED)
        assert (said.problem, said.found, said.folder) == (None, __version__, ROOT / "engine"), said

    def test_it_does_not_bring_numpy(self):
        _rust.engine()
        order = (f"import sys; sys.path[:0] = {[str(ROOT / one) for one in ('core', 'engine/python')]!r}; "
                 "from ogr3d_core import engines; print(engines.check(engines.SHARED).problem, 'numpy' in sys.modules)")
        done = subprocess.run([sys.executable, "-c", order], capture_output=True, encoding="utf-8")
        assert done.stdout.split() == ["None", "False"], done  # it takes longer than the rest of the window

    def test_one_that_is_not_there(self):
        said = _check(None)
        assert (said.problem, said.expected, said.found) == (Problem.MISSING, "2.0.1", ""), said
        assert "made_up_engine" in said.detail and said.folder is None, said

    def test_one_that_does_not_load(self):
        for text, detail in (("raise OSError('a library is missing')", "a library is missing"),
                             ("raise RuntimeError", "RuntimeError"), ("x = 1", "version")):
            said = _check(text)
            assert said.problem is Problem.MISSING and detail in said.detail, (text, said)

    def test_one_of_another_version(self):
        said = _check(ANSWERS.format("2.0.0", []))
        assert (said.problem, said.expected, said.found) == (Problem.VERSION, "2.0.1", "2.0.0"), said

    def test_one_with_another_version_of_the_shared_code(self):
        said = _check(ANSWERS.format("2.0.1", [("made-up", "2.0.1", "1"), ("ogr3d-base", "0.0.9", "2")]))
        assert (said.problem, said.expected, said.found) == (Problem.SHARED, __version__, "0.0.9"), said


class TestCode:
    def test_shared_code_that_has_changed(self):
        now = stamp.of(ROOT / "engine" / "base")
        for code, problem, detail in ((now, None, ""), ("0" * 16, Problem.CODE, "ogr3d-base")):
            said = _check(ANSWERS.format("2.0.1", [("ogr3d-base", __version__, code)]))
            assert (said.problem, said.detail) == (problem, detail), said

    def test_installed_it_is_compared_with_the_shared_engine_that_is_installed(self):
        _rust.engine()
        now = {name: code for name, _, code in _rust.engine().pieces()}["ogr3d-base"]
        with mock.patch.object(engines, "linked", lambda: None):
            for code, problem in ((now, None), ("0" * 16, Problem.CODE)):
                said = _check(ANSWERS.format("2.0.1", [("ogr3d-base", __version__, code)]))
                assert said.problem is problem, said

    def test_its_own_code_has_changed(self):
        crate = '[package]\nname = "made-up"\n'
        files = {"engine/Cargo.toml": "[workspace]\n", "engine/python/Cargo.toml": "", "engine/one/Cargo.toml": crate,
                 "engine/one/build.rs": "", "engine/one/src/lib.rs": "// one\n"}
        with tree({"Cargo.toml": crate, "build.rs": "", "src/lib.rs": "// one\n"}) as same:
            now = stamp.of(same)
        for code, problem in ((now, None), ("0" * 16, Problem.CODE)):
            with installed(ANSWERS.format("2.0.1", [("made-up", "2.0.1", code)]),
                           "engine/python/made_up_engine", files) as root:
                said = engines.check(WANTED)
            assert (said.problem, said.folder) == (problem, root / "engine"), said

    def test_not_compiled_yet(self):
        with installed("from . import _native", "engine/python/made_up_engine", {"engine/Cargo.toml": ""}) as root:
            said = engines.check(WANTED)
        assert (said.problem, said.folder) == (Problem.MISSING, root / "engine"), said


class TestLinked:
    def test_here_it_is_and_installed_it_is_not(self):
        assert engines.linked() == ROOT
        files = {path.relative_to(ROOT / "core").as_posix(): path.read_bytes()
                 for path in (ROOT / "core" / "ogr3d_core").glob("*.py")}
        with tree({f"site-packages/{name}": data for name, data in files.items()}) as root:
            done = subprocess.run([sys.executable, "-c", "from ogr3d_core import engines; print(engines.linked())"],
                                  cwd=root / "site-packages", capture_output=True, encoding="utf-8")
        assert done.stdout.strip() == "None", done

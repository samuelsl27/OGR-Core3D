# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T1; RF-19): the core asks for OGR Core by its tag, which is
written once, the runner refuses any other, and the units load nothing else."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

from _trees import tree

ROOT = Path(__file__).resolve().parents[1]
ASKED = (ROOT / "core" / "pyproject.toml").read_text(encoding="utf-8")
TAG = re.compile(r"@refs/tags/v\d+\.\d+\.\d+")
PASSES = "class TestIt:\n    def test_one(self):\n        assert True\n"

#: Loads the units where none of the libraries that OGR Core brings can be loaded,
#: and writes which of them were asked for.
LOADER = """
import json, sys
others, tried = json.loads(sys.argv[1]), []
class Nothing:
    def find_spec(self, name, path=None, target=None):
        if name.split(".")[0] in others:
            tried.append(name)
            raise ModuleNotFoundError(f"no {name} here", name=name)
sys.meta_path.insert(0, Nothing())
MODULE
print(json.dumps(tried))
"""
OTHERS = ["numpy", "scipy", "shapely", "ezdxf", "h5py", "reportlab", "fontTools", "pyparsing", "PIL", "PySide6"]


def _run(asked: str) -> subprocess.CompletedProcess:
    """The runner of this repository, in a small one whose core asks for ``asked``."""
    files = {path.relative_to(ROOT).as_posix(): path.read_bytes() for folder in ("core", "gui", "engine/python")
             for path in (ROOT / folder).rglob("*.py")}
    with tree({**files, "core/pyproject.toml": asked, "tests/test_a.py": PASSES,
               "tests/_runner.py": (ROOT / "tests" / "_runner.py").read_bytes()}) as root:
        return subprocess.run([sys.executable, str(root / "tests" / "_runner.py")], capture_output=True,
                              encoding="utf-8", stdin=subprocess.DEVNULL)


def _tried(module: str) -> list[str]:
    done = subprocess.run([sys.executable, "-c", LOADER.replace("MODULE", module), json.dumps(OTHERS)],
                          capture_output=True, encoding="utf-8", stdin=subprocess.DEVNULL)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


class TestAskedFor:
    def test_by_its_tag_with_the_core_and_not_only_for_the_tests(self):
        data = tomllib.loads(ASKED)["project"]
        assert [wanted.split(" ")[0] for wanted in data["dependencies"]] == ["ogr-core"]
        assert TAG.search(data["dependencies"][0]), data["dependencies"]
        # the order that prepares the repository names it
        assert data["optional-dependencies"] == {"test": []}

    def test_the_runner_takes_that_one(self):
        done = _run(ASKED)
        assert done.returncode == 0 and "GOOD TO PUBLISH" in done.stdout, done.stdout + done.stderr

    def test_the_runner_refuses_another(self):
        done = _run(TAG.sub("@refs/tags/v0.0.1", ASKED))
        assert done.returncode != 0 and "this repository pins 0.0.1" in done.stdout + done.stderr, done.stdout

    def test_the_runner_refuses_a_branch_or_nothing(self):
        for asked in (TAG.sub("@main", ASKED), re.sub(r'"ogr-core @[^"]*"', "", ASKED)):
            assert asked != ASKED
            done = _run(asked)
            assert done.returncode == 2 and "by a tag" in done.stdout, done.stdout + done.stderr


class TestUnits:
    def test_they_load_no_other_library(self):
        assert _tried("import ogr_core.units") == []

    def test_one_that_does_is_seen(self):
        assert _tried("try:\n    import scipy.optimize\nexcept ImportError:\n    pass") == ["scipy"]

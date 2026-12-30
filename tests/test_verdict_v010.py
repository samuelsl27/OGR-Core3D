# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T8; RF-27, RF-30): each run ends saying whether it is good
to publish, and why not. On small suites made here, in processes of their own."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from _trees import tree, write

ROOT = Path(__file__).resolve().parents[1]
RUNNER = """
import sys
from pathlib import Path
sys.path.insert(0, CORE)
from ogr3d_core.checks import verdict
sys.exit(verdict.cli(Path(__file__).resolve().parent))
"""
PASSES = "class TestIt:\n    def test_one(self):\n        assert True\n"
FAILS = PASSES.replace("True", "False")
NOT_DONE = "import pytest\n" + PASSES.replace("assert True", "pytest.skip('there is no {}')")


def _run(files: dict, *options: str, linked: bool = False) -> tuple[int, list[str]]:
    """The code and the verdict, line by line, of a run of a small suite."""
    core = {f"installed/{path.relative_to(ROOT / 'core').as_posix()}": path.read_bytes()
            for path in (ROOT / "core" / "ogr3d_core").rglob("*.py")}
    with tree({**core, **{f"tests/test_{name}.py": text for name, text in files.items()}}) as root:
        used = ROOT / "core" if linked else root / "installed"
        write(root, {"tests/_runner.py": RUNNER.replace("CORE", repr(str(used)))})
        done = subprocess.run([sys.executable, str(root / "tests" / "_runner.py"), *options],
                              capture_output=True, stdin=subprocess.DEVNULL)
    lines = done.stdout.decode("utf-8").splitlines()
    starts = [n for n, line in enumerate(lines) if line.startswith(("GOOD TO PUBLISH", "DO NOT PUBLISH"))]
    assert len(starts) <= 1, lines
    return done.returncode, [line.strip() for line in lines[starts[0]:]] if starts else []


class TestVerdict:
    def test_a_whole_green_run_is_good(self):
        for options in ((), ("--jobs", "2"), ("-j2",)):
            code, said = _run({"a": PASSES, "b": PASSES}, *options)
            assert code == 0 and len(said) == 1 and said[0].startswith("GOOD TO PUBLISH"), (options, said)

    def test_a_part_of_it_is_not(self):
        for options in (("a",), ("-k", "one"), ("a", "--jobs", "2")):
            code, said = _run({"a": PASSES, "b": PASSES}, *options)
            assert code == 0 and said[0] == "DO NOT PUBLISH:", (options, said)
            assert len(said) == 2 and options[0] in said[1], (options, said)

    def test_something_not_done_is_not(self):
        suite = {"a": NOT_DONE.format("history"), "b": NOT_DONE.format("Rust"), "c": PASSES}
        for options in ((), ("--jobs", "3")):
            code, said = _run(suite, *options)
            assert code == 0, said
            assert said == ["DO NOT PUBLISH:", "- not done: there is no Rust", "- not done: there is no history"], said

    def test_a_failure_is_not(self):
        for options in ((), ("--jobs", "2")):
            code, said = _run({"a": PASSES, "b": FAILS}, *options)
            assert code == 1 and said == ["DO NOT PUBLISH:", "- something failed"], (options, said)

    def test_the_shared_repository_linked_is_not(self):
        code, said = _run({"a": PASSES}, linked=True)
        assert code == 0 and len(said) == 2 and "is linked" in said[1], said

    def test_all_the_reasons_are_said(self):
        code, said = _run({"a": FAILS, "ab": NOT_DONE.format("Rust")}, "a")
        assert code == 1 and len(said) == 4, said

    def test_a_list_has_no_verdict(self):
        assert _run({"a": PASSES}, "--list") == (0, [])

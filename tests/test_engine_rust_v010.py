# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T9; RF-1): the tests that the pieces of the engine carry,
in Rust, run from here with the others."""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

from _rust import cargo

ROOT = Path(__file__).resolve().parents[1]


class TestRust:
    def test_the_tests_of_the_pieces(self):
        done = cargo("test", "--workspace", "--no-fail-fast")
        assert done.returncode == 0, done.stdout[-4000:] + done.stderr[-4000:]
        ran = sum(int(n) for n in re.findall(r"test result: ok\. (\d+) passed", done.stdout))
        assert ran > 0, "cargo ran no test"

    def test_without_rust_they_count_as_not_done(self):
        places = os.environ["PATH"].split(os.pathsep)
        path = os.pathsep.join(p for p in places if not any(Path(p, "cargo" + e).is_file() for e in ("", ".exe")))
        done = subprocess.run([sys.executable, str(ROOT / "tests" / "_runner.py"), "engine_rust", "-k", "of_the_pieces"],
                              capture_output=True, encoding="utf-8", stdin=subprocess.DEVNULL,
                              env={**os.environ, "PATH": path})
        assert done.returncode == 0, done.stdout
        assert "Passed: 0    Failed: 0    Skipped: 1" in done.stdout, done.stdout
        assert "- not done: there is no Rust" in done.stdout, done.stdout

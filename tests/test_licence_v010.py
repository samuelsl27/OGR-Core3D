# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T2; RF-26): every file of code or configuration starts
with the two lines of the suite."""
from __future__ import annotations

from pathlib import Path

from _trees import repository, tree
from ogr3d_core.checks import licence

ROOT = Path(__file__).resolve().parents[1]
HASH = "\n".join("# " + line for line in licence.LINES) + "\n"
SLASH = "\n".join("// " + line for line in licence.LINES) + "\n"


class TestLicence:
    def test_this_repository(self):
        found = licence.problems(ROOT)
        assert not found, found

    def test_the_two_lines_are_enough(self):
        with tree({"a.py": HASH, "b.rs": SLASH, "c.toml": HASH, ".github/workflows/d.yml": HASH,
                   "e.sh": "#!/bin/sh\n" + HASH, "f.ps1": HASH.replace("\n", "\r\n")}) as root:
            assert licence.problems(root) == []

    def test_each_file_without_them_is_named(self):
        spdx, author = HASH.splitlines()
        with tree({"none.py": "x = 1\n", "half.toml": spdx + "\n", "late.rs": "\n" + SLASH,
                   "other.yml": spdx + "\n" + author.replace("Samuel", "Somebody") + "\n",
                   "empty.py": "", "mark.py": "\ufeff" + HASH, "latin.py": HASH.encode("cp1252"),
                   "good.py": HASH}) as root:
            found = licence.problems(root)
        assert [line.split(":")[0] for line in found] == [
            "empty.py", "half.toml", "late.rs", "latin.py", "mark.py", "none.py", "other.yml"], found

    def test_what_takes_no_comment_or_is_written_by_a_tool_is_left_out(self):
        with tree({"data.json": "{}", "Cargo.lock": "version = 4\n", "README.md": "# x\n", "a.png": b"\0"}) as root:
            assert licence.problems(root) == []

    def test_what_git_ignores_is_left_out(self):
        with repository({".gitignore": "build/\n", "build/x.py": "x = 1\n", "new.py": HASH}, commits=False) as root:
            assert licence.problems(root) == []

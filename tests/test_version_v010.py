# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T15; RF-19): one number of version in all the repository."""
from __future__ import annotations

from pathlib import Path

import ogr3d_core
from _rust import engine
from _trees import commit, git, repository, tree
from ogr3d_core import versions
from ogr3d_core.checks import version

ROOT = Path(__file__).resolve().parents[1]


def _files(rust: str, attr: str, written: str) -> dict:
    """A small repository that says its version in three places."""
    return {"engine/Cargo.toml": f'[workspace.package]\nversion = "{rust}"\n',
            "engine/piece/Cargo.toml": '[package]\nname = "p"\nversion.workspace = true\n',
            "engine/python/pyproject.toml": '[project]\nname = "e"\ndynamic = ["version"]\n[tool.maturin]\n',
            "core/pyproject.toml": '[project]\nname = "c"\ndynamic = ["version"]\n'
                                   '[tool.setuptools.dynamic]\nversion = {attr = "pkg.__version__"}\n',
            "core/pkg/__init__.py": f'__version__ = "{attr}"\n',
            "app/pyproject.toml": f'[project]\nname = "a"\nversion = "{written}"\n'}


class TestVersion:
    def test_this_repository(self):
        found = version.problems(ROOT)
        assert not found, found

    def test_the_compiled_engine_says_it_too(self):
        assert versions.as_python(engine().version()) == ogr3d_core.__version__

    def test_each_language_writes_a_development_version_its_way(self):
        assert versions.as_python("0.2.0-dev.3") == "0.2.0.dev3"
        assert versions.as_python("0.2.0") == "0.2.0"
        with tree(_files("0.2.0-dev.3", "0.2.0.dev3", "0.2.0.dev3")) as root:
            assert version.problems(root) == []

    def test_one_place_that_says_another_is_named(self):
        for files, where in ((_files("0.3.0", "0.2.0", "0.2.0"), "engine/Cargo.toml: 0.3.0"),
                             (_files("0.2.0", "0.2.1", "0.2.0"), "core/pkg/__init__.py: 0.2.1"),
                             (_files("0.2.0", "0.2.0", "0.2.0.dev0"), "app/pyproject.toml: 0.2.0.dev0")):
            with tree(files) as root:
                found = version.problems(root)
            assert len(found) == 1 and where in found[0], (where, found)

    def test_the_tag_has_to_say_it_too(self):
        with repository(_files("0.2.0", "0.2.0", "0.2.0")) as root:
            git(root, "tag", "v0.2.0")
            assert version.problems(root) == []
            git(root, "tag", "v0.3.0")
            assert version.problems(root) == ["tag v0.3.0: 0.3.0, and the repository says 0.2.0"]
        with repository(_files("0.2.0-dev.0", "0.2.0.dev0", "0.2.0.dev0")) as root:
            git(root, "tag", "v0.2.0")
            assert version.problems(root) == ["tag v0.2.0: 0.2.0, and the repository says 0.2.0.dev0"]

    def test_a_number_already_published_is_not_used_again(self):
        with repository(_files("0.2.0", "0.2.0", "0.2.0")) as root:
            git(root, "tag", "v0.2.0")
            commit(root, "more", {"a.md": "x"})
            found = version.problems(root)
        assert len(found) == 1 and "v0.2.0 is already another commit" in found[0], found

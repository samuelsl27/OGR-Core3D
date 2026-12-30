# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T25; RF-18, RF-20): what is promised does not change without
its number of version and its line in CHANGELOG.md."""
from __future__ import annotations

from pathlib import Path

import _promised
import pytest
from _trees import commit, git, repository, tree
from ogr3d_core.checks import history

ROOT = Path(__file__).resolve().parents[1]
FIRST = "## 0.1.0 (2027-01-10)\n\n- Todo es nuevo.\n"


def _state(version: str, promised: str, changes: str) -> dict:
    return {"engine/Cargo.toml": f'[workspace.package]\nversion = "{version}"\n', "CHANGELOG.md": f"# Cambios\n\n{changes}",
            "core/ogr3d_core/promised.toml": f'[python]\n{promised}\n[rust]\n"low::add" = "fn()"\n'}


def _since(version: str, promised: str, changes: str) -> list:
    """What is wrong after changing a repository that has the tag v0.1.0, where
    ``a.one`` and ``a.two`` were promised."""
    with repository(_state("0.1.0", '"a.one" = "() -> int"\n"a.two" = "() -> str"', FIRST)) as root:
        git(root, "tag", "v0.1.0")
        commit(root, "more", _state(version, promised, f"{changes}\n{FIRST}"))
        return _promised.changes(root)


SAME = '"a.one" = "() -> int"\n"a.two" = "() -> str"'
MORE = SAME + '\n"a.three" = "() -> int"'
LESS = '"a.one" = "() -> int"'
OTHER = '"a.one" = "(x: int) -> int"\n"a.two" = "() -> str"'


class TestChanges:
    def test_this_repository(self):
        if history.missing(ROOT):
            pytest.skip(history.missing(ROOT))
        found = _promised.changes(ROOT)
        assert not found, "\n".join(found)

    def test_without_any_tag_all_of_it_is_new(self):
        with repository(_state("0.1.0-dev.0", SAME, "## 0.1.0 (en desarrollo)\n\n- Todo es nuevo.\n")) as root:
            assert _promised.changes(root) == []
        with repository(_state("0.1.0-dev.0", SAME, "")) as root:
            assert _promised.changes(root) == ["CHANGELOG.md has nothing about 0.1.0"]

    def test_the_same_list(self):
        assert _since("0.1.1-dev.0", SAME, "## 0.1.1 (en desarrollo)\n\n- Un arreglo.\n") == []

    def test_something_more(self):
        part = "## 0.1.1 (en desarrollo)\n\n- Nuevo: `a.three`, para\n  contar.\n"
        assert _since("0.1.1-dev.0", MORE, part) == []
        assert _since("0.1.1-dev.0", MORE, "## 0.1.1 (en desarrollo)\n\n- Algo.\n") == [
            "a.three is new since v0.1.0, and CHANGELOG.md does not say it in 0.1.1"]
        assert "a.three is new since v0.1.0: the version cannot be 0.1.0 any more" in _since("0.1.0", MORE, "")[0]

    def test_something_less_or_changed(self):
        for promised, name, what in ((LESS, "a.two", "is not there"), (OTHER, "a.one", "is not the same")):
            line = f"## 0.2.0 (en desarrollo)\n\n- `{name}` cambia. **Qué hay que hacer:** nada.\n"
            assert _since("0.2.0-dev.0", promised, line) == []
            # the third number is not enough
            assert _since("0.1.1-dev.0", promised, line.replace("0.2.0", "0.1.1")) == [
                f"{name} {what} since v0.1.0: the version has to be 0.2.0 or later, and it is 0.1.1"]
            # nor is a line that does not say what to do, or that says it of another thing
            for bad in (f"- `{name}` cambia.\n", f"- `{name}` cambia. **Qué hay que hacer:**\n",
                        f"- `{name}` cambia.\n- Otra cosa. **Qué hay que hacer:** nada.\n"):
                assert _since("0.2.0-dev.0", promised, f"## 0.2.0 (en desarrollo)\n\n{bad}") == [
                    f"{name} {what} since v0.1.0, and CHANGELOG.md does not say in 0.2.0 what each program has to do"], bad

    def test_the_line_has_to_be_in_the_part_of_this_version(self):
        found = _since("0.3.0-dev.0", LESS, "## 0.3.0 (en desarrollo)\n\n- Algo.\n\n"
                                            "## 0.2.0 (2027-02-01)\n\n- `a.two` se va. **Qué hay que hacer:** nada.\n")
        assert len(found) == 1 and "in 0.3.0" in found[0], found

    def test_a_version_that_is_finished_does_not_say_that_it_is_not(self):
        assert _since("0.1.1", SAME, "## 0.1.1 (en desarrollo)\n\n- Un arreglo.\n") == [
            "CHANGELOG.md says that 0.1.1 is \"en desarrollo\", and the code says that it is not"]
        assert _since("0.1.1-dev.0", SAME, "## 0.1.1 (2027-02-01)\n\n- Un arreglo.\n") == [
            "CHANGELOG.md does not say that 0.1.1 is \"en desarrollo\", and the code says that it is"]

    def test_the_last_tag_is_the_highest_of_those_behind(self):
        with repository(_state("0.9.0", SAME, FIRST)) as root:
            git(root, "tag", "v0.9.0")
            commit(root, "ten", _state("0.10.0", LESS, FIRST))
            git(root, "tag", "v0.10.0")
            git(root, "tag", "other")
            assert _promised.last_tag(root) == "v0.10.0"

    def test_without_history_it_is_not_done(self):
        with tree({"a.md": "x"}) as root:
            assert history.missing(root)

# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T7; RF-27): nothing that cannot be public is in what git
keeps: old versions, names of files, messages, signatures, branches and tags."""
from __future__ import annotations

from functools import cache
from pathlib import Path

import pytest
from _trees import commit, git, repository, tree
from ogr3d_core.checks import history, names

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = names.sample()
FORBIDDEN = "forbidden name: " + SAMPLE.lower()
SOMEONE = "someone" + "@example.org"


@cache
def _all_cases() -> tuple[list, list, str]:
    """``(problems, warnings, first commit)`` of a repository with every case in
    it, each in a place of its own. One for all the tests: git is slow to start."""
    with repository({"docs/a.md": "x\n" + SAMPLE + "\n", SAMPLE + ".md": "the same text", "a.bin": b"\0\1"}) as root:
        first = git(root, "rev-parse", "--short", "HEAD").strip()
        (root / (SAMPLE + ".md")).rename(root / "renamed.md")
        commit(root, "clean\n\nas in " + SAMPLE, {"docs/a.md": "x\n"})
        git(root, "commit", "-q", "--allow-empty", "-m", "x", "--author", f"Somebody <{SOMEONE}>")
        git(root, "checkout", "-q", "-b", "dev/" + SAMPLE)
        commit(root, "more", {"b.md": SAMPLE})
        git(root, "checkout", "-q", "main")
        git(root, "tag", SAMPLE + "-1")
        git(root, "tag", "-a", "v1", "-m", "for " + SAMPLE)
        return history.problems(root), history.warnings(root), first


def _one(*parts: str) -> None:
    found = _all_cases()[0]
    assert len([line for line in found if all(part in line for part in parts)]) == 1, (parts, found)


class TestHistory:
    def test_this_repository(self):
        reason = history.missing(ROOT)
        if reason:
            pytest.skip(reason)
        found, warned = history.problems(ROOT), history.warnings(ROOT)
        assert not found, found
        if warned:
            pytest.skip("; ".join(warned))

    def test_a_clean_one(self):
        with repository({"a.md": "x"}) as root:
            git(root, "tag", "-a", "v1", "-m", "one")
            assert history.missing(root) == ""
            assert history.problems(root) == [] and history.warnings(root) == []

    def test_what_was_deleted_is_still_there(self):
        _one("docs/a.md:2: " + FORBIDDEN, "history", _all_cases()[2])

    def test_the_old_name_of_a_file(self):
        _one(SAMPLE + ".md: forbidden name in its name", "history")

    def test_a_message_and_a_signature(self):
        _one("commit", "message", FORBIDDEN)
        _one("signature", "address: " + SOMEONE)

    def test_a_branch_and_what_is_only_in_it(self):
        _one("branch: ", FORBIDDEN)
        _one("b.md:1: " + FORBIDDEN, "history")

    def test_a_tag_and_its_message(self):
        _one("tag: ", FORBIDDEN)
        _one("tag v1", "message", FORBIDDEN)

    def test_and_nothing_else(self):
        found = _all_cases()[0]
        assert len(found) == 8, found

    def test_a_file_whose_data_cannot_be_read_is_warned(self):
        warned = _all_cases()[1]
        assert len(warned) == 1 and "a.bin" in warned[0], warned

    def test_without_the_history_it_says_so(self):
        with tree({"a.md": "x"}) as root:
            assert "git" in history.missing(root)
        with repository({"a.md": "x"}) as root:
            commit(root, "two", {"a.md": "y"})
            git(root, "clone", "-q", "--depth", "1", root.as_uri(), "short")
            assert "history" in history.missing(root / "short")

    def test_a_folder_inside_a_repository_is_not_one(self):
        with tree({"sub/a.md": "x"}) as root:
            git(root, "init", "-q")
            assert history.missing(root / "sub")

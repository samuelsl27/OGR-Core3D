# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T4 to T7; RF-27, RF-29): nothing that cannot be public.

What must be found is written here in pieces: this file is searched too.
"""
from __future__ import annotations

from pathlib import Path

import pytest
from _trees import tree
from ogr3d_core.checks import public

ROOT = Path(__file__).resolve().parents[1]
AT = "@"
BACK = "\\"


class TestByItsShape:
    def test_this_repository(self):
        found = public.problems(ROOT)
        assert not found, found

    def test_all_of_this_repository_could_be_looked_at(self):
        warned = public.warnings(ROOT)
        if warned:
            pytest.skip("; ".join(warned))

    def test_an_address_is_found_with_its_line(self):
        with tree({"docs/a.md": "one\ntwo someone" + AT + "example.org three\n"}) as root:
            found = public.problems(root)
        assert found == ["docs/a.md:2: address: someone" + AT + "example.org"], found

    def test_the_two_anonymous_addresses_are_admitted(self):
        with tree({"a.md": "x" + AT + "users.noreply.github.com, 12+x" + AT + "users.noreply.github.com, "
                           "noreply" + AT + "anthropic.com"}) as root:
            assert public.problems(root) == []

    def test_one_that_only_looks_anonymous_is_not(self):
        for text in ("noreply" + AT + "anthropic.com.example.org", "x" + AT + "noreply.example.org"):
            with tree({"a.md": text}) as root:
                assert len(public.problems(root)) == 1, text

    def test_a_tag_or_an_action_is_not_an_address(self):
        with tree({"a.toml": "OGR-GUI" + AT + "v0.2.11 actions/checkout" + AT + "v7 " + AT + "property a " + AT + " b"}) as root:
            assert public.problems(root) == []

    def test_each_kind_of_path_of_a_computer(self):
        cases = ["C:" + BACK + "Users", "d:" + "/work", "file:///C" + ":/work", "/ho" + "me/someone", "/Us" + "ers/someone",
                 "/mnt/" + "c/work", BACK * 2 + "server" + BACK + "share", "%USER" + "PROFILE%", "App" + "Data"]
        for text in cases:
            with tree({"a.txt": "x\n\n" + text + " y"}) as root:
                found = public.problems(root)
            assert len(found) == 1 and found[0].startswith("a.txt:3: path of a computer: "), (text, found)

    def test_what_is_not_a_path_of_a_computer(self):
        fine = r"https://example.org/x  http://a/b  a:b  n: 3/4  \d\w  50 % and 60 %  {c" + ":/>3}  %s" + "%d  docs/us" + "ers/x"
        with tree({"a.py": fine}) as root:
            assert public.problems(root) == []

    def test_the_name_of_a_file_or_a_folder_counts(self):
        with tree({"by someone" + AT + "example.org/a.txt": "x"}) as root:
            found = public.problems(root)
        assert found == ["by someone" + AT + "example.org/a.txt: address in its name: someone" + AT + "example.org"], found

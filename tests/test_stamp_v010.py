# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T10; RF-2): the stamp of the code of a piece. The same
folder and the same stamp are in ``engine/base/tests/stamp.rs``."""
from __future__ import annotations

from _trees import tree, write
from ogr3d_core import stamp

PIECE = {"Cargo.toml": "[package]\nname = \"p\"\n", "build.rs": "fn main() {}\n",
         "src/lib.rs": "mod a;\n", "src/a/mod.rs": "// años\n"}
STAMP = "4366775c0f35a8a4"


class TestStamp:
    def test_the_count_is_the_published_one(self):
        # the first test values of RFC 9923
        for text, wanted in ((b"", "cbf29ce484222325"), (b"a", "af63dc4c8601ec8c"), (b"foobar", "85944171f73967e8")):
            assert stamp.count(text) == wanted

    def test_the_same_as_in_rust(self):
        with tree(PIECE) as root:
            assert stamp.of(root) == STAMP, stamp.of(root)

    def test_line_ends_do_not_count(self):
        with tree({name: text.replace("\n", "\r\n") for name, text in PIECE.items()}) as root:
            assert stamp.of(root) == STAMP

    def test_a_letter_a_name_or_a_new_file_count(self):
        for change in ({"src/lib.rs": "mod b;\n"}, {"src/b.rs": ""}, {"Cargo.toml": "[package]\nname = \"q\"\n"}):
            with tree(PIECE) as root:
                write(root, change)
                assert stamp.of(root) != STAMP, change
        moved = {("src/b.rs" if name == "src/a/mod.rs" else name): text for name, text in PIECE.items()}
        with tree(moved) as root:
            assert stamp.of(root) != STAMP

    def test_the_tests_and_what_is_compiled_do_not(self):
        with tree({**PIECE, "tests/x.rs": "x", "target/a.rs": "x", "src/notes.txt": "x"}) as root:
            assert stamp.of(root) == STAMP

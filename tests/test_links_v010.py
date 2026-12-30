# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T3; RF-28): no internal link of a document is broken or
leaves the repository."""
from __future__ import annotations

from pathlib import Path

from _trees import repository, tree
from ogr3d_core.checks import links

ROOT = Path(__file__).resolve().parents[1]


def _found(text: str, **more) -> list:
    files = {"docs/a.md": text, "docs/b.md": "# Uno, dos y Ñandú\n\n## Uno, dos y Ñandú\n", "x.txt": "x"}
    with tree({**files, **more}) as root:
        return links.problems(root)


class TestLinks:
    def test_this_repository(self):
        found = links.problems(ROOT)
        assert not found, found

    def test_good_links(self):
        assert _found("[b](b.md) [up](../x.txt) [folder](../docs/) [s](b.md#uno-dos-y-ñandú) "
                      "[second](b.md#uno-dos-y-ñandú-1) [web](https://example.org/none) "
                      "[mail](mailto:x) [here](#propio)\n\n## Propio\n\n[t](b.md \"a title\") [sp](<b.md>)\n") == []

    def test_a_broken_one(self):
        found = _found("first\n\n[no](none.md)\n")
        assert found == ["docs/a.md:3: broken link: none.md"], found

    def test_a_section_that_is_not_there(self):
        assert _found("[no](b.md#tres)") == ["docs/a.md:1: no such section: b.md#tres"]
        assert _found("[no](#tres)") == ["docs/a.md:1: no such section: #tres"]

    def test_one_that_leaves_the_repository(self):
        found = _found("[out](../../other/file.md)")
        assert found == ["docs/a.md:1: leaves the repository: ../../other/file.md"], found

    def test_an_image_and_a_reference_count_too(self):
        found = _found("![i](none.png)\n\n[r]: gone.md\n")
        assert found == ["docs/a.md:1: broken link: none.png", "docs/a.md:3: broken link: gone.md"], found

    def test_the_case_of_the_name_counts(self):
        # it works on Windows and is broken on Linux and on GitHub
        assert _found("[b](B.md)") == ["docs/a.md:1: broken link: B.md"]

    def test_code_is_not_a_link(self):
        assert _found("`[a](none.md)`\n\n```\n[a](none.md)\n# No title\n```\n") == []

    def test_a_file_that_git_ignores_is_not_there_for_others(self):
        with repository({".gitignore": "local.md\n", "local.md": "x", "a.md": "[l](local.md)"}, commits=False) as root:
            assert links.problems(root) == ["a.md:1: broken link: local.md"]

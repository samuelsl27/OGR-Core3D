# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T5; RF-27, RF-29): the forbidden names, known only by
their fingerprints. Every name here is made up."""
from __future__ import annotations

import getpass
import re
from pathlib import Path

from _trees import tree
from ogr3d_core.checks import names, public

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = names.sample()
HALVES = SAMPLE[:5], SAMPLE[5:]


def _list(*entries) -> names.Names:
    return names.Names([names.entry(kind, name) for kind, name in entries])


class TestSample:
    def test_the_sample_is_found_however_it_is_written(self):
        known = names.load()
        for text in (SAMPLE, SAMPLE.upper(), SAMPLE.lower(), "-".join(HALVES), "_".join(HALVES).upper(), " ".join(HALVES),
                     SAMPLE + "7", "7" + SAMPLE, "my" + SAMPLE + "file", "a/" + SAMPLE + ".txt", "«" + SAMPLE + "»"):
            assert known.find("some " + text + " here"), text

    def test_the_check_of_the_repository_finds_it(self):
        with tree({"src/a.py": "x = 1\n# as in " + SAMPLE.upper() + "\n", SAMPLE + "/b.txt": "x"}) as root:
            found = public.problems(root)
        assert len(found) == 2, found
        assert any(line.startswith("src/a.py:2: forbidden name: ") for line in found), found
        assert any(line.startswith(SAMPLE + "/b.txt: forbidden name in its name: ") for line in found), found

    def test_neither_half_is_forbidden(self):
        known = names.load()
        assert not known.find(HALVES[0]) and not known.find(HALVES[1])


class TestKinds:
    def test_anywhere(self):
        known = _list(("anywhere", "bruma"))
        for text in ("bruma", "abrumado", "BRU-MA", "x_bru_ma3"):
            assert known.find(text), text
        # split, it has to start where a word starts
        assert not known.find("abru-ma")

    def test_split_by_a_space_only_if_the_list_says_so(self):
        for text in ("bru ma", "x bru/ma", "bru.ma"):
            assert _list(("anywhere+", "bruma")).find(text), text
            assert not _list(("anywhere", "bruma")).find(text), text
        for text in ("bru, ma", "bru  ma", "abru ma"):
            assert not _list(("anywhere+", "bruma")).find(text), text

    def test_prefix(self):
        known = _list(("prefix", "tolmo"))
        for text in ("tolmo", "Tolmo3D", "tol-mo", "tolmos y"):
            assert known.find(text), text
        for text in ("atolmo", "tolm", "tol mo"):
            assert not known.find(text), text

    def test_word(self):
        known = _list(("word+", "zk3"))
        for text in ("zk3", "ZK-3", "zk 3", "(zk3)", "zk_3.txt"):
            assert known.find(text), text
        for text in ("zk32", "azk3", "zk3d", "zk-32", "zk"):
            assert not known.find(text), text

    def test_numbered(self):
        known = _list(("numbered+", "faro"))
        for text in ("faro", "faro12", "3faro", "Faro 2"):
            assert known.find(text), text
        for text in ("faros", "faro2d", "zafaro"):
            assert not known.find(text), text

    def test_three_pieces(self):
        assert _list(("word", "nube3d")).find("nu-be_3d") and _list(("word+", "nube3d")).find("nu be-3d")

    def test_extension_folder_and_marked(self):
        known = _list(("extension", "qzk"), ("folder", "ladera"), ("marked", "taller"))
        for text in ("a.qzk", "*.QZK)", "ladera/x", "_taller", "../_taller/a"):
            assert known.find(text), text
        for text in ("qzk", "a.qzks", "la ladera", "taller", "un taller/x"):
            assert not known.find(text), text

    def test_accents_do_not_hide_it(self):
        assert _list(("word", "cancion")).find("CANCIÓN")

    def test_what_is_said_is_what_was_written(self):
        assert _list(("word", "zk3")).find("the ZK-3 and zk3") == ["zk-3", "zk3"]


class TestTheList:
    def test_it_holds_only_fingerprints(self):
        text = names.LIST.read_text(encoding="utf-8")
        lines = [line for line in text.splitlines() if line and not line.startswith("#")]
        assert len(lines) > 60, len(lines)
        shape = re.compile(r"(%s)\+? \d+ [0-9a-f]{32}" % "|".join(names.KINDS))
        assert all(shape.fullmatch(line) for line in lines)
        assert lines == sorted(lines, key=names.order), "its order must say nothing"

    def test_nobody_is_in_it(self):
        """All the words of five letters are tried in seconds, so what is personal would
        be told by its fingerprint. The one who runs this is the one that can be known."""
        found = names.load().find(getpass.getuser())
        assert not found, "the list keeps the name of the user of this computer"

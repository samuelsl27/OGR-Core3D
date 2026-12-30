# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""The names that cannot be written in what is published, known only by their
fingerprints.

The list (``forbidden.txt``) keeps the kind, the length and the SHA-256 of each
name, never the name. The list that can be read, and the tool that turns it into
this one, stay with the owner, outside the repository. A fingerprint keeps a name
from being read or searched for; it does not hide it from someone who guesses it,
and all the short ones are tried in seconds. So nothing personal is in the list:
the owner looks for it apart, before anything is published.

A text is read as words of letters and digits, without case or accents. Up to
three of them with one separator between each two are also tried as a single one.
A name split by a hyphen or an underscore is always found, wherever it is split.
Split by a space, a dot or a slash, only if its kind ends in ``+``: two ordinary
words side by side would make some of the names. The kinds say where:

* ``anywhere``: also inside a longer word;
* ``prefix``: at the start of a word, whatever follows;
* ``word``: the whole word;
* ``numbered``: the whole word, with or without digits before or after;
* ``extension``: the whole word, after a dot;
* ``folder``: the whole word, before a slash;
* ``marked``: the whole word, after an underscore.

It comes from the check of the Block programs (``ogr_coreblock.testing.rule9``),
with fewer kinds and any split.
"""
from __future__ import annotations

import hashlib
import re
import unicodedata
from collections.abc import Iterable
from pathlib import Path

__all__ = ["sample"]

LIST = Path(__file__).with_name("forbidden.txt")
KINDS = ("anywhere", "prefix", "word", "numbered", "extension", "folder", "marked")

_WORD = re.compile(r"[a-z0-9]+")
#: Between two pieces of one word, and between two words that may be one name.
_TIGHT, _LOOSE = "-_", " ./"
_PIECES = 3


def sample() -> str:
    """A made-up name that is forbidden like a real one, for the tests of each
    repository. In two pieces, so that the check does not find it here."""
    return "Quent" + "arbolix"


def entry(kind: str, name: str) -> tuple[str, int, str]:
    """What the list keeps of ``name``: its kind, its length and its fingerprint.
    A kind may end in ``+``: see above."""
    if kind.removesuffix("+") not in KINDS or not _WORD.fullmatch(name):
        raise ValueError(f"not an entry: {kind} {name}")
    return kind, len(name), _fingerprint(name)


def order(line: str) -> tuple[int, str]:
    """The order of the lines of the list: by kind and fingerprint."""
    kind, _, fingerprint = line.split()
    return KINDS.index(kind.removesuffix("+")), fingerprint


def load() -> Names:
    """The names of the list, and the made-up one."""
    lines = LIST.read_text(encoding="utf-8").splitlines()
    kept = [line.split() for line in lines if line and not line.startswith("#")]
    return Names([*((kind, int(length), fingerprint) for kind, length, fingerprint in kept),
                  entry("anywhere+", sample().lower())])


def _fingerprint(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()[:32]


class Names:
    """A list of forbidden names, ready to look for them."""

    def __init__(self, entries: Iterable[tuple[str, int, str]]) -> None:
        # what a word, or pieces of one, may be; and what words apart may be
        self._known: dict[bool, dict] = {loose: {kind: {} for kind in KINDS} for loose in (False, True)}
        for kind, length, fingerprint in entries:
            for loose in (False, True) if kind.endswith("+") else (False,):
                self._known[loose][kind.removesuffix("+")].setdefault(length, set()).add(fingerprint)
        self._seen: dict[tuple[str, int, bool], frozenset[str]] = {}

    def find(self, line: str) -> list[str]:
        """What ``line`` says of each forbidden name in it, without case or accents."""
        plain = line.lower()
        if not plain.isascii():
            plain = "".join(c for c in unicodedata.normalize("NFKD", plain) if not unicodedata.combining(c))
        words = [match.span() for match in _WORD.finditer(plain)]
        found, end_of_last = [], 0
        for first, (start, _) in enumerate(words):
            if start < end_of_last:
                continue
            joined, loose = "", False
            for last in range(first, min(first + _PIECES, len(words))):
                begin, end = words[last]
                if last > first:
                    gap = plain[words[last - 1][1]:begin]
                    if len(gap) != 1 or gap not in _TIGHT + _LOOSE:
                        break
                    loose = loose or gap in _LOOSE
                before = len(joined)
                joined += plain[begin:end]
                if self._is_forbidden(self._kinds(joined, before, loose), plain[start - 1:start], plain[end:end + 1]):
                    found.append(plain[start:end])
                    end_of_last = end
                    break
        return found

    @staticmethod
    def _is_forbidden(kinds: frozenset[str], left: str, right: str) -> bool:
        return bool(kinds & {"anywhere", "prefix", "word", "numbered"}
                    or "extension" in kinds and left == "."
                    or "folder" in kinds and right in ("/", "\\")
                    or "marked" in kinds and left == "_")

    def _kinds(self, joined: str, before: int, loose: bool) -> frozenset[str]:
        """The kinds of name that ``joined`` may be. Its first ``before`` letters are
        those of the words tried already: a name has to go past them."""
        answer = self._seen.get((joined, before, loose))
        if answer is None:
            answer = self._seen[joined, before, loose] = frozenset(self._ask(joined, before, self._known[loose]))
        return answer

    @staticmethod
    def _ask(joined: str, before: int, names: dict):
        size = len(joined)
        whole = _fingerprint(joined)
        for kind in ("word", "extension", "folder", "marked"):
            if whole in names[kind].get(size, ()):
                yield kind
        for name in {joined, joined.strip("0123456789"), joined.rstrip("0123456789")}:
            if name and _fingerprint(name) in names["numbered"].get(len(name), ()):
                yield "numbered"
        for kind in ("prefix", "anywhere"):
            for length, known in names[kind].items():
                # inside a word, anywhere; split, only from the start of the first piece
                starts = range(size - length + 1) if kind == "anywhere" and not before else range(1)
                if before < length <= size and any(_fingerprint(joined[s:s + length]) in known for s in starts):
                    yield kind

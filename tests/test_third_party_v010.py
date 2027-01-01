# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T35): the libraries of others that are inside what is compiled
are named, with their licence, in THIRD_PARTY.md. Their licences ask for it. And,
since 0.1.2 (spec 002, T1), those that are installed with the core."""
from __future__ import annotations

import re
from importlib import metadata
from pathlib import Path

import _rust

TEXT = (Path(__file__).resolve().parents[1] / "THIRD_PARTY.md").read_text(encoding="utf-8")
#: For which it is compiled: in others there would be more.
SYSTEMS = ("x86_64-pc-windows-msvc", "x86_64-unknown-linux-gnu", "aarch64-apple-darwin")
TITLE = "## Inside what is compiled\n"
BESIDE = "## Installed beside it\n"


def _inside() -> dict[str, str]:
    """``{library: its licence}``, as Rust says it, of all that is not ours."""
    done = _rust.cargo("tree", "--package", "ogr3d-python", "--package", "ogr3d-cli",
                       *(part for one in SYSTEMS for part in ("--target", one)),
                       "--edges", "normal,no-proc-macro", "--prefix", "none", "--no-dedupe", "--format", "{p}|{l}")
    assert done.returncode == 0, done.stderr
    found = dict(re.findall(r"^(\S+) v[^|]*\|(.*)$", done.stdout, re.MULTILINE))
    return {name: licence for name, licence in found.items() if not name.startswith("ogr3d-")}


def _wrong(text: str) -> list[str]:
    """One line for each library that is missing, is not there, or has another licence."""
    table = text.partition(TITLE)[2].partition("\n## ")[0]
    named = dict(re.findall(r"^\| \[([\w-]+)\]\(https://[^)]+\)[^|]*\| ([^|]+) \|", table, re.MULTILINE))
    inside = _inside()
    assert len(inside) > 5, inside
    return ([f"{name}: it is inside, and is not named" for name in sorted(inside.keys() - named.keys())]
            + [f"{name}: it is named, and is not inside" for name in sorted(named.keys() - inside.keys())]
            + [f"{name}: its licence is {inside[name]}, and not {licence}" for name, licence in sorted(named.items())
               if name in inside and licence not in re.split(r" OR |/", inside[name])])


def _brought(package: str) -> set[str]:
    """What is installed with ``package``, also by what it brings. What each one only
    asks for with an option is left out."""
    found, ways = set(), [package]
    while ways:
        for need in metadata.requires(ways.pop()) or []:
            name = re.match(r"[\w.-]+", need).group().lower().replace("_", "-")
            if "extra ==" not in need and name not in found:
                found.add(name)
                ways.append(name)
    return found


def _not_beside(text: str) -> list[str]:
    """What the core brings and the list does not name, with its licence."""
    table = text.partition(BESIDE)[2].partition("\n## ")[0]
    named = {re.sub(r"[ _]", "-", name.lower()) for name in
             re.findall(r"^\| \[([^\]]+)\]\(https://[^)]+\)[^|]*\| [^|]*[^|\s][^|]* \|", table, re.MULTILINE)}
    brought = _brought("ogr-core") | {"ogr-core"}
    assert {"scipy", "pillow"} <= brought, brought
    return sorted(brought - named)


class TestBeside:
    def test_this_repository(self):
        assert _not_beside(TEXT) == []

    def test_one_that_is_missing_or_has_no_licence(self):
        line = next(line for line in TEXT.splitlines(keepends=True) if line.startswith("| [SciPy]"))
        for other in ("", re.sub(r"\) \|[^|]*\|", ") | |", line, count=1)):
            assert other != line and _not_beside(TEXT.replace(line, other)) == ["scipy"], other


class TestThirdParty:
    def test_this_repository(self):
        assert not _wrong(TEXT), _wrong(TEXT)

    def test_one_that_is_missing_one_that_is_left_and_another_licence(self):
        line = next(line for line in TEXT.splitlines(keepends=True) if line.startswith("| [ndarray]"))
        assert _wrong(TEXT.replace(line, "")) == ["ndarray: it is inside, and is not named"]
        assert _wrong(TEXT.replace(line, line + line.replace("ndarray]", "madeup]"))) == [
            "madeup: it is named, and is not inside"]
        assert "ndarray: its licence is MIT OR Apache-2.0, and not GPL-3.0" in _wrong(
            TEXT.replace(line, line.replace("| MIT |", "| GPL-3.0 |")))

    def test_the_text_of_each_licence_is_there(self):
        assert "Permission is hereby granted, free of charge" in TEXT and "Redistributions in binary form" in TEXT

# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""No internal link of a document is broken or leaves the repository.

Links to the web are not followed. A file that git ignores counts as missing,
because nobody else has it, and so does one whose name differs only in case,
which opens on Windows and nowhere else.
"""
from __future__ import annotations

import posixpath
import re
from pathlib import Path
from urllib.parse import unquote

from .files import repository_files

__all__ = ["problems"]

_INLINE = re.compile(r"\]\(\s*(<[^>]*>|[^)\s]+)(?:\s+\"[^\"]*\")?\s*\)")
_REFERENCE = re.compile(r"^ {0,3}\[(?!\^)[^\]]+\]:\s*(<[^>]*>|\S+)")
_SCHEME = re.compile(r"[a-z][a-z0-9+.-]*:|//", re.IGNORECASE)
_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")


def _prose(text: str) -> list[str]:
    """The lines of a document with its code blanked, so that numbers do not move."""
    lines, fence = [], ""
    for line in text.splitlines():
        mark = _FENCE.match(line)
        if fence:
            if mark and mark.group(1).startswith(fence):
                fence = ""
            lines.append("")
        elif mark:
            fence = mark.group(1)
            lines.append("")
        else:
            lines.append(line)
    return lines


def _sections(lines: list[str]) -> set[str]:
    """The anchors GitHub gives to the titles of a document."""
    anchors, seen = set(), {}
    for line in lines:
        title = re.match(r"#{1,6}\s+(.+?)\s*#*$", line)
        if not title:
            continue
        text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", title.group(1))
        anchor = re.sub(r"[^\w\- ]", "", text.replace("`", "").lower()).replace(" ", "-")
        times = seen.get(anchor, 0)
        seen[anchor] = times + 1
        anchors.add(f"{anchor}-{times}" if times else anchor)
    return anchors


def problems(root: Path) -> list[str]:
    """``document:line: what is wrong: link`` for each bad link."""
    names = {path.relative_to(root).as_posix() for path in repository_files(root)}
    folders = {parent for name in names for parent in _parents(name)}
    prose = {name: _prose((root / name).read_text(encoding="utf-8")) for name in names if name.endswith(".md")}
    found = []
    for name in sorted(prose):
        for number, line in enumerate(prose[name], 1):
            line = re.sub(r"(`+).+?\1", "", line)
            for link in (m.group(1).strip("<>") for r in (_INLINE, _REFERENCE) for m in r.finditer(line)):
                if _SCHEME.match(link):
                    continue
                path, _, section = unquote(link).partition("#")
                target = posixpath.normpath(posixpath.join(posixpath.dirname(name), path)) if path else name
                if target == ".." or target.startswith(("../", "/")):
                    found.append(f"{name}:{number}: leaves the repository: {link}")
                elif target not in names and target not in folders:
                    found.append(f"{name}:{number}: broken link: {link}")
                elif section and target in prose and section not in _sections(prose[target]):
                    found.append(f"{name}:{number}: no such section: {link}")
    return found


def _parents(name: str) -> list[str]:
    parts = name.split("/")[:-1]
    return ["."] + ["/".join(parts[:n]) for n in range(1, len(parts) + 1)]

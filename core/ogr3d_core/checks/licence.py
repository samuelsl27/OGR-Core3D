# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""Every file of code or configuration starts with its licence and its author.

Left out: what admits no comment (JSON), what a tool writes (``Cargo.lock``),
and the documents.
"""
from __future__ import annotations

from pathlib import Path

from .files import repository_files

__all__ = ["problems"]

LINES = ("SPDX-License-Identifier: AGPL-3.0-or-later", "Copyright (C) 2026 Samuel Sáez López")

#: What each kind of file writes before a comment.
_COMMENT = {".rs": "// ", ".bat": "rem "} | dict.fromkeys(
    (".py", ".pyi", ".toml", ".yml", ".yaml", ".sh", ".ps1", ".cfg", ".ini"), "# ")


def problems(root: Path) -> list[str]:
    """``file: what is wrong`` for each file that does not start with :data:`LINES`."""
    found = []
    for path in repository_files(root):
        comment = _COMMENT.get(path.suffix.lower())
        if comment is None:
            continue
        name = path.relative_to(root).as_posix()
        try:
            lines = path.read_bytes().decode("utf-8").splitlines()
        except UnicodeDecodeError:
            found.append(f"{name}: not UTF-8")
            continue
        if lines and lines[0].startswith("#!"):
            del lines[0]
        for number, wanted in enumerate(LINES):
            if len(lines) <= number or lines[number] != comment + wanted:
                found.append(f"{name}: it must start with «{comment}{wanted}»" if number == 0
                             else f"{name}: after the licence goes «{comment}{wanted}»")
                break
    return found

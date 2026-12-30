# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""Which files of a folder belong to its repository."""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

__all__: list[str] = []  # for this repository only: not promised

#: Folders that are never part of a repository, for a tree without git.
_SKIPPED = {".git", ".venv", "target", "build", "dist", "__pycache__"}


def git(root: Path, *order: str, said: bytes = b"") -> bytes | None:
    """What git answers about ``root``, or None if there is no git or it fails.
    ``said`` is what it reads."""
    try:
        done = subprocess.run(["git", "-C", str(root), *order], input=said, capture_output=True)
    except OSError:
        return None
    return done.stdout if done.returncode == 0 else None


def is_repository(root: Path) -> bool:
    """Whether ``root`` is itself a repository, and not a folder inside another one."""
    top = git(root, "rev-parse", "--show-toplevel")
    return top is not None and Path(top.decode("utf-8").strip()).resolve() == root.resolve()


def repository_files(root: Path) -> list[Path]:
    """What git keeps, or would keep: the files it knows and the new ones it does
    not ignore. Without git, every file outside the usual folders of caches."""
    if is_repository(root):
        listed = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard") or b""
        names = sorted({name for name in listed.decode("utf-8", "replace").split("\0") if name})
        return [root / name for name in names if (root / name).is_file()]
    found = []
    for folder, folders, names in os.walk(root):
        folders[:] = [name for name in folders if name not in _SKIPPED]
        found += [Path(folder, name) for name in names]
    return sorted(found, key=lambda path: path.relative_to(root).as_posix())

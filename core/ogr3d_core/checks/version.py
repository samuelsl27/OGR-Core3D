# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""The repository says one number of version, wherever it says it.

In Rust, in the ``Cargo.toml`` that has the number and not in those that take it
from there. In Python, in each ``pyproject.toml`` or in the module it points to.
And in git, in the tags of the commit this copy is on.
"""
from __future__ import annotations

import re
import tomllib
from collections import Counter
from pathlib import Path

from ..versions import as_python
from .files import git, is_repository, repository_files

__all__: list[str] = []  # for this repository only: not promised


def problems(root: Path) -> list[str]:
    """One line for each place that does not say the same as the others, and for
    each tag that does not fit."""
    said = {}
    for path in repository_files(root):
        if path.name in ("Cargo.toml", "pyproject.toml"):
            said.update(_says(path))
    if not said:
        return ["no file says the version"]
    usual, _ = Counter(said.values()).most_common(1)[0]
    found = [f"{path.relative_to(root).as_posix()}: {version}, and the others say {usual}"
             for path, version in said.items() if version != usual]
    return found + (_tags(root, usual) if is_repository(root) else [])


def _says(path: Path) -> dict[Path, str]:
    """``{file: version}``, as Python writes it, or nothing if it takes it from another."""
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    tables = [data.get("project", {}), data.get("package", {}), data.get("workspace", {}).get("package", {})]
    for table in tables:
        if isinstance(table.get("version"), str):
            return {path: as_python(table["version"])}
    pointed = data.get("tool", {}).get("setuptools", {}).get("dynamic", {}).get("version", {}).get("attr")
    if pointed is None:
        return {}
    module = path.parent.joinpath(*pointed.split(".")[:-1], "__init__.py")
    written = re.search(r'^__version__ = "([^"]+)"', module.read_text(encoding="utf-8"), re.MULTILINE)
    return {module: written.group(1) if written else "nothing"}


def _tags(root: Path, version: str) -> list[str]:
    here = (git(root, "tag", "--points-at", "HEAD", "--list", "v*") or b"").decode("utf-8").split()
    found = [f"tag {tag}: {tag[1:]}, and the repository says {version}" for tag in here if tag[1:] != version]
    if f"v{version}" not in here and git(root, "rev-parse", "--verify", "--quiet", f"refs/tags/v{version}"):
        found.append(f"v{version} is already another commit: this one needs a version of its own")
    return found

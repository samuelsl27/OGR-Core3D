# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""Small throwaway folders and repositories for the cases that must fail."""
from __future__ import annotations

import os
import shutil
import stat
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path


def write(root: Path, files: dict) -> None:
    """``{path: text or bytes}`` under ``root``."""
    for name, content in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content.encode("utf-8") if isinstance(content, str) else content)


@contextmanager
def tree(files: dict):
    """A folder with ``files`` in it, deleted at the end."""
    root = Path(tempfile.mkdtemp(prefix="ogr3d_test_")).resolve()
    try:
        write(root, files)
        yield root
    finally:
        # git leaves its objects read-only, and Windows does not delete those
        def again(function, path, _error):
            os.chmod(path, stat.S_IWRITE)
            function(path)
        shutil.rmtree(root, onexc=again)


def git(root: Path, *order: str) -> str:
    """Run git in ``root`` with a made-up author and none of the user's settings."""
    environment = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
    for role in ("AUTHOR", "COMMITTER"):
        environment[f"GIT_{role}_NAME"] = "Nobody"
        environment[f"GIT_{role}_EMAIL"] = "nobody@users.noreply.github.com"
    done = subprocess.run(["git", "-C", str(root), "-c", "init.defaultBranch=main", *order],
                          capture_output=True, env=environment)
    assert done.returncode == 0, done.stderr.decode("utf-8", "replace")
    return done.stdout.decode("utf-8", "replace")


def commit(root: Path, message: str, files: dict | None = None) -> None:
    """Add everything in ``root``, with ``files`` first, and commit it."""
    write(root, files or {})
    git(root, "add", "-A")
    git(root, "commit", "-q", "--allow-empty", "-m", message)


@contextmanager
def repository(files: dict, commits: bool = True):
    """The same as :func:`tree`, in a git repository: with one commit, or with none."""
    with tree(files) as root:
        git(root, "init", "-q", "--template=")
        if commits:
            commit(root, "first")
        yield root

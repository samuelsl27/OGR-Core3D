# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""Nothing that cannot be public is in what git keeps, which is published whole.

Every version of every file of every branch and tag, the names the files have
had, the messages, who signs them, and the names of branches and tags. There is
no list of exceptions: whoever rewrites a history already pushed is the owner.
"""
from __future__ import annotations

from collections.abc import Iterable, Iterator
from pathlib import Path

from .files import git
from .public import in_file, in_text

__all__ = ["missing", "problems", "warnings"]

#: What is published, and the commit this copy is on, which may have no branch.
_ALL = ("--all", "HEAD")


def missing(root: Path) -> str:
    """Why the history cannot be looked at, or nothing if it is whole. A test that
    gets a reason has to say that it was not done, never that it passed."""
    # the folder of the repository, from the one asked about: nothing if they are the same
    said = (git(root, "rev-parse", "--show-prefix", "--is-shallow-repository") or b"").decode("utf-8").splitlines()
    if len(said) != 2 or said[0]:
        return "it is not a git repository: there is no history to look at"
    if said[1] != "false":
        return "this copy was downloaded without its history"
    return ""


def problems(root: Path) -> list[str]:
    """One line for each thing that cannot be public, with where it is."""
    return _look(root)[0]


def warnings(root: Path) -> list[str]:
    """One line for each version of a file with something that could not be looked at."""
    return _look(root)[1]


def _look(root: Path) -> tuple[list[str], list[str]]:
    reason = missing(root)
    if reason:
        raise ValueError(reason)
    found = [f"{where}: {kind}: {said}" for where, text in _written(root) for _, kind, said in in_text(text)]
    names, versions = set(), {}
    for commit, blob, name in _changes(root):
        names.add(name)
        versions[blob] = name, commit  # the last one is the oldest: where it came in
    for name in sorted(names):
        found += [f"history: {line}" for line in in_file(name, b"")[0]]
    warned = []
    for blob, data in _contents(root, versions):
        name, commit = versions[blob]
        lines, unread = in_file(name, data)
        where = f"history, commit {commit}: "
        # what its name says is in the lines above
        found += [where + line for line in lines if not line.startswith(f"{name}: ")]
        warned += [where + line for line in unread]
    return found, warned


def _ask(root: Path, *order: str) -> str:
    answer = git(root, *order)
    if answer is None:
        raise OSError(f"git {order[0]} failed in {root}")
    return answer.decode("utf-8", "replace")


def _written(root: Path) -> Iterator[tuple[str, str]]:
    """``(where, text)`` for each name and each message that somebody wrote."""
    kinds = {"heads": "branch", "remotes": "branch", "tags": "tag"}
    for name, kind, message, signature in _records(
            root, "%", ("%(refname)", "%(objecttype)", "%(contents)", "%(taggername) %(taggeremail)"), "for-each-ref"):
        _, group, short = name.split("/", 2) if name.count("/") > 1 else ("", "", name)
        yield kinds.get(group, "reference"), short
        if kind == "tag":
            yield f"tag {short}, message", message
            yield f"tag {short}, signature", signature
    for commit, message, *signatures in _records(root, "%x", ("%h", "%B", "%an %ae", "%cn %ce"), "log", *_ALL):
        yield f"commit {commit}, message", message
        for signature in dict.fromkeys(signatures):
            yield f"commit {commit}, signature", signature


def _records(root: Path, byte: str, fields: tuple[str, ...], *order: str) -> Iterator[list[str]]:
    """The ``fields`` of each thing git lists. ``byte`` is how that order of git
    writes one by its number: 0 goes between fields, and 1 at the end."""
    for record in _ask(root, *order, "--format=" + (byte + "00").join(fields) + byte + "01").split("\1"):
        if record.strip():
            yield record.strip("\n").split("\0")


def _changes(root: Path) -> Iterator[tuple[str, str, str]]:
    """``(commit, version, name)`` for each change of each file, the newest first."""
    commit = ""
    # -m, because a merge can bring something of its own
    for line in _ask(root, "-c", "core.quotePath=false", "log", *_ALL, "--root", "-m", "--no-renames", "--raw",
                     "--no-abbrev", "--format=%h").splitlines():
        if line.startswith(":"):
            fields, name = line.split("\t", 1)
            yield commit, fields.split()[3], name
        elif line:
            commit = line


def _contents(root: Path, versions: Iterable[str]) -> Iterator[tuple[str, bytes]]:
    """``(version, data)`` for each version of a file; a deleted one has none."""
    answer = git(root, "cat-file", "--batch", said="\n".join(versions).encode("ascii") + b"\n")
    if answer is None:
        raise OSError(f"git cat-file failed in {root}")
    at = 0
    while at < len(answer):
        end = answer.index(b"\n", at)
        version, kind, *size = answer[at:end].decode("ascii").split()
        at = end + 1
        if kind == "blob":
            yield version, answer[at:at + int(size[0])]
        if size:
            at += int(size[0]) + 1

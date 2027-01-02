# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T38; RF-55): what cannot be public is also looked for inside a project:
in its model, in each copy and in its name, and it is said where. The paths and the names
are made up, and put together here."""
from __future__ import annotations

import io
import json
import tempfile
import zipfile
from pathlib import Path

from _trees import repository, tree
from ogr3d_core import project
from ogr3d_core.addon import Addon
from ogr3d_core.checks import history, names, packages, public

PROGRAM = Addon("example_slope", "0.1.0", ".exs")
SAMPLE = names.sample()
PATH = "C" + ":/work/b.xyz"
SHARED = "\\\\" + "server\\share"
MAIL = "someone" + "@example.org"
GOOD = b"1 2 3\n4 5 6\n"


def _project(files: dict[str, bytes] | None = None, **said: str) -> bytes:
    """A project with those files, and with those data of its own."""
    with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder, project.new(PROGRAM) as one:
        for name, inside in (files or {}).items():
            (Path(folder) / name).write_bytes(inside)
            one.do("file.bring", path=Path(folder) / name, unit="m")
        one.do("project.set", title="A", **said)
        one.save(Path(folder) / "p")
        return (Path(folder) / "p.exs").read_bytes()


def _zip(files: dict[str, bytes], comment: bytes = b"") -> bytes:
    into = io.BytesIO()
    with zipfile.ZipFile(into, "w") as whole:
        for name, inside in files.items():
            whole.writestr(name, inside)
        whole.comment = comment
    return into.getvalue()


def _found(data: bytes) -> tuple[list[str], list[str]]:
    with tree({"docs/p.exs": data}) as root:
        return public.problems(root), public.warnings(root)


class TestProject:
    def test_a_good_one(self):
        assert _found(_project({"a.xyz": GOOD})) == ([], [])

    def test_in_the_model(self):
        for text, kind in ((PATH, "path of a computer: C" + ":/"), (SHARED, "path of a computer: " + SHARED[:10]),
                           (MAIL, "address: " + MAIL), (SAMPLE, "forbidden name: " + SAMPLE.lower())):
            found, warned = _found(_project(comments=f"one\nsee {text}"))
            assert warned == [] and len(found) == 1 and found[0].startswith(f"docs/p.exs (model.json, project comments): {kind}"), (text, found)

    def test_in_a_copy(self):
        found, warned = _found(_project({"a.xyz": GOOD, "b.csv": b"1;2\n3;" + PATH.encode()}))
        assert warned == [] and found == ["docs/p.exs (files/f2_b.csv):2: path of a computer: C" + ":/"], found

    def test_in_the_name_of_a_copy(self):
        found, _ = _found(_project({f"de {SAMPLE}.xyz": GOOD}))
        # where it is written by somebody, and where the copy is
        assert [line.split(": ")[0] for line in found] == [
            "docs/p.exs (model.json, files 1 name)", "docs/p.exs (model.json, files 1 inside)", "docs/p.exs (files/f1_de-%s.xyz)" % SAMPLE], found

    def test_in_what_is_hidden_in_a_copy(self):
        from test_hidden_v010 import png

        found, _ = _found(_project({"a.png": png((b"tEXt", b"Author\0" + SAMPLE.encode()))}))
        assert len(found) == 1 and found[0].startswith("docs/p.exs (files/f1_a.png) (PNG tEXt): forbidden name: "), found

    def test_a_copy_that_cannot_be_looked_at(self):
        found, warned = _found(_project({"a.laz": b"\0\1\2\3"}))
        assert found == [] and warned == ["docs/p.exs (files/f1_a.laz): a binary file of a kind that is not known"]

    def test_what_is_written_twice_or_in_another_way(self):
        # a reader keeps only the last one
        for text in (json.dumps({"a": PATH})[:-1] + ', "a": 1}', '{"a": "\\u0043:\\u005cwork"}', json.dumps({PATH: 1}), json.dumps([[{"a": PATH}]])):
            found, _ = _found(_zip({"model.json": text.encode()}))
            assert len(found) == 1 and "path of a computer" in found[0], (text, found)

    def test_what_is_not_as_this_repository_makes_it(self):
        good = _project({"a.xyz": GOOD})
        for bad in (good + b"more", b"more" + good, _zip({"model.json": b"{}"}, comment=b"hello"), _zip({"model.json": b"{"}), good[:-30],
                    good.replace(GOOD, GOOD[:-1] + b" ")):
            found, warned = _found(bad)
            assert found == [] and len(warned) == 1 and warned[0].startswith("docs/p.exs"), (warned, bad[:20])

    def test_another_zip_is_still_not_looked_at(self):
        found, warned = _found(_zip({"a.txt": b"text"}))
        assert found == [] and warned == ["docs/p.exs: a binary file of a kind that is not known"]


class TestWhereElse:
    def test_in_the_history(self):
        with repository({"p.exs": _project(comments=PATH)}) as root:
            found = history.problems(root)
            assert len(found) == 1 and "p.exs (model.json, project comments): path of a computer" in found[0], found

    def test_in_a_package(self):
        wheel = {"ogr3d_core/a.exs": _project({"a.csv": PATH.encode(), "b.laz": b"\0\1"}), "a.dist-info/licenses/LICENSE": b"x"}
        with tree({"a.whl": _zip(wheel)}) as root:
            found = packages.problems(root)
            assert len(found) == 2 and "a.whl: ogr3d_core/a.exs (files/f1_a.csv):1: path of a computer" in found[0], found
            assert found[1].endswith("(files/f2_b.laz): a binary file of a kind that is not known"), found

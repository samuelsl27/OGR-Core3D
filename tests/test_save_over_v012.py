# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T25; RF-10, RF-56): a project only takes the place of itself as it was
left, and of anything else when it is confirmed; and it is said when it goes from one version
of the format to a later one."""
from __future__ import annotations

import os
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

from _models import version_two
from _notices import refused
from ogr3d_core import archive, project, written
from ogr3d_core.addon import Addon
from ogr3d_core.notices import Level

PROGRAM = Addon("example_slope", "0.1.0", ".exs")


@contextmanager
def _saved() -> Iterator[tuple[project.Project, Path]]:
    """A project that has been saved, and changed since."""
    with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder, project.new(PROGRAM) as one:
        one.do("piece.add", name="Suelo", role="layer")
        one.save(Path(folder, "a.exs"))
        one.do("project.set", title="Mía")
        yield one, Path(folder, "a.exs")


def _by_another(path: Path, title: str = "Suya") -> bytes:
    """Another program opens it, changes it and saves it."""
    with project.open(PROGRAM, path) as two:
        two.do("project.set", title=title)
        two.save()
    return path.read_bytes()


class TestItsOwn:
    def test_as_it_was_left_it_is_not_asked(self):
        with _saved() as (one, path):
            for number in range(3):
                one.do("project.set", title=f"{number}")
                one.save(*([path] if number else []))  # also if it is said where
            with project.open(PROGRAM, path) as two:
                two.do("project.set", title="Otra")
                two.save()
                two.save()

    def test_its_day_does_not_count(self):
        # a program that makes copies of a folder can change it
        with _saved() as (one, path):
            os.utime(path, (1e9, 1e9))
            one.save()

    def test_it_was_moved_or_erased(self):
        with _saved() as (one, path):
            path.rename(path.with_name("b.exs"))
            one.save()
            assert sorted(each.name for each in path.parent.iterdir()) == ["a.exs", "b.exs"]

    def test_the_same_one_written_in_another_way(self):
        if os.name != "nt":
            return  # there, with capitals it is another file
        with _saved() as (one, path):
            one.save(path.with_name("A.EXS"))
            assert len(list(path.parent.iterdir())) == 1


class TestNotItsOwn:
    def test_there_is_another_file(self):
        with _saved() as (one, path):
            for name, inside in (("b.exs", b"something"), ("c.exs", b""), ("d.exs", path.read_bytes())):
                other, before = path.with_name(name), one.path
                other.write_bytes(inside)
                said = refused(one.save, other)
                assert said.name == "not_its_own" and str(other) in said.text() and said.level is Level.REFUSES
                assert other.read_bytes() == inside and one.path == before
                assert one.save(other, over=True) == () and one.path == other
                one.save()  # and now it is its own
                with project.open(PROGRAM, other) as two:
                    assert two.model == one.model

    def test_the_first_one_is_not_its_own_any_more_after_another_name(self):
        with _saved() as (one, path):
            one.save(path.with_name("b.exs"))
            assert refused(one.save, path).name == "not_its_own"

    def test_a_new_one(self):
        with _saved() as (_, path), project.new(PROGRAM) as new:
            assert refused(new.save, path).name == "not_its_own" and new.path is None


class TestChanged:
    def test_another_program_has_saved_it(self):
        with _saved() as (one, path):
            theirs = _by_another(path)
            for where in ([], [path]):
                said = refused(one.save, *where)
                assert said.name == "changed_outside" and str(path) in said.text()
            assert path.read_bytes() == theirs
            one.save(path.with_name("b.exs"))  # as it is told
            assert path.read_bytes() == theirs and one.path.name == "b.exs"

    def test_it_can_be_confirmed(self):
        with _saved() as (one, path):
            _by_another(path)
            one.save(over=True)
            one.save()
            with project.open(PROGRAM, path) as two:
                assert two.model.project.title == "Mía"

    def test_with_only_a_letter_changed(self):
        # as long as it was, and of the same moment
        with _saved() as (one, path):
            one.save()
            before, as_long = path.stat(), 0
            for title in ("Tía", "Día", "Vía", "Lía"):
                _by_another(path, title)
                os.utime(path, ns=(before.st_atime_ns, before.st_mtime_ns))
                as_long += path.stat().st_size == before.st_size
                assert refused(one.save).name == "changed_outside", title
            assert as_long

    def test_it_is_not_even_a_project_now(self):
        with _saved() as (one, path):
            size = path.stat().st_size
            for inside in (b"", b"x", b"x" * size, path.read_bytes() + b"x", path.read_bytes()[:-1]):
                path.write_bytes(inside)
                assert refused(one.save).name == "changed_outside" and path.read_bytes() == inside

    def test_it_changes_while_it_is_being_saved(self):
        with _saved() as (one, path):
            pack = archive._pack

            def meanwhile(*given):
                done = pack(*given)
                _by_another(path)
                return done

            with mock.patch.object(archive, "_pack", lambda *given: pack(*given) if "Suya" in str(given[1], "utf-8") else meanwhile(*given)):
                assert refused(one.save).name == "changed_outside"
            assert [each.name for each in path.parent.iterdir()] == ["a.exs"]
            with project.open(PROGRAM, path) as two:
                assert two.model.project.title == "Suya"


class TestLaterFormat:
    def test_it_is_said_when_it_is_opened_and_when_it_is_saved(self):
        with _saved() as (one, path):
            one.save()
            with version_two(), project.open(PROGRAM, path) as two:
                first = two.told[0]
                assert (first.name, first.level) == ("older_format", Level.TELLS)
                assert first.text() == ("It is in version 1 of the format. When it is saved it goes to version 2, and the programs "
                                        "that only read earlier ones will not open it. To keep it also as it is, save it with "
                                        "another name.")
                assert [said.name for said in two.told] == ["older_format", "assumed"]
                said = two.save()
                assert [each.name for each in said] == ["format_passed"] and "version 1" in said[0].text() and "version 2" in said[0].text()
                assert two.save() == ()  # only once
                with project.open(PROGRAM, path) as three:
                    assert three.told == ()
            assert refused(project.open, PROGRAM, path).name == "later_format"

    def test_with_another_name_it_stays_as_it_was(self):
        with _saved() as (one, path):
            one.save()
            before = path.read_bytes()
            with version_two(), project.open(PROGRAM, path) as two:
                assert [each.name for each in two.save(path.with_name("b.exs"))] == ["format_passed"]
            assert path.read_bytes() == before
            with project.open(PROGRAM, path) as three:
                assert three.model == one.model

    def test_if_it_is_not_saved_it_is_not_said(self):
        with _saved() as (one, path):
            one.save()
            path.with_name("b.exs").write_bytes(b"another")
            with version_two(), project.open(PROGRAM, path) as two:
                refused(two.save, path.with_name("b.exs"))
                assert [each.name for each in two.save()] == ["format_passed"]

    def test_one_of_this_version_says_nothing(self):
        with _saved() as (one, path):
            assert one.save() == ()
            with project.open(PROGRAM, path) as two:
                assert two.told == () and two.save() == () and written.common()

# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T47 and T48; RF-7, RF-11, RF-52, RF-53): the engine opens a project
without Python and gives the fingerprint that Python gives. Of some forty files that are not
right the two say the same: whether it can be opened, and if not, why."""
from __future__ import annotations

import json
import struct
import subprocess
import tempfile
import zlib
from collections.abc import Callable
from functools import cache
from pathlib import Path
from zipfile import ZipFile

import _rust
from ogr3d_core import archive, examples, project
from ogr3d_core.notices import Refused

GOOD = examples.ALL[0].project.read_bytes()
STORED, PRESSED = 0, 8
#: What the engine says of each thing that Python refuses, by the name that Python gives it.
WORDS = {
    "not_a_model": "it is not a project of these programs",
    "cut_short": "it is not whole: its end is missing",
    "badly_packed": "it is not packed as it has to be",
    "stranger_inside": "it has something inside that is not of a project: ",
    "too_long": "the text of its model is too long to be read",
    "later_format": "it is in version 2 of the format, and here they are read up to version 1: it was saved with «example_slope 0.1.0»",
    "not_well_written": "line ",
    "number_not_read": "line ",
    "written_twice": "name is written twice",
    "unknown_field": "there is no ",
    "missing_field": "it is missing",
    "not_a_number": " is not a number",
    "not_an_option": " is not one of the options: ",
    "same_identity": "is also the identity of another one",
    "not_inside": "is not where the copy of this file can be",
    "group_not_said": "the project does not say what this group has",
}


@cache
def _program() -> Path:
    return _rust.program()


def _of_each(files: dict[str, tuple[bytes, object]], look: Callable[[str, Path], object]) -> None:
    """Look at each one in a folder that goes away, and say all those that are not right."""
    wrong = []
    with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder:
        for name, (what, _) in files.items():
            path = Path(folder, "one.exs")
            path.write_bytes(what)
            try:
                look(name, path)
            except AssertionError as error:
                wrong.append(f"{name}: {error}")
    assert not wrong, "\n".join(wrong)


def _engine(path: Path) -> tuple[int, str]:
    """Its code, and what it says."""
    done = subprocess.run([_program(), "model", path], capture_output=True, encoding="utf-8", stdin=subprocess.DEVNULL, timeout=20)
    assert done.returncode in (0, 1), done
    assert not (done.stdout and done.stderr), done
    return done.returncode, done.stdout or done.stderr.removeprefix(f"ogr3d: {path}: ").rstrip("\n")


def _python(path: Path) -> tuple[str | None, set[str]]:
    """What it is called if it cannot be opened, and if it can, which copies are damaged."""
    desk = archive.Desk()
    try:
        read, _ = archive.load(str(path), desk)
        return None, {one.id for one in read.model.files if one.sha256 in desk.damaged}
    except Refused as error:
        return error.notice.name, set()
    finally:
        desk.close()


# ------------------------------------------------ files that are made by hand, byte by byte


def _model() -> str:
    with ZipFile(examples.ALL[0].project) as whole:
        return whole.read("model.json").decode()


TEXT = _model()
COPY = b"1.0 2.0 3.0\n"


class Made:
    """A ZIP, where each thing that it says can be false."""

    def __init__(self, text: str | bytes = TEXT) -> None:
        self.inside: list[dict] = []
        self.add("model.json", text.encode() if isinstance(text, str) else text)
        self.add("files/f1_ladera.xyz", COPY)
        self.end = {}
        self.before = self.after = b""

    def add(self, name: str, what: bytes, **said: object) -> dict:
        squeeze = zlib.compressobj(1, zlib.DEFLATED, -15)
        packed = squeeze.compress(what) + squeeze.flush()
        self.inside.append({"name": name.encode(), "here": name.encode(), "packed": packed, "method": PRESSED, "flags": 0, "crc": zlib.crc32(what),
                            "size": len(what), "needs": 20, "more": b"", **said})
        return self.inside[-1]

    def bytes(self) -> bytes:
        whole, where = self.before, b""
        for one in self.inside:
            at, packed = one.get("at", len(whole)), one.get("says_packed", len(one["packed"]))
            common = struct.pack("<HHHHLLL", one["flags"], one["method"], 0, 33, one["crc"], packed, one["size"])
            whole += one.get("start", b"PK\x03\x04") + struct.pack("<BB", one["needs"], 0) + common + struct.pack("<HH", len(one["here"]), 0) + one["here"] + one["packed"]
            where += (b"PK\x01\x02" + struct.pack("<BBBB", 20, 3, one["needs"], 0) + common
                      + struct.pack("<HHHHHLL", len(one["name"]), len(one["more"]), one.get("comment", 0), 0, 0, 0, at) + one["name"] + one["more"])
        end = {"list": len(where), "at": len(whole), "comment": 0, **self.end}
        return whole + where + self.end.get("long", b"") + b"PK\x05\x06" + struct.pack("<HHHHLLH", 0, 0, 2, 2, end["list"], end["at"], end["comment"]) + self.after


def _made(text: str | bytes = TEXT, work: Callable[[Made], object] = lambda one: None) -> bytes:
    one = Made(text)
    work(one)
    return one.bytes()


def _text(before: str, after: str) -> bytes:
    assert TEXT.count(before) >= 1, before
    return _made(TEXT.replace(before, after, 1))


def _with(which: int = 0, **said: object) -> bytes:
    return _made(work=lambda one: one.inside[which].update(said))


def _longer(one: dict) -> dict:
    """The model with something after what it says that it has."""
    squeeze = zlib.compressobj(1, zlib.DEFLATED, -15)
    return {"packed": squeeze.compress(TEXT.encode() + b" ") + squeeze.flush()}


#: Each one with the name that Python gives to why it cannot be opened.
BAD: dict[str, tuple[bytes, str]] = {
    # that are not a project, or not a whole one
    "empty": (b"", "not_a_model"),
    "a text": (b"1.0;2.0;3.0\n" * 9, "not_a_model"),
    "a ZIP of something else": (_made(work=lambda one: one.inside.pop(0)), "not_a_model"),
    "a model that is not in a ZIP": (TEXT.encode(), "not_a_model"),
    "cut in the middle": (GOOD[:len(GOOD) // 2], "cut_short"),
    "without its last letter": (GOOD[:-1], "cut_short"),
    "with something after": (GOOD + b"\0", "cut_short"),
    "with something before": (b"MZ" + GOOD, "not_a_model"),
    "another ZIP before it": (_made(work=lambda one: setattr(one, "before", GOOD)), "badly_packed"),
    # that are packed in another way
    "ciphered": (_with(flags=1), "badly_packed"),
    "ciphered in another way": (_with(flags=0x41), "badly_packed"),
    "pressed in a way that is not read": (_with(method=12), "badly_packed"),
    "a copy pressed in a way that is not read": (_with(1, method=14), "badly_packed"),
    "of a version that is still to come": (_with(needs=64), "badly_packed"),
    "the list begins before the file": (_made(work=lambda one: one.end.update({"list": 1 << 30})), "badly_packed"),
    "the list begins in another place": (_made(work=lambda one: one.end.update({"at": 7})), "badly_packed"),
    "the list is spoilt": (GOOD.replace(b"PK\x01\x02", b"PK\x01\x03", 1), "badly_packed"),
    "a long end that is not there": (_made(work=lambda one: one.end.update({"long": b"PK\x06\x07" + struct.pack("<LQL", 0, 1 << 40, 1)})), "badly_packed"),
    "the model twice": (_made(work=lambda one: one.add("model.json", TEXT.encode())), "badly_packed"),
    "a name that is not UTF-8": (_made(work=lambda one: one.add("x", b"", flags=0x800).update(name=b"\xff\xfe")), "badly_packed"),
    "a number that says that it is elsewhere, and is not": (_with(says_packed=0xFFFFFFFF), "badly_packed"),
    "its name is another one before it": (_with(here=b"model.jsom"), "badly_packed"),
    # the model is not what it says
    "its sum is another one": (_with(crc=7), "badly_packed"),
    "it is shorter than it says": (_with(size=len(TEXT.encode()) + 1), "badly_packed"),
    "it is longer than it says": (_made(work=lambda one: one.inside[0].update(_longer(one.inside[0]))), "badly_packed"),
    "it goes over the next one": (_with(says_packed=3000), "badly_packed"),
    "what was pressed is spoilt": (_with(packed=b"\xff" * 1500), "badly_packed"),
    "a text that would fill the memory": (_with(size=(1 << 28) + 1), "too_long"),
    # what is inside and is not of a project
    "a program inside": (_made(work=lambda one: one.add("run.exe", b"MZ")), "stranger_inside"),
    "one that goes out of its folder": (_made(work=lambda one: one.add("../../out.txt", b"x")), "stranger_inside"),
    "one with an order for the window in its name": (_made(work=lambda one: one.add("\x1b[2J", b"x")), "stranger_inside"),
    "a copy that goes out of its folder": (_text('"files/f1_ladera.xyz"', '"files/f1_../../out.xyz"'), "not_inside"),
    # the text
    "not in UTF-8": (_made(TEXT.encode("latin-1")), "not_a_model"),
    "a comma that is missing": (_text('"format": 1,', '"format": 1'), "not_well_written"),
    "lists one inside another for ever": (_made('{"format": 1, "x": ' + "[" * 100_000), "not_well_written"),
    "something twice": (_text('"name": "Relleno",', '"name": "Relleno", "name": "Roca",'), "written_twice"),
    "of a later version": (_text('"format": 1', '"format": 2'), "later_format"),
    "with no version": (_text('"format": 1,', ""), "not_a_model"),
    # the model
    "something that is not known": (_text('"name": "Relleno",', '"name": "Relleno", "hardness": 3,'), "unknown_field"),
    "something that is missing": (_text('"name": "Relleno",', ""), "missing_field"),
    "a text where there is a number": (_text('"unit_weight": 18.0', '"unit_weight": "18"'), "not_a_number"),
    "a number that is not one": (_text('"unit_weight": 18.0', '"unit_weight": NaN'), "number_not_read"),
    "an option that is not there": (_text('"role": "water"', '"role": "lava"'), "not_an_option"),
    "two with the same identity": (_text('"id": "p2"', '"id": "p1"'), "same_identity"),
    "a group that nobody says what it is": (_text('"groups": {"example_strength": {"cohesion": 2.0', '"groups": {"other": {"cohesion": 2.0'), "group_not_said"),
}

#: And those that are not as they have to be and can be opened, with the copies that are damaged.
OPENS: dict[str, tuple[bytes, set[str]]] = {
    "made by hand": (_made(), {"f1"}),  # its copy is not the one of the example
    "not pressed": (_with(method=STORED, packed=TEXT.encode()), {"f1"}),
    "its end says that there is something after it": (GOOD[:-2] + b"\x05\0", set()),
    "with a folder": (_made(work=lambda one: one.add("files/", b"")), {"f1"}),
    "without the copy": (_made(work=lambda one: one.inside.pop()), {"f1"}),
    "the copy is spoilt": (_with(1, packed=b"\xff" * 9), {"f1"}),
    "what is before the copy is spoilt": (_with(1, start=b"PK\x03\x05"), {"f1"}),
    "the name before the copy is not UTF-8": (_with(1, here=b"\xff" * 19, flags=0x800), {"f1"}),
    "the copy is where no file gets": (_with(1, at=0xFFFFFFFF, more=struct.pack("<HHQ", 1, 8, (1 << 63) + 7)), {"f1"}),
    "the sum of the copy is another one": (_with(1, crc=7), {"f1"}),
    "a name in another way, as others write it": (_with(more=struct.pack("<HHBL", 0x7075, 15, 1, zlib.crc32(b"model.json")) + b"model.json"), {"f1"}),
}


class TestTheExamples:
    def test_the_same_fingerprint(self):
        for one in examples.ALL:
            code, said = _engine(one.project)
            with project.open(one.program, one.project) as opened:
                assert code == 0 and f"\nfingerprint for {one.program.name}: {opened.fingerprint()}\n" in said, said
            assert "not looked at: whether a copy is damaged" in said


class TestBadOnes:
    def test_the_two_say_why_it_cannot_be_opened(self):
        def look(name: str, path: Path) -> None:
            (why, _), (code, said) = _python(path), _engine(path)
            assert (why, code) == (BAD[name][1], 1), f"Python says {why}, and the engine: {said}"
            assert WORDS[why] in said and said.isprintable() and len(said) < 400, f"{why}: {said}"

        _of_each(BAD, look)

    def test_the_two_open_it(self):
        def look(name: str, path: Path) -> None:
            ours, (code, said) = _python(path), _engine(path)
            assert ours == (None, OPENS[name][1]), ours
            assert code == 0 and said.startswith("format: 1\n"), said

        _of_each(OPENS, look)

    def test_a_copy_that_has_more_than_it_says_is_only_seen_by_python(self):
        # the engine does not take it out, and says that it has not looked at it
        def look(_: str, path: Path) -> None:
            assert _python(path)[0] == "badly_packed"
            code, said = _engine(path)
            assert code == 0 and "\nnot looked at: whether a copy is damaged" in said, said

        _of_each({"": (_with(1, size=3, crc=zlib.crc32(COPY[:3])), None)}, look)

    def test_what_is_not_there_and_a_folder(self):
        with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder:
            for path in (Path(folder, "gone.exs"), Path(folder)):
                assert _python(path)[0] == "no_file" and _engine(path) == (1, "there is no such file")

# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T2; RF-2, RF-53): Rust reads a number that is written in a
model as the same eight bytes as Python. The stamp of a model depends on it."""
from __future__ import annotations

import json
import random
import struct
import subprocess
import tempfile
from fractions import Fraction
from pathlib import Path

import _rust

#: The ends of what fits, and what is just beyond half of the smallest and of the
#: step after the greatest, which are where rounding goes one way or the other.
ENDS = ("0.0", "-0.0", "5e-324", "2.4703282292062328e-324", "2.4703282292062327e-324", "1e-400", "2.225073858507201e-308",
        "2.2250738585072014e-308", "1.7976931348623157e308", "1.7976931348623158e308", "1.7976931348623157E+308",
        "9007199254740993", "9007199254740993.0", "18446744073709551615", "18446744073709551616", "123456789012345678901234567890",
        "0.1", "0.30000000000000004", "100000000000000000000000.0", "8.5e22", "1e23", "1e16", "1e+16")


def _texts() -> list[str]:
    """300 000 numbers, always the same: of any size, of the sizes that are used, and
    written with more digits than are needed."""
    some = random.Random(20270101)
    found = []
    while len(found) < 150_000:  # any eight bytes that are a finite number
        number = struct.unpack("<d", some.randbytes(8))[0]
        if number - number == 0:
            found.append(repr(number))
    found += [repr(some.gauss(0, 1) * 10.0 ** some.randint(-9, 9)) for _ in range(100_000)]
    for _ in range(25_000):  # half way between two neighbours, and a hair to each side
        number = some.uniform(1, 2) * 2.0 ** some.randint(-40, 80)
        half = (Fraction(number) + Fraction(_after(number))) / 2
        digits = _exact(half)
        found.append(some.choice((digits, digits + "0" * 20 + "1", _exact(half - Fraction(1, 10**60)))))
    found += [f"{some.randrange(10**some.randint(1, 40))}.{some.randrange(10**30):030}e{some.randint(-340, 260)}"
              for _ in range(25_000)]
    return found


def _after(number: float) -> float:
    """The next one that fits."""
    return struct.unpack("<d", struct.pack("<q", struct.unpack("<q", struct.pack("<d", number))[0] + 1))[0]


def _exact(number: Fraction) -> str:
    """All its digits. What is divided by is a power of two, or of ten."""
    places = 0
    while number.denominator != 1:
        number, places = number * 10, places + 1
    digits = str(number.numerator).rjust(places + 1, "0")
    return f"{digits[:-places]}.{digits[-places:]}" if places else digits + ".0"


def _bits(texts: list[str]) -> list[str]:
    """The eight bytes of each one, as Rust reads them."""
    program = _rust.program("ogr3d-model", example="bits")
    with tempfile.TemporaryDirectory(prefix="ogr3d_test_") as folder:
        file = Path(folder, "numbers.json")
        file.write_text("[" + ",\n".join(texts) + "]", encoding="utf-8")
        done = subprocess.run([program, file], capture_output=True, encoding="utf-8", stdin=subprocess.DEVNULL)
    assert done.returncode == 0, done.stderr
    return done.stdout.split()


class TestNumbers:
    def test_300_000_of_them(self):
        texts = _texts()
        assert len(texts) == 300_000 and len(set(texts)) > 299_000
        self._the_same(texts)

    def test_the_ends(self):
        self._the_same(list(ENDS))

    def _the_same(self, texts: list[str]) -> None:
        ours = [struct.pack(">d", float(number)).hex() for number in json.loads("[" + ",".join(texts) + "]")]
        theirs = _bits(texts)
        assert len(theirs) == len(ours)
        other = [f"{text}: {our} in Python and {their} in Rust"
                 for text, our, their in zip(texts, ours, theirs) if our != their]
        assert not other, f"{len(other)} of {len(texts)}: " + "; ".join(other[:5])

    def test_one_that_does_not_fit_is_not_read(self):
        program = _rust.program("ogr3d-model", example="bits")
        for text in ("1e999", "-1e999", "1.7976931348623159e308", "NaN", "Infinity"):
            with tempfile.TemporaryDirectory(prefix="ogr3d_test_") as folder:
                file = Path(folder, "numbers.json")
                file.write_text(f"[1.0, {text}]", encoding="utf-8")
                done = subprocess.run([program, file], capture_output=True, encoding="utf-8", stdin=subprocess.DEVNULL)
            assert done.returncode == 1 and done.stdout == "" and "line 1" in done.stderr, (text, done)

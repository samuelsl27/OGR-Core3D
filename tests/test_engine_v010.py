# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T13; RF-2, RF-3, RF-4, RF-6): the door to Python."""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

import numpy as np
from _rust import COMPILE, ENGINE, engine, program
from ogr3d_core import stamp


def _error(table) -> str:
    try:
        said = engine().probe_table(table)
    except ValueError as error:
        return str(error)
    raise AssertionError(f"it gave {said}")


class TestWhatItIs:
    def test_it_is_compiled_from_the_code_of_this_folder(self):
        folders = {f"ogr3d-{folder.name}": folder for folder in ENGINE.iterdir() if (folder / "build.rs").is_file()}
        old = [piece.name for piece in engine().pieces() if piece.stamp != stamp.of(folders[piece.name])]
        assert not old, f"compiled from another code: {old}. To compile it: {COMPILE}"

    def test_it_says_the_same_as_the_command_line(self):
        done = subprocess.run([program(), "version"], capture_output=True, encoding="utf-8", check=True)
        first, *others = [line.split(" ") for line in done.stdout.splitlines()]
        assert first == ["ogr3d", engine().version()]
        ours = {piece.name: list(piece) for piece in engine().pieces()}
        assert set(ours) == {"ogr3d-base", "ogr3d-model", "ogr3d-terrain", "ogr3d-door", "ogr3d-python"}
        assert [line for line in others if line[0] in ours] == [ours[f"ogr3d-{one}"] for one in ("base", "model", "terrain")]


class TestProbe:
    def test_the_same_bits_as_the_command_line(self):
        some = np.random.default_rng(20261230)
        table = some.normal(size=(5000, 4)) * 10.0 ** some.integers(-12, 12, size=(5000, 4))
        with tempfile.TemporaryDirectory(prefix="ogr3d_test_") as folder:
            file = Path(folder, "table.txt")
            file.write_text("\n".join(";".join(map(repr, row)) for row in table.tolist()), encoding="utf-8")
            done = subprocess.run([program(), "probe", file], capture_output=True, encoding="utf-8", check=True)
        rows, sums = done.stdout.splitlines()
        ours = engine().probe_table(table)
        assert ours[0] == int(rows) == 5000
        assert [n.hex() for n in ours[1]] == [float(n).hex() for n in sums.split(";")]

    def test_however_the_table_is_kept(self):
        table = np.arange(12.0).reshape(4, 3)
        wanted = (4, (18.0, 22.0, 26.0))
        for kind, same in (("rows", table), ("columns", np.asfortranarray(table)), ("a part", np.repeat(table, 2, 1)[:, ::2]),
                           ("integers", table.astype(np.int32)), ("32 bits", table.astype(np.float32)),
                           ("lists", table.tolist()), ("tuples", tuple(map(tuple, table.astype(int).tolist()))),
                           ("arrays", list(table))):
            assert engine().probe_table(same) == wanted, kind
        assert (table == np.arange(12.0).reshape(4, 3)).all()

    def test_one_row_and_one_column(self):
        assert engine().probe_table([[1.5, 2.0, -3.25]]) == (1, (1.5, 2.0, -3.25))
        assert engine().probe_table(np.array([[1.5], [2.0]])) == (2, (3.5,))

    def test_an_empty_table(self):
        for table in ([], np.empty((0, 3))):
            assert _error(table) == "the table has no rows"
        for table in ([[], []], np.empty((2, 0))):
            assert _error(table) == "the table has no columns"

    def test_rows_of_different_length_say_which(self):
        assert _error([[1, 2], [3, 4], [5]]) == "columns in row 3: 1, and in row 1: 2"

    def test_what_is_not_a_finite_number_says_where(self):
        table = np.ones((3, 2))
        table[1, 1] = np.nan
        for same in (table, np.asfortranarray(table), table.tolist()):
            assert _error(same) == "row 2, column 2: NaN is not a finite number"
        assert _error([[1.0, float("inf")]]) == "row 1, column 2: inf is not a finite number"
        assert _error([[1], ["x"]]) == "row 2, column 1: 'x' is not a number"
        assert _error([[1, None]]) == "row 1, column 2: None is not a number"

    def test_what_is_not_a_table(self):
        assert _error([1.0, 2.0]) == _error(np.ones(2)) == "row 1 is not a row of numbers"
        assert _error(3) == "it is not a table: it has no rows"

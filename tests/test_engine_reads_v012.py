# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T44; RF-52, RF-53): the engine reads a model without Python, and reads
the same: each datum, what each one is, and its numbers to the last bit."""
from __future__ import annotations

import json

from _engine_model import data, differences, engine, python
from _models import small
from ogr3d_core import examples, model, project, written


def _examples() -> dict[str, str]:
    found = {}
    for one in examples.ALL:
        with project.open(one.program, one.project) as opened:
            found[one.name] = written.write(opened.model, one.program.name, one.program.version)
    return found


def _same(**texts: str | bytes) -> None:
    for (name, text), theirs in zip(texts.items(), engine(texts.values()), strict=True):
        ours = python(text)
        assert not ours[0].startswith("refused"), f"{name}: {ours}"
        assert ours == data(theirs), f"{name}:\n{differences(ours, theirs)}"


class TestTheSame:
    def test_the_examples(self):
        _same(**_examples())

    def test_one_with_nothing_and_one_with_something_of_everything(self):
        one = small()
        one = one._replace(accepted=(model.Accepted("far_from_origin", (model.AcceptedAbout("f1", "at = (1, 2)"),)),),
                           assumed=(model.Assumed(1, "pieces.hardness", "soft"),), gone=(model.Gone("p9", "Otra"),))
        _same(empty=written.write(model.empty(), "a", "1"), small=written.write(one, "example_slope", "0.1.0"),
              in_bytes=written.write(one, "example_slope", "0.1.0").encode())

    def test_every_kind_that_a_program_can_say(self):
        said = json.loads(written.write(small(), "example_slope", "0.1.0"))
        number = {"kind": "number", "quantity": "length"}
        each = {
            "number": (number, -1.5), "band": ({**number, "above": -1, "below": 0.1, "start": -0.5}, None), "whole": ({"kind": "whole", "least": -3}, -2),
            "yes": ({"kind": "yes_no", "start": True}, None), "no": ({"kind": "yes_no"}, False), "text": ({"kind": "text", "lines": "many"}, 'ñ\n"\\\t斜 \u007f'),
            "choice": ({"kind": "choice", "options": ["b", "a"], "start": "a"}, "b"), "color": ({"kind": "color", "counts": False}, "#ABCdef"),
            "day": ({"kind": "day", "since": 3}, "2028-02-29"), "flat": ({"kind": "point", "axes": 2}, [1, 2.5]), "point": ({"kind": "point"}, [1, -0.0, 1e300]),
            "range": ({"kind": "range", "quantity": "angle", "least": 0, "most": 360, "round": True}, [350, 10]), "piece": ({"kind": "piece", "must": True}, "p1"),
            "material": ({"kind": "material"}, "m1"), "file": ({"kind": "file"}, "f1"), "rule": ({"kind": "faces"}, {"pieces": ["p1", "p2"], "facing": "down"}),
            "face": ({"kind": "faces"}, {"piece": "p1", "point": [1, 2, 3]}), "empty": ({"kind": "faces"}, None), "none": ({"kind": "list", "of": number}, []),
            "many": ({"kind": "list", "least": 1, "most": 9, "of": {"kind": "list", "of": number}, "start": [[1], [2, 3]]}, None),
            "inside": ({"kind": "record", "fields": {"b": number, "a": {"kind": "record"}}}, {"a": {}}),
            "where": ({"kind": "faces", "start": {"pieces": ["p1"]}}, None)}
        program = said["programs"]["example_slope"]
        program["is"], program["data"] = {name: kind for name, (kind, _) in each.items()}, {name: value for name, (_, value) in each.items()}
        _same(said=json.dumps(said), with_its_letters=json.dumps(said, ensure_ascii=False, indent=3))

    def test_numbers(self):
        said = json.loads(written.write(small(), "example_slope", "0.1.0"))
        program = said["programs"]["example_slope"]
        program["is"] = {"all": {"kind": "list", "of": {"kind": "number", "quantity": "length"}}}
        program["data"] = {"all": "those"}
        numbers = ("0", "-0", "-0.0", "1", "-7", "0.1", "1e5", "1E-5", "5e-324", "1e-400", "1.7976931348623157e308", "9007199254740993", "12345678901234567890",
                   "18446744073709551616", "1" * 300, "-9223372036854775808", "0.1000000000000000055511151231257827021181583404541015625", "2.2250738585072011e-308")
        _same(said=json.dumps(said).replace('"those"', f"[{', '.join(numbers)}]"))


class TestThatItSaysWhere:
    def test_a_number_that_is_not_the_same(self):
        one = written.write(small(), "example_slope", "0.1.0")
        ours, (theirs,) = python(one), engine([one.replace("19.0", "19.000000000000004")])
        assert differences(ours, data(theirs)) == ("Python: .materials.1.unit_weight n 4033000000000000\n"
                                             "engine: .materials.1.unit_weight n 4033000000000001")

    def test_one_that_cannot_be_read(self):
        assert engine(["[]"]) == [["refused: it is not a project of these programs"]]
        assert python("[]")[0].startswith("refused: ")

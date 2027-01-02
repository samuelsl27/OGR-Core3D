# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T46; RF-51 to RF-53): the fingerprint that the engine gives each program is
the one that Python gives. That of the 500 projects that are made by chance is looked at with
them, in test_by_chance_v012."""
from __future__ import annotations

import copy
import json

from _engine_model import engine, fingerprints
from _models import small, version_two
from ogr3d_core import examples, fingerprint, form, project, written


def _ours(text: str) -> dict[str, str]:
    one = written.read(text).model
    return {name: fingerprint.of(one, kept) for name, kept in sorted(one.programs.items())}


class TestTheSame:
    def test_the_examples(self):
        for one in examples.ALL:
            with project.open(one.program, one.project) as opened:
                (theirs,) = engine([written.write(opened.model, one.program.name, "1")])
                assert fingerprints(theirs) == {one.program.name: opened.fingerprint()}, one.name

    def test_two_programs_in_the_same_project(self):
        said = json.loads(written.write(small(), "example_slope", "1"))
        other = {"version": 1, "groups": ["example_drainage"], "data": {"steel": "m1", "gone": "p7", "where": {"piece": "p2", "point": [1, 2, 3]}},
                 "is": {"steel": {"kind": "material"}, "gone": {"kind": "piece"}, "where": {"kind": "faces"}, "no": {"kind": "text", "counts": False}}}
        said["programs"]["example_other"] = other
        second = copy.deepcopy(said)
        second["programs"]["example_other"]["data"]["no"] = "x"
        second["materials"][0]["groups"]["example_drainage"] = {"drained": True}
        texts = [json.dumps(said), json.dumps(second)]
        one, two = (fingerprints(theirs) for theirs in engine(texts))
        assert [one, two] == [_ours(text) for text in texts] and len(one) == 2
        assert one["example_other"] != two["example_other"] and one["example_slope"] != two["example_slope"]

    def test_a_version_that_is_still_to_come(self):
        text = written.write(small(), "example_slope", "1")
        with version_two():
            new = written.read(text).model
            later = [written.write(one, "example_slope", "1") for one in (new, new._replace(stages=("2027-01-01",)))]
            same, other = (fingerprints(theirs) for theirs in engine(later, form.common()))
            assert same == _ours(later[0]) and other == _ours(later[1])
        assert same == _ours(text) != other

# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T43; RF-51): the fingerprint that a program is given of the model. It
changes if anything changes that reaches its calculation, and with nothing else."""
from __future__ import annotations

import copy
import hashlib
import json
import struct
import tempfile
from dataclasses import replace
from pathlib import Path

from _each_datum import changed, every
from _models import small, version_two
from _programs import ANCHORS, PLAIN, ROCKS
from ogr3d_core import examples, fingerprint, kinds, model, project, written
from ogr3d_core.addon import Addon
from ogr3d_core.model import Model

#: What counts of what every project has. Written here by hand, and not taken from the format.
COMMON = {"project.origin", "pieces", "pieces.*.role", "pieces.*.material", "pieces.*.file",
          "materials.*.unit_weight", "materials.*.saturated_unit_weight", "files.*.sha256", "files.*.unit"}
_RULE = {"where.pieces", "where.pieces.*", "where.dip", "where.dip_direction", "where.elevation", "where.facing"}
#: And of what each program of the examples adds.
ADDED = {
    "slope_stability": {"materials.*.groups.example_strength.cohesion", "materials.*.groups.example_strength.friction_angle",
                        "programs.example_slope.data.supports", "programs.example_slope.data.supports.*.length",
                        *(f"programs.example_slope.data.supports.*.{one}" for one in _RULE)},
    "rockfall": {"materials.*.groups.example_bounce.normal_restitution", "materials.*.groups.example_bounce.tangential_restitution",
                 *(f"programs.example_rockfall.data.{one}" for one in ("sources", "sources.*.line", "sources.*.line.*", "sources.*.rocks"))},
    "runout": {"materials.*.groups.example_flow.basal_friction_angle", "materials.*.groups.example_flow.pore_pressure_ratio",
               "programs.example_runout.data.moving", "programs.example_runout.data.duration"},
    "stress_strain": {*(f"materials.*.groups.{one}" for one in ("example_strength.cohesion", "example_strength.friction_angle",
                                                               "example_stiffness.young_modulus", "example_stiffness.poisson_ratio")),
                      *(f"programs.example_stress.data.{one}" for one in (
                          "supports", "supports.*.x", "supports.*.y", "supports.*.z", "loads", "loads.*.pressure", "loads.*.where.piece",
                          "loads.*.where.point")), *(f"programs.example_stress.data.supports.*.{one}" for one in _RULE)},
}


def _said(one: Model, program: str = "example_slope") -> dict:
    return json.loads(written.write(one, program, "1"))


def _of(said: dict, program: str) -> str:
    one = written.read(json.dumps(said)).model
    return fingerprint.of(one, one.programs[program])


def _examples() -> dict[str, tuple[dict, str]]:
    found = {}
    for one in examples.ALL:
        with project.open(one.program, one.project) as opened:
            found[one.name] = _said(opened.model), one.program.name
    return found


class TestEachDatum:
    def test_it_changes_only_with_those_that_count(self):
        for name, (said, program) in _examples().items():
            before, moves, stays = _of(said, program), set(), set()
            for one in every(said):
                new = changed(said, one)
                if new is not None:
                    (stays if _of(new, program) == before else moves).add(one.called)
            # a used material or file that is taken out, and which groups of properties are the program's
            expected = COMMON | ADDED[name] | {"materials", "files", f"programs.{program}.groups", f"programs.{program}.groups.*"}
            if name == "stress_strain":  # it has no file, so there is nothing to change
                expected -= {"files", "files.*.sha256", "files.*.unit", "pieces.*.file"}
            assert moves == expected, (name, moves ^ expected)
            # and it has really looked at the others. None of them counts in one place and not in another
            assert not moves & stays, (name, moves & stays)
            assert stays >= {"project.title", "project.author", "project.company", "project.comments", "project.seen_in", "pieces.*.name",
                             "materials.*.name", "materials.*.color", "saved_by.program", "last.piece", f"programs.{program}.version"}, name

    def test_a_name_that_a_program_keeps(self):
        said, program = _examples()["slope_stability"]
        named, before = copy.deepcopy(said), _of(said, program)
        named["programs"][program]["data"]["supports"][0]["name"] = "Otros"
        assert _of(named, program) == before


class TestTheirPlace:
    def test_the_order_of_the_pieces(self):
        said, program = _examples()["slope_stability"]
        before = _of(said, program)
        for a, b in ((2, 3), (3, 4), (0, 5)):
            other = copy.deepcopy(said)
            row = other["pieces"]
            row[a], row[b] = row[b], row[a]
            assert _of(other, program) != before, (a, b)

    def test_that_of_the_materials_and_of_the_files_is_the_same(self):
        said, program = _examples()["slope_stability"]
        before = _of(said, program)
        said["materials"].reverse()
        assert _of(said, program) == before

    def test_their_identities_are_the_same(self):
        # a piece counts by its place, and a material and a file, by what they have
        for said, program in _examples().values():
            text = json.dumps(said)
            for letter in "pmf":
                for number in range(1, 7):
                    text = text.replace(f'"{letter}{number}"', f'"{letter}{number + 50}"').replace(f"files/{letter}{number}_",
                                                                                                f"files/{letter}{number + 50}_")
            other = json.loads(text)
            other["last"] = {"piece": 60, "material": 60, "file": 60}
            assert other["pieces"] != said["pieces"] and _of(other, program) == _of(said, program)

    def test_two_materials_with_the_same_in_them(self):
        said, program = _examples()["slope_stability"]
        before = _of(said, program)
        twin = {**copy.deepcopy(said["materials"][1]), "id": "m4", "name": "Otra arcilla", "color": "#000000"}
        said["materials"].append(twin)
        said["last"]["material"] = 4
        said["pieces"][3]["material"] = "m4"
        assert _of(said, program) == before


class TestWhatIsNotUsed:
    def test_a_material_and_a_file(self):
        said, program = _examples()["slope_stability"]
        before = _of(said, program)
        said["materials"].append({"id": "m4", "name": "Grava", "color": "#000000", "unit_weight": 21.0})
        said["files"].append({**said["files"][0], "id": "f2", "name": "b.xyz", "inside": "files/f2_b.xyz", "sha256": "0" * 64})
        said["last"].update(material=4, file=2)
        assert _of(said, program) == before
        said["pieces"][1]["material"] = "m4"
        assert _of(said, program) != before

    def test_a_material_that_only_the_program_uses(self):
        with project.new(ANCHORS) as one:
            for name in ("Arcilla", "Acero"):
                one.do("material.add", name=name, unit_weight=20)
            one.do("piece.add", name="Suelo", role="layer", material="Arcilla")
            one.do("example_anchors.anchor.add", name="A1", head=(0, 0, 0), steel="Acero", length=5)
            before = one.fingerprint()
            one.do("material.set", material="Acero", unit_weight=78.5)
            assert one.fingerprint() != before

    def test_what_is_of_another_program(self):
        # its data, and its properties in the same materials
        said, program = _examples()["stress_strain"]
        before = _of(said, program)
        said["groups"]["example_rock"] = {"version": 1, "is": {"gsi": {"kind": "number", "quantity": "dimensionless"}}}
        said["materials"][0]["groups"]["example_rock"] = {"gsi": 55.0}
        said["programs"]["example_rocks"] = {"version": 1, "groups": ["example_rock"], "is": {"block": {"kind": "piece"}}, "data": {"block": "p2"}}
        assert _of(said, program) == before
        theirs = _of(said, "example_rocks")
        said["materials"][0]["groups"]["example_rock"]["gsi"] = 60.0
        assert _of(said, program) == before and _of(said, "example_rocks") != theirs
        # and it is the other way round too, but for what the two of them have
        theirs = _of(said, "example_rocks")
        said["materials"][0]["groups"]["example_strength"]["cohesion"] = 13.0
        assert _of(said, "example_rocks") == theirs and _of(said, program) != before

    def test_what_is_as_it_started(self):
        said, program = _examples()["stress_strain"]
        before = _of(said, program)
        fixed = said["programs"][program]["data"]["supports"][1]
        assert False in (fixed["x"], fixed["y"], fixed["z"])
        for axis in "xyz":
            if not fixed[axis]:
                del fixed[axis]
        said["materials"][2]["groups"]["example_strength"] = {}
        assert _of(said, program) == before


class TestVersions:
    def test_a_later_version_of_the_format(self):
        text = written.write(small(), "example_slope", "0.1.0")
        before = fingerprint.of(small(), small().programs["example_slope"])
        with version_two():
            new = written.read(text).model
            assert new.pieces[0].hardness == "soft"
            assert fingerprint.of(new, new.programs["example_slope"]) == before
            # what it has of new does count, when it is not what it starts with
            for other in (new._replace(stages=("2027-01-01",)), new._replace(pieces=(new.pieces[0]._replace(hardness="hard"), new.pieces[1])),
                          new._replace(materials=(new.materials[0]._replace(porosity=0.3),)),
                          new._replace(project=new.project._replace(site="Norte"))):
                assert fingerprint.of(other, other.programs["example_slope"]) != before


class TestOfAProject:
    def test_it_is_the_same_after_saving_it(self):
        for one in examples.ALL:
            with project.open(one.program, one.project) as opened, tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder:
                before = opened.fingerprint()
                assert len(before) == 64 and int(before, 16) and before == fingerprint.of(opened.model, opened.model.programs[one.program.name])
                opened.save(Path(folder) / "a")
                with project.open(one.program, opened.path) as again:
                    assert again.fingerprint() == before

    def test_it_follows_what_is_done(self):
        with project.new(ANCHORS) as one:
            before = one.fingerprint()
            one.do("project.set", title="Otro", comments="Otro")
            one.do("project.units", seen_in="imperial_psf")
            assert one.fingerprint() == before
            one.do("piece.add", name="Suelo", role="terrain")
            after = one.fingerprint()
            assert after != before
            one.undo()
            assert one.fingerprint() == before
            one.redo()
            assert one.fingerprint() == after

    def test_a_program_that_keeps_nothing_yet(self):
        # it is the one that it has with what its data start with
        with project.new(ANCHORS) as one:
            before = one.fingerprint()
            one.do("example_anchors.method", method="refined")
            assert one.fingerprint() != before
            one.do("example_anchors.method", method="simple")
            assert "example_anchors" in one.model.programs and one.fingerprint() == before
        with project.new(Addon("example_plain", "1", ".exp")) as one:
            assert len(one.fingerprint()) == 64

    def test_its_groups_are_all_those_that_it_adds(self):
        # also one without which it can calculate: if it is there, it reaches the calculation
        with project.new(replace(ANCHORS, needs=())) as one:
            one.do("material.add", name="Arcilla", unit_weight=19)
            one.do("piece.add", name="Suelo", role="layer", material="Arcilla")
            before = one.fingerprint()
            one.do("material.example_strength", material="Arcilla", cohesion=12)
            assert one.fingerprint() != before
            one.do("example_anchors.method", method="refined")
            assert one.model.programs["example_anchors"].groups == ("example_strength",)
            # and the same model, for a program that does not have them
            with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder:
                one.save(Path(folder) / "a")
                with project.open(ROCKS, one.path) as other:
                    theirs = other.fingerprint()
                one.do("material.example_strength", material="Arcilla", cohesion=13)
                one.save()
                with project.open(ROCKS, one.path) as other:
                    assert other.fingerprint() == theirs
        assert PLAIN.groups == {}


def _text(said: str) -> bytes:
    return struct.pack("<Q", len(said.encode())) + said.encode()


def _record(**those: bytes) -> bytes:
    return b"r" + struct.pack("<Q", len(those)) + b"".join(_text(name) + one for name, one in those.items())


def _list(*those: bytes) -> bytes:
    return b"l" + struct.pack("<Q", len(those)) + b"".join(those)


def _number(value: float) -> bytes:
    return b"n" + struct.pack("<d", value)


class TestHowItIsWorkedOut:
    """Done here by hand, byte by byte, as it is told in the document of the format."""

    def test_an_empty_one(self):
        with project.new(Addon("example_plain", "1", ".exp")) as one:
            assert one.fingerprint() == _sha(_record(pieces=_list(), programs=_record(data=_record()), project=_record()))

    def test_one_with_something_of_everything(self):
        one = small()
        one = one._replace(files=(one.files[0], *one.files[1:]), pieces=(*one.pieces, one.pieces[1]._replace(id="p3", material="m7")))
        is_ = kinds.record({"where": kinds.faces(), "one": kinds.piece(), "name": kinds.text(counts=False), "many": kinds.whole(),
                            "yes": kinds.yes_no(), "other": kinds.text(), "band": kinds.many(kinds.number("length")), "point": kinds.point(),
                            "steel": kinds.material(), "when": kinds.day(), "from_file": kinds.file(), "wrong": kinds.piece(),
                            "empty": kinds.number("length"), "start": kinds.number("length", start=2)})
        data = kinds.admit(is_, {"where": {"pieces": ["p2", "p1"], "dip_direction": [350, 10]}, "one": "p2", "name": "x", "many": -3, "yes": True,
                                 "other": "ñ", "band": [1, 2], "point": [1, 2, 3], "steel": "m1", "when": "2027-01-01", "from_file": "f1",
                                 "wrong": "p9", "start": 2}, ())
        clay = _record(groups=_record(example_strength=_record(cohesion=_number(12), friction_angle=_number(24))), unit_weight=_number(19))
        copy_of = _record(sha256=b"t" + _text("0123456789abcdef" * 4), unit=b"t" + _text("m"))
        layer = b"t" + _text("layer")
        expected = _record(
            pieces=_list(_record(file=copy_of, role=b"t" + _text("terrain")), _record(material=clay, role=layer), _record(material=b"-", role=layer)),
            programs=_record(data=_record(
                band=_list(_number(1), _number(2)), from_file=copy_of, many=b"w" + struct.pack("<q", -3), one=b"p" + struct.pack("<Q", 2),
                other=b"t" + _text("ñ"), point=_list(_number(1), _number(2), _number(3)), steel=clay, when=b"t" + _text("2027-01-01"),
                where=_record(dip_direction=_list(_number(350), _number(10)), pieces=_list(b"p" + struct.pack("<Q", 2), b"p" + struct.pack("<Q", 1))),
                wrong=b"-", yes=b"y")),
            project=_record(origin=_list(_number(680000), _number(4160000))))
        assert fingerprint.of(one, model.Program(1, ("example_strength", "example_other"), is_, data)) == _sha(expected)


def _sha(said: bytes) -> str:
    return hashlib.sha256(said).hexdigest()

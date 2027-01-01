# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T8; RF-24, RF-32, RF-60): a model is never changed. To change it is
to have another one, which shares with it all that is the same. Each piece, material and
file has an identity, and that of one that is taken out is not given again."""
from __future__ import annotations

import keyword

from _notices import caught
from ogr3d_core import form, model
from ogr3d_core.model import File, Material, Model, Piece


def _three() -> Model:
    one = model.empty()
    for name in ("Ground", "Clay", "Gravel"):
        one, _ = model.add(one, Piece("", name, "layer", None, None))
    return one


class TestModel:
    def test_an_empty_one(self):
        one = model.empty()
        assert (one.pieces, one.materials, one.files, one.gone) == ((), (), (), ())
        assert one.project.seen_in == "metric_kpa" and one.project.author == "" and one.project.origin is None
        assert one.last == (0, 0, 0) and one == model.empty() and hash(one) == hash(model.empty())

    def test_changing_one_piece_shares_the_others(self):
        before = _three()
        after = model.put(before, before.pieces[1]._replace(name="Silt"))
        assert [one.name for one in after.pieces] == ["Ground", "Silt", "Gravel"]
        assert [one.name for one in before.pieces] == ["Ground", "Clay", "Gravel"]
        assert after.pieces[0] is before.pieces[0] and after.pieces[2] is before.pieces[2]
        assert after.materials is before.materials and after != before

    def test_it_cannot_be_changed(self):
        one = _three()
        assert caught(setattr, one, "pieces", (), error=AttributeError)
        assert caught(setattr, one.pieces[0], "name", "x", error=AttributeError)
        assert caught(lambda: one.pieces.append(1), error=AttributeError)

    def test_an_identity_is_not_given_again(self):
        one = _three()
        assert [piece.id for piece in one.pieces] == ["p1", "p2", "p3"] and one.last.piece == 3
        one = model.take_out(one, "p3")
        one, new = model.add(one, Piece("", "Gravel", "layer", None, None))  # with the same name, and it is another one
        assert new == "p4" and [piece.id for piece in one.pieces] == ["p1", "p2", "p4"]
        for identity in ("p1", "p2", "p4"):
            one = model.take_out(one, identity)
        assert model.add(one, Piece("", "Clay", "layer", None, None))[1] == "p5"

    def test_each_class_has_its_letter_and_its_count(self):
        one, material = model.add(_three(), Material("", "Clay", "#b5835a", 19.0, None, model.NO_GROUPS))
        one, file = model.add(one, File("", "a.xyz", "", 3, "0" * 64, "2027-01-01", "m", None, None))
        assert (material, file, one.last) == ("m1", "f1", (3, 1, 1))
        assert model.find(one, "m1").name == "Clay" and model.find(one, "f1").name == "a.xyz" and model.find(one, "p9") is None

    def test_what_is_taken_out_is_remembered_by_its_last_name(self):
        one = _three()
        one = model.put(one, one.pieces[1]._replace(name="Silt"))
        one = model.take_out(one, "p2")
        assert one.gone == (("p2", "Silt"),) and model.find(one, "p2") is None

    def test_what_is_not_there_cannot_be_changed(self):
        # it is a mistake of this code, and not of who uses it
        assert caught(model.take_out, _three(), "p7", error=LookupError)
        assert caught(model.put, _three(), Piece("p7", "x", "layer", None, None), error=LookupError)


class TestFormat:
    def test_it_has_what_the_format_says(self):
        fields = form.common()["model"]["fields"]
        beside = {"format", "saved_by", "units", "positive"}  # of the file, and not of the model
        assert list(Model._fields) == [name for name in fields if name not in beside]
        seen = 0
        for name, kind in model.PARTS.items():
            inside = fields[name].get("of", fields[name])
            assert list(kind._fields) == [f"{one}_" if keyword.iskeyword(one) else one for one in inside["fields"]], name
            seen += 1
        assert seen == len(Model._fields) == 10

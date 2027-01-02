# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
# What was done in a project, order by order, to do it again. Written with example_slope 0.1.0.
# Its numbers are in m, kN, kPa, s, t, kJ and degrees, and compression is positive, whatever the units
# it is seen in.
import sys
from pathlib import Path

from ogr3d_core import project
from ogr3d_core.examples.programs import SLOPE as PROGRAM

HERE = Path(__file__).parent
# Where its files are looked for: in folders, or in projects that have them. First by what they have
# inside, and then by their name. To bring another file, change its «path», and take out «bytes» and
# «sha256».
LOOK_IN = [HERE]
# Where it is saved. If there is a file there already, it is not lost.
SAVE_AS = HERE / "slope_stability.exs"


def say(notice):
    print(notice.text("en"), file=sys.stderr)


with project.new(PROGRAM, seen_in="metric_kpa", author="", company="", look_in=LOOK_IN, tell=say) as one:
    one.do("project.set", title="Ladera norte", comments="Los números son inventados: no es para calcular.")
    one.do(
        "file.bring",
        path="ladera.xyz",
        unit="m",
        from_=[680100, 4160300],
        to=[680300, 4160450],
        day="2027-01-01",
        bytes=8736,
        sha256="30c81892fabe8800532dd010894867e1feb8e123c2ef18d72b7bd6c72cfba1b5",
    )
    one.do("material.add", name="Relleno", color="#c2b280", unit_weight=18)
    one.do("material.add", name="Arcilla", color="#b5835a", unit_weight=19, saturated_unit_weight=20.5)
    one.do("material.add", name="Roca", color="#8a8d8f", unit_weight=26)
    one.do("material.example_strength", material="Relleno", cohesion=2, friction_angle=32)
    one.do("material.example_strength", material="Arcilla", cohesion=12, friction_angle=24)
    one.do("material.example_strength", material="Roca", cohesion=250, friction_angle=42)
    one.do("piece.add", name="Terreno", role="terrain", file="ladera.xyz")
    one.do("piece.add", name="Límite", role="boundary")
    one.do("piece.add", name="Capa de relleno", role="layer", material="Relleno")
    one.do("piece.add", name="Capa de arcilla", role="layer", material="Arcilla")
    one.do("piece.add", name="Capa de roca", role="layer", material="Roca")
    one.do("piece.add", name="Nivel freático", role="water")
    one.do(
        "example_slope.support.add",
        name="Bulones",
        where={"pieces": ["Capa de arcilla"], "dip": [45, 90], "facing": "up"},
        length=9,
    )
    one.save(SAVE_AS)

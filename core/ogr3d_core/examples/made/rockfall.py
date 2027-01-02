# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
# What was done in a project, order by order, to do it again. Written with example_rockfall 0.1.0.
# Its numbers are in m, kN, kPa, s, t, kJ and degrees, and compression is positive, whatever the units
# it is seen in.
import sys
from pathlib import Path

from ogr3d_core import project
from ogr3d_core.examples.programs import ROCKFALL as PROGRAM

HERE = Path(__file__).parent
# Where its files are looked for: in folders, or in projects that have them. First by what they have
# inside, and then by their name. To bring another file, change its «path», and take out «bytes» and
# «sha256».
LOOK_IN = [HERE]
# Where it is saved. If there is a file there already, it is not lost.
SAVE_AS = HERE / "rockfall.exr"


def say(notice):
    print(notice.text("en"), file=sys.stderr)


with project.new(PROGRAM, seen_in="metric_kpa", author="", company="", look_in=LOOK_IN, tell=say) as one:
    one.do("project.set", title="Escarpe de la carretera", comments="Los números son inventados: no es para calcular.")
    one.do(
        "file.bring",
        path="escarpe.xyz",
        unit="m",
        from_=[0, 0],
        to=[150, 60],
        day="2027-01-01",
        bytes=6295,
        sha256="27ca7936dc1fd7e07b594a2dfc0072354d04eea7046c962ce6efab991485bd06",
    )
    one.do("material.add", name="Roca desnuda", color="#8a8d8f")
    one.do("material.add", name="Derrubios", color="#c2b280")
    one.do("material.example_bounce", material="Roca desnuda", normal_restitution=0.35, tangential_restitution=0.85)
    one.do("material.example_bounce", material="Derrubios", normal_restitution=0.3, tangential_restitution=0.7)
    one.do("piece.add", name="Terreno", role="terrain", file="escarpe.xyz")
    one.do("piece.add", name="Pared", role="zone", material="Roca desnuda")
    one.do("piece.add", name="Pie del escarpe", role="zone", material="Derrubios")
    one.do(
        "example_rockfall.source.add",
        name="Cornisa",
        line=[[18, 10, 60.1], [19, 30, 60.3], [18, 50, 60.5]],
        rocks=200,
    )
    one.do("example_rockfall.source.add", name="Repisa", line=[[25, 20, 40.2], [25, 40, 40.4]], rocks=50)
    one.save(SAVE_AS)

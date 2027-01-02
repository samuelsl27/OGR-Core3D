# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
# What was done in a project, order by order, to do it again. Written with example_runout 0.1.0.
# Its numbers are in m, kN, kPa, s, t, kJ and degrees, and compression is positive, whatever the units
# it is seen in.
import sys
from pathlib import Path

from ogr3d_core import project
from ogr3d_core.examples.programs import RUNOUT as PROGRAM

HERE = Path(__file__).parent
# Where its files are looked for: in folders, or in projects that have them. First by what they have
# inside, and then by their name. To bring another file, change its «path», and take out «bytes» and
# «sha256».
LOOK_IN = [HERE]
# Where it is saved. If there is a file there already, it is not lost.
SAVE_AS = HERE / "runout.exm"


def say(notice):
    print(notice.text("en"), file=sys.stderr)


with project.new(PROGRAM, seen_in="metric_kpa", author="", company="", look_in=LOOK_IN, tell=say) as one:
    one.do("project.set", title="Alcance en el valle", comments="Los números son inventados: no es para calcular.")
    one.do(
        "file.bring",
        path="valle.xyz",
        unit="m",
        from_=[-200, 0],
        to=[300, 200],
        day="2027-01-01",
        bytes=5081,
        sha256="34fa67f29309a1a8a5fcf77e9f6f90d30302c37642351ba215298498811479a9",
    )
    one.do("material.add", name="Masa suelta", color="#a0784f", unit_weight=20)
    one.do("material.example_flow", material="Masa suelta", basal_friction_angle=14, pore_pressure_ratio=0.25)
    one.do("piece.add", name="Terreno", role="terrain", file="valle.xyz")
    one.do("piece.add", name="Masa", role="body", material="Masa suelta")
    one.do("example_runout.run", moving="Masa", duration=120)
    one.save(SAVE_AS)

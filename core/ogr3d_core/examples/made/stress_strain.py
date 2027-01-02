# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
# What was done in a project, order by order, to do it again. Written with example_stress 0.1.0.
# Its numbers are in m, kN, kPa, s, t, kJ and degrees, and compression is positive, whatever the units
# it is seen in.
import sys
from pathlib import Path

from ogr3d_core import project
from ogr3d_core.examples.programs import STRESS as PROGRAM

HERE = Path(__file__).parent
# Where its files are looked for: in folders, or in projects that have them. First by what they have
# inside, and then by their name. To bring another file, change its «path», and take out «bytes» and
# «sha256».
LOOK_IN = [HERE]
# Where it is saved. If there is a file there already, it is not lost.
SAVE_AS = HERE / "stress_strain.exd"


def say(notice):
    print(notice.text("en"), file=sys.stderr)


with project.new(PROGRAM, seen_in="metric_mpa", author="", company="", look_in=LOOK_IN, tell=say) as one:
    one.do("project.set", title="Zapata sobre dos capas", comments="Los números son inventados: no es para calcular.")
    one.do("material.add", name="Arcilla", color="#b5835a", unit_weight=19, saturated_unit_weight=20.5)
    one.do("material.add", name="Arena densa", color="#d8c27a", unit_weight=20)
    one.do("material.add", name="Hormigón", color="#b9b9b9", unit_weight=25)
    one.do("material.example_strength", material="Arcilla", cohesion=12, friction_angle=24)
    one.do("material.example_strength", material="Arena densa", cohesion=0, friction_angle=38)
    one.do("material.example_stiffness", material="Arcilla", young_modulus=15000, poisson_ratio=0.35)
    one.do("material.example_stiffness", material="Arena densa", young_modulus=60000, poisson_ratio=0.3)
    one.do("material.example_stiffness", material="Hormigón", young_modulus=30000000, poisson_ratio=0.2)
    one.do("piece.add", name="Capa de arena densa", role="layer", material="Arena densa")
    one.do("piece.add", name="Capa de arcilla", role="layer", material="Arcilla")
    one.do("piece.add", name="Zapata", role="body", material="Hormigón")
    one.do(
        "example_stress.support.add",
        where={"pieces": ["Capa de arena densa"], "facing": "down"},
        x=True,
        y=True,
        z=True,
    )
    one.do("example_stress.support.add", where={"pieces": ["Capa de arena densa"], "dip": [90, 90]}, x=True, y=True)
    one.do("example_stress.support.add", where={"pieces": ["Capa de arcilla"], "dip": [90, 90]}, x=True, y=True)
    one.do("example_stress.load.add", where={"piece": "Zapata", "point": [0, 0, 19]}, pressure=150)
    one.save(SAVE_AS)

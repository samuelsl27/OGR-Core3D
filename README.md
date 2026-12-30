# OGR Core3D

**What the 3D programs of the [OpenGeoRock](https://opengeorock.org) suite share**: the ground
model, the files, the results and the window.

[Versión en español](README.es.md)

> **Status: no code yet.** The constitution is approved and the first specification comes next.

## What it is, and what it is not

It is not a program. Four programs will be built on it, each in its own repository and installed on
its own:

| Program | What it answers |
|---|---|
| **OGR Slip3D** (first) | How safe is a slope, and where does it fail? |
| **OGR MoveBlock** | How far does a falling rock go, with how much energy, and how high? |
| **OGR Move** | If it moves, how far does it run, and how hard does it hit? |
| **OGR FEM3D** | How much does the ground move, and does it hold? |

| Here | In each program |
|---|---|
| The ground as an ordered list of pieces, and what is at each point | Its method of analysis |
| Strength laws, meshing, equation solvers and seepage | The laws only it uses |
| The model file, the commands, undo, import and export, the report | Its own commands |
| The window, the 3D view and the shared tables | Its dialogs and result views |

All the computation is written in Rust; the window and the files, in Python with Qt.

## Where to read

The working documents are in Spanish:

- [Mission](spec/constitution/mission.md), [principles](spec/constitution/principles.md) and
  [technology](spec/constitution/tech-stack.md)
- [Conventions](spec/constitution/convenios.md): signs, components, units and axes
- [Interface guide](spec/constitution/guia-de-interfaz.md)
- [Roadmap](spec/constitution/roadmap.md)
- [Why five repositories, and which language for each layer](docs/decisiones/ADR-0001-cinco-repositorios-y-un-lenguaje-por-capa.md)

## Licence

**GNU Affero General Public License v3.0 or later** (AGPL-3.0-or-later). The full text is in
[`LICENSE`](LICENSE).

- You may use it freely, **including for professional engineering work**, and bill that work
  without paying or publishing anything.
- If you **modify** it and let others use your version **remotely over a network**, you must offer
  them the source of your version.
- **There is no warranty of any kind.** Results must be checked against independent calculations
  before anything is based on them. A project is signed by a person, not by a program.

Contributions are accepted under the terms of [`CLA.md`](CLA.md); see
[`CONTRIBUTING.md`](CONTRIBUTING.md).

© 2026 Samuel Sáez López.

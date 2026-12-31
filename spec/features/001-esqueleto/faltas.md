# Faltas 001. Romper a propósito las pruebas del reparto

Tarea T38, [RF-31](spec.md). Hecho el 2026-12-31, sobre el commit `97d2e60`, en Windows 11.

**Cómo se ha hecho.** Se pone una falta en el código de verdad, se pasa la prueba que tiene que verla y se apunta lo que dice. Una cada vez, y siempre en una copia: la carpeta de trabajo no se ha tocado. Antes de empezar, sin ninguna falta, esas mismas pruebas pasan en la copia.

**Resultado: 44 faltas, y las 44 se ven.** Ninguna deja dar por buena la pasada, que acaba en «no vale para publicar» (`DO NOT PUBLISH`).

En la columna «Qué dijo», *(el nombre inventado)* y *(un correo)* están en lugar de lo que se escribió: si se dejara aquí, la comprobación lo encontraría también en este archivo. No es una suposición: al escribirlo se quedó dentro un nombre de los prohibidos, y la prueba lo dijo, con su línea.

## Lo que se promete

| Requisito | Qué se rompió | Qué dijo |
|---|---|---|
| RF-17 | El núcleo ofrece una función que no está en la lista | `ogr3d_core.engines.count is offered and is not in promised.toml. It is: () -> int` |
| RF-17 | El núcleo deja de ofrecer una que está | `ogr3d_core.engines.linked is in promised.toml and is not offered` |
| RF-17 | Una función pide algo más que antes | `ogr3d_core.engines.linked has changed. In promised.toml: () -> Path \| None. In the code: (deep: bool = False) -> Path \| None` |
| RF-17 | Una pieza de Rust ofrece algo que no está en la lista | `ogr3d_base::ONE is offered and is not in promised.toml. It is: const u8` |
| RF-17 | Una pieza de Rust deja de ofrecer algo que está | `ogr3d_base::Failure is in promised.toml and is not offered` |
| RF-17 | Algo de una pieza de Rust deja de ser lo que era | `ogr3d_terrain::PIECE has changed. In promised.toml: const Piece. In the code: static Piece` |
| RF-17 | Algo público en Rust a lo que no se llega desde fuera | No compila: `error: unreachable 'pub' item`, con el archivo y la línea |
| RF-18 | Algo nuevo en la lista, sin su línea en el registro de cambios | `ogr3d_core.promised.count is new since v0.1.0, and CHANGELOG.md does not say it in 0.1.1` |
| RF-18 | Algo que se quita, subiendo solo el tercer número | `ogr3d_core.promised.load is not there since v0.1.0: the version has to be 0.2.0 or later, and it is 0.1.1` |
| RF-20 | Algo que se quita, sin decir qué tiene que hacer cada programa | `ogr3d_core.promised.load is not there since v0.1.0, and CHANGELOG.md does not say in 0.2.0 what each program has to do` |
| RF-19 | Rust dice una versión y Python otra | `engine/Cargo.toml: 0.2.0.dev0, and the others say 0.1.0.dev0` |
| RF-19 | La etiqueta dice otra versión | `tag v0.3.0: 0.3.0, and the repository says 0.1.0.dev0` |
| RF-19 | Se repite un número ya publicado | `v0.1.0 is already another commit: this one needs a version of its own` |

Las de RF-18 y RF-20, y la última de RF-19, necesitan una etiqueta anterior. Se han hecho en una copia en la que la v0.1.0 ya había salido.

## Las capas

| Requisito | Qué se rompió | Qué dijo |
|---|---|---|
| RF-22 | Una pieza usa a otra que no tiene permitida | `engine/terrain/Cargo.toml: ogr3d-terrain uses ogr3d-promised, and pieces.toml does not let it` |
| RF-22 | Una pieza no está en la lista de quién usa a quién | `engine/pieces.toml: ogr3d-promised is not there` |
| RF-23 | Una pieza que no es la puerta depende de Python | `ogr3d-terrain reaches Python: ogr3d-terrain > pyo3 > pyo3-ffi`, y lo mismo de la línea de órdenes, que la usa |
| RF-24 | El núcleo usa Qt, escrito en el código | `core/ogr3d_core/versions.py:19: it uses PySide6.QtCore` |
| RF-24 | El núcleo usa Qt a escondidas, con el nombre partido y el error callado | `ogr3d_core.checks.verdict loads PySide6` |
| RF-24 | El núcleo usa la ventana | `core/ogr3d_core/versions.py:19: it uses ogr3d_gui` |
| RF-25 | El motor nombra a un programa | `engine/base/src/lib.rs:23: OGR Slip` |
| RF-25 | El núcleo nombra a un programa | `core/ogr3d_core/versions.py:17: ogr_fem` |
| RF-25 | La ventana nombra a un programa | `gui/ogr3d_gui/messages.py:26: MoveBlock` |
| RF-36 | La ventana usa una parte de Qt que no está en su paquete básico | `gui/ogr3d_gui/about.py:13: QtCharts is not in the basic package of Qt` |

## Lo que se publica

| Requisito | Qué se rompió | Qué dijo |
|---|---|---|
| RF-26 | Un archivo de Python sin su licencia | `gui/ogr3d_gui/notice.py: it must start with «# SPDX-License-Identifier: AGPL-3.0-or-later»` |
| RF-26 | El trabajo de GitHub sin su licencia | `.github/workflows/tests.yml: it must start with «# SPDX-License-Identifier: AGPL-3.0-or-later»` |
| RF-26 | Un archivo de Rust sin su autor | `engine/terrain/src/probe.rs: after the licence goes «// Copyright (C) 2026 Samuel Sáez López»` |
| RF-27 | Un nombre prohibido en un documento | `README.es.md:65: forbidden name:` *(el nombre inventado)* |
| RF-27 | Un correo en el código | `core/ogr3d_core/versions.py:17: address:` *(un correo)* |
| RF-27 | Una carpeta de un ordenador | `tools/link.py:206: path of a computer:` y la unidad |
| RF-27 | Un nombre prohibido en el nombre de un archivo | `forbidden name in its name:` *(el nombre inventado)* |
| RF-27 | Un nombre prohibido en los datos ocultos de una imagen | `docs/a.png (PNG tEXt): forbidden name:` *(el nombre inventado)* |
| RF-27 | Un archivo que no se puede mirar | No falla: cuenta como no hecha. `docs/a.bin: a binary file of a kind that is not known` |
| RF-27 | Un nombre prohibido en un mensaje de commit | `commit 8859d74, message: forbidden name:` *(el nombre inventado)* |
| RF-27 | Un nombre prohibido en el nombre de una rama | `branch: forbidden name:` *(el nombre inventado)* |
| RF-27 | Un nombre prohibido en el mensaje de una etiqueta | `tag other, message: forbidden name:` *(el nombre inventado)* |
| RF-27 | Un nombre prohibido que se borró y sigue en el historial | `history, commit 524f15e…: docs/a.md:1: forbidden name:` *(el nombre inventado)* |
| RF-27 | Un correo en la firma de un commit | `commit 10deeb9, signature: address:` *(un correo)* |
| RF-27 | Los paquetes se hacen sin quitar las carpetas del ordenador | No los deja: `NO PACKAGES: this cannot be handed out: ogr3d.exe (compiled): path of a computer:` y la unidad, y lo mismo del motor |
| RF-27 | Un nombre prohibido dentro de lo compilado | No los deja: `ogr3d.exe (compiled): forbidden name:` *(el nombre inventado)* |
| RF-21 | El programa pide un Linux más nuevo que el prometido | No los deja: `ogr3d.exe (compiled): it needs glibc 2.35, and 2.34 is promised` |
| RF-28 | Un enlace a un documento que no está | `AGENTS.md:18: broken link: spec/constitution/misiones.md` |
| RF-28 | Un enlace a un apartado que no está | `AGENTS.md:100: no such section: spec/constitution/roadmap.md#en-marcha` |
| RF-28 | Un enlace que sale del repositorio | `AGENTS.md:18: leaves the repository:` y a dónde va |
| RF-29 | Un nombre escrito, sin huella, en la lista de los prohibidos | Falla `test_it_holds_only_fingerprints`, sin decir qué línea |

## Lo que se ha visto de paso

Las dos pruebas fallan cuando tienen que fallar. Lo que se puede mejorar es lo que dicen. No se ha cambiado nada.

1. **RF-29**: la prueba de la lista de huellas dice que algo está mal, pero no qué línea.
2. **RF-24, a escondidas**: dice qué módulo se estaba cargando cuando apareció Qt, que puede no ser el que lo pide. Aquí la falta estaba en `versions.py` y nombra a `checks/verdict.py`, que lo usa.

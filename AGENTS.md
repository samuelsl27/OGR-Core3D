# OGR-Core3D: reglas para cualquier agente o persona

Lo que comparten los programas 3D de OpenGeoRock: el terreno, los archivos, los resultados y la ventana. **No es un programa.** Lo usan OGR Slip3D, que es el primero, OGR MoveBlock, OGR Move y OGR FEM3D, cada uno en su repositorio.

> **Estado: hechas las especificaciones 001, el esqueleto, y 002, el formato del modelo y la lista de órdenes.** Se compila, se prueba y abre una ventana. Un proyecto se crea, se cambia con órdenes, se comprueba, se guarda y se abre desde Python. Todavía no calcula nada.

Autor: Samuel Sáez López. Licencia: AGPL-3.0-or-later.

## Qué leer, y en qué orden

1. Este archivo.
2. La [hoja de ruta](spec/constitution/roadmap.md): qué hay en curso y qué toca.
3. Los [principios](spec/constitution/principles.md). **Son las reglas de fondo, y aquí no se repiten.**
4. La especificación en la que se vaya a trabajar, y de lo demás, lo que toque:

| Si se toca | Se lee |
|---|---|
| Qué va aquí y qué va en un programa | [Misión](spec/constitution/mission.md) |
| Capas, piezas, bibliotecas o licencias | [Tecnología](spec/constitution/tech-stack.md) |
| Un signo, una unidad, un eje o una componente | [Convenios](spec/constitution/convenios.md) |
| La ventana | [Guía de interfaz](spec/constitution/guia-de-interfaz.md) |
| El archivo de un proyecto, o las propiedades de un material | [Cómo es el archivo](docs/formato-del-proyecto.md) y [los grupos de propiedades](docs/grupos-de-propiedades.md) |
| Por qué se decidió algo | [Decisiones](docs/decisiones/) |
| Una biblioteca que va dentro de lo compilado | [Obras de otros](THIRD_PARTY.md) |

## Carpetas

| Carpeta | Qué lleva |
|---|---|
| `engine/` | Las piezas de cálculo, en Rust, y su puerta a Python |
| `core/` | Proyecto, órdenes y archivos, en Python sin Qt |
| `gui/` | La ventana común, sobre OGR-GUI |
| `tests/` | Las pruebas de Python. Las de Rust van con cada pieza |
| `tools/` | Hacer los paquetes, enlazar este repositorio con un programa y hacer capturas de su ventana |
| `spec/constitution/` | Lo aprobado para todo el proyecto |
| `spec/features/`, `spec/completed/` | Especificaciones en curso y terminadas, con una sola numeración |
| `docs/` | El archivo de un proyecto, explicado, y los nombres de los grupos de propiedades |
| `docs/decisiones/` | Decisiones de arquitectura |

Qué pieza del motor puede usar a cuál está en [`engine/pieces.toml`](engine/pieces.toml), y lo prometido a los programas, en [`promised.toml`](core/ogr3d_core/promised.toml). Se escriben a mano, antes que el código.

## Cómo se prepara, se compila y se prueba

Hacen falta Python 3.14, git y Rust 1.99, que en Windows usa el compilador de C++ de Microsoft. Las órdenes son para PowerShell y se lanzan desde la carpeta del repositorio. En Linux, `python3.14` en lugar de `py -3.14` y `.venv/bin/python` en lugar de `.venv\Scripts\python`; lo que Qt pide allí está en [el trabajo de GitHub](.github/workflows/tests.yml).

**Una vez.** Baja alrededor de 1 GB, y todo queda en `.venv`:

```powershell
py -3.14 -m venv .venv
.venv\Scripts\python -m pip install --only-deps "./core[test]" ./gui "./engine/python[test]"
```

**Compilar**, la primera vez y cada vez que cambie algo de Rust. Si se olvida, la ventana y las pruebas lo dicen:

```powershell
.venv\Scripts\python -m maturin develop --release --skip-install -m engine/python/Cargo.toml
```

**Probar.** Las ventanas que abre no se ven en pantalla. Acaba diciendo si vale para publicar y, si no, por qué:

```powershell
.venv\Scripts\python tests/_runner.py
```

| Para | Se hace |
|---|---|
| Pasar solo unas pruebas | Se añade parte del nombre del archivo, o `-k` y parte del nombre de la prueba. Así no vale para publicar |
| Fiarse de las de tiempo | Se pasan sin compilar ni calcular nada más a la vez |
| Dar por bueno algo de Rust | Además, se activa la `.venv` (`.venv\Scripts\Activate.ps1`) y, en `engine/`, `cargo fmt --check` y `cargo clippy --all-targets`, sin avisos |
| Usar el motor sin Python | En `engine/`, `cargo run --release -p ogr3d-cli -- --help` |
| Hacer los paquetes de una versión | `.venv\Scripts\python tools/packages.py` y una carpeta nueva. Se instalan sin Rust |
| Trabajar a la vez aquí y en un programa | `.venv\Scripts\python tools/link.py` y la carpeta del programa. Para soltarlo, lo mismo con `--undo` |

**Los nombres que no se pueden publicar** se buscan por huellas ([`forbidden.txt`](core/ogr3d_core/checks/forbidden.txt)), porque la lista tampoco se puede publicar. La tiene la propietaria: si falta uno, se le pide.

## Al sacar una versión

1. Un solo número, el mismo en Rust, en Python y en la etiqueta, y sin «en desarrollo». Una prueba lo mira.
2. La línea del [registro de cambios](CHANGELOG.md), con su fecha y con lo que se ha probado y lo que no.
3. Una pasada entera en Windows que diga «vale para publicar» (`GOOD TO PUBLISH`), y otra en Linux, en GitHub, a la que solo le falten las de tiempo, que allí no se miden.
4. La etiqueta y los paquetes, con el sí de la propietaria.
5. El número siguiente, ya «en desarrollo».

## Reglas del día a día

1. **Nada que no pueda ser público** (principio 18), tampoco en los mensajes de commit ni en los nombres de las ramas. Se busca antes de cada subida.
2. **Aquí no se nombra a ningún programa** dentro de `engine/`, `core/` y `gui/`. En los documentos, sí.
3. **Quitar o cambiar algo de lo prometido** a los programas pide versión nueva y una línea en el registro de cambios, con lo que tiene que hacer cada uno.
4. **Un fallo se cuenta antes de corregirlo**, con su evidencia. Puede ser una decisión que no se ve.
5. **Todo texto visible pasa por la función de traducción** y lleva su español.
6. **Toda acción está en un menú y en el buscador**, y deja su orden.
7. **Todo archivo de código empieza por su licencia**: `SPDX-License-Identifier: AGPL-3.0-or-later`.
8. **Una prueba no deja rastro**: idioma, tema, preferencias y archivos quedan como estaban.
9. **Las dependencias de una especificación se comprueban antes de cada fase.** Si falta una dura, se para y se avisa. Una especificación de aquí está hecha cuando está en `spec/completed/`.
10. **Los demás repositorios de la suite se leen y no se editan** desde aquí. Si algo falla en uno, se cuenta.
11. **No se instala nada** ni entra una biblioteca nueva sin el sí de la propietaria.
12. **Commit, subida y publicación, solo si la propietaria lo pide.**

## Varias sesiones a la vez

- **Una sesión, una pieza, una copia de trabajo propia** (`git worktree`). Dos sesiones no escriben en la misma pieza.
- Antes de empezar, una fila en [«En curso»](spec/constitution/roadmap.md#en-curso). Al parar, se escribe allí qué queda.
- **Lo que es de todos lo toca una sola sesión cada vez**: el formato del modelo, la lista de órdenes, la lista de lo prometido y las puertas entre piezas.
- Ramas cortas, `dev/descripción-breve`, que salen de `main` y vuelven pronto.
- Los mensajes de commit, en inglés y empezando por la pieza: `terrain: read contour lines from a DXF`.
- En una copia de trabajo compartida no se cambia de rama, no se guarda en `stash` y no se deshace lo que hizo otra sesión.

## Cómo se trabaja (SDD)

Cada fase termina con la aprobación de la propietaria. Sin ella no se pasa a la siguiente.

| Fase | Orden | Qué sale |
|---|---|---|
| 1. Especificación | `/sdd-spec` | `spec.md`: qué y por qué |
| 2. Clarificación | `/sdd-clarify` | Dudas y contradicciones, resueltas |
| 3. Plan | `/sdd-plan` | `plan.md`: cómo, sin código |
| 4. Tareas | `/sdd-tasks` | `tasks.md`: de media hora como mucho |
| 5. Implementación | `/sdd-implement` | **Una** tarea, con la prueba primero, y se para |
| 6. Validación | `/sdd-validate` | Cada requisito, con su prueba y su tiempo |
| 7. Cambio | `/sdd-spec` | Primero la especificación, después el código |

La interfaz se revisa con `/ux-review`. Las plantillas están en [`spec/features/000-plantilla/`](spec/features/000-plantilla/README.md).

## Lo que no se hace

- Escribir código sin una especificación aprobada, ni hacer dos tareas seguidas sin parar.
- Traer aquí algo que solo usa un programa, porque se llame igual que en otro.
- Poner como valor esperado de una prueba lo que imprime el propio código o lo que da un programa comercial.
- Repetir en Python, elemento a elemento, un cálculo que va en el motor.
- Cambiar un signo o una unidad fuera del único sitio donde se convierte.
- Ampliar una tarea por el camino. Lo que aparezca se apunta.

## Cómo se escribe

- Código, nombres y comentarios, en inglés. Los documentos de `spec/` y `docs/`, en español y sin rodeos. El `README`, en los dos idiomas.
- Un comentario dice por qué, y la fuente si es una fórmula. Lo que hace ya lo dice el código.
- Unidades y convenio de signos, en la descripción de toda función pública que reciba o devuelva una magnitud.

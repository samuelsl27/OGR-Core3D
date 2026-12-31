# Validación 001. Esqueleto

Tarea T40. Hecha el 2026-12-31, en el equipo de [referencia](../../constitution/tech-stack.md#7-sistemas-y-pruebas) y en las máquinas de GitHub. Primero sobre el commit `fcd756a`, y el mismo día otra vez sobre la v0.1.1, que añade el RF-37.

**Veredicto**: los 37 requisitos se cumplen. Queda una medida, que no tiene límite y no frena el cierre: cuánto tarda en abrirse la ventana la primera vez tras encender el equipo. Está apuntada en la [hoja de ruta](../../constitution/roadmap.md#en-curso).

## Las pasadas

| Dónde | Resultado |
|---|---|
| Windows 11, el equipo de referencia, con la v0.1.1 | 220 de 220, «vale para publicar» |
| Windows, Ubuntu 22.04 y Mac, antes de poner la etiqueta v0.1.1, en [GitHub](https://github.com/samuelsl27/OGR-Core3D/actions/runs/52995119171) | 218 de 220. Las dos que faltan son las de tiempo, que allí se saltan |
| Los mismos, con la etiqueta v0.1.1, en [GitHub](https://github.com/samuelsl27/OGR-Core3D/actions/runs/52996380711) | Lo mismo, y los paquetes de Windows y Linux |
| `cargo fmt --check` y `cargo clippy --all-targets` | Sin avisos |

## Los tiempos

Medidos solos, en el equipo de referencia. Es la mediana, sin contar la primera pasada.

| Qué | Como mucho | Medido |
|---|---|---|
| Abrir la ventana vacía | 2 s | 0,57 s, de 0,55 a 0,59 en cinco pasadas, sin el RF-37. Con él tarda lo mismo: 0,80 s frente a 0,79 s, alternando las dos con el equipo ocupado en otros cálculos |
| La operación de prueba, con 1 000 000 × 3 | 20 ms | 4,7 ms, de 2,5 a 5,0 en veinte pasadas |
| La primera apertura tras encender el equipo | Sin límite | **Sin medir**: hay que reiniciarlo |

## Requisito a requisito

Las pruebas de Python están en `tests/`, y las de Rust, con cada pieza. Todas pasan.

| Requisito | Qué lo comprueba |
|---|---|
| RF-1 | `engine/base/tests/error_and_version.rs`, `test_engine_rust` y la lista de `engine/pieces.toml` |
| RF-2 | `test_engine` (`TestWhatItIs`), `test_stamp`, `engine/base/tests/stamp.rs` |
| RF-3 | `engine/terrain/tests/probe_table.rs`, con la suma exacta de un millón de filas |
| RF-4 | `test_engine` (`test_the_same_bits_as_the_command_line`) |
| RF-5 | `engine/cli/tests/orders.rs`, con la ruta de programas vacía, y `test_packages_made` (`test_the_program_starts_with_nothing_else`) |
| RF-6 | `probe_table.rs`, `orders.rs` y `test_engine` |
| RF-7 | `test_engine_failure`, `engine/base/tests/failure.rs` |
| RF-8, RF-9, RF-10, RF-15 | `test_window` |
| RF-11, RF-12 | `test_preferences` |
| RF-13 | `test_about` |
| RF-14 | `test_engines`, `test_notice` |
| RF-16, RF-17 | `test_promised_python`, `test_promised_rust` |
| RF-18, RF-20 | `test_promised_changes` |
| RF-19 | `test_version` |
| RF-21 | `test_packages_made`, que los instala sin Rust. Los de la v0.1.0 y la v0.1.1 los hizo GitHub |
| RF-22, RF-23 | `test_pieces` |
| RF-24, RF-25 | `test_layers` |
| RF-26 | `test_licence` |
| RF-27 | `test_public`, `test_names`, `test_hidden`, `test_history`, `test_packages_made`, `test_verdict` |
| RF-28 | `test_links` |
| RF-29 | `test_names` (`TestTheList`) |
| RF-30 | `test_qt`, `test_verdict`, `test_window_tests`, y OGR Slip3D, que las usa |
| RF-31 | Un caso que falla en cada una, y las 44 [faltas a propósito](faltas.md) |
| RF-32 | `test_window_tests`, y el lanzador, que avisa si una prueba deja algo cambiado |
| RF-33, RF-34 | `test_github`, y las pasadas de arriba |
| RF-35 | `test_times` |
| RF-36 | `test_qt` |
| RF-37 | `test_taskbar`, solo en Windows: en los demás sistemas no hay nada que decir, y allí pasa sin mirar nada. El botón, leído en la barra con OGR Slip3D abierto: con la v0.1.0 dice «Python», y con esto, «OGR Slip3D» |

Los casos límite de la [especificación](spec.md#casos-límite) también tienen su prueba.

**De dónde salen los valores esperados.** La suma, de *n*(*n*+1)/2. La cuenta con la que se hacen las huellas se comprueba con su ejemplo publicado. Los demás son textos y nombres, escritos a mano.

## Los demás criterios

| Criterio | Cómo está |
|---|---|
| La ventana, vista en Windows y en Linux, en los dos idiomas y los dos temas | Hecho. En Linux, en las capturas de GitHub |
| La primera etiqueta, puesta, y OGR Slip3D la usa | Hecho: v0.1.0, y después la v0.1.1. Pasa sus pruebas con las dos en Windows, Linux y Mac |
| Qué ha salido de las tres preguntas | Escrito en el [ADR-0001](../../../docs/decisiones/ADR-0001-cinco-repositorios-y-un-lenguaje-por-capa.md#lo-que-ha-salido-de-la-especificación-001) y en [tecnología](../../constitution/tech-stack.md#4-lo-que-el-común-promete-a-los-programas) |
| `AGENTS.md` explica cómo se compila y se prueba | Hecho, y seguido en una copia nueva |
| Lo que hay que pedir a OGR-Core y a OGR-GUI | Escrito en [peticiones](peticiones.md). Con la etiqueta puesta, ya se puede pedir |

## Lo que se ha visto por el camino

- **Windows no admite órdenes de más de 255 letras** en la barra de tareas. Medido en Windows 11; su documentación no lo dice. Un programa en una carpeta tan larga se abre igual, y allí se sigue llamando «Python».
- **Anclarlo no se ha probado con el ratón.** Se ha comprobado que la orden que se le da a Windows abre el programa desde otra carpeta.
- **Los paquetes de una versión no duran.** GitHub los guarda tres meses, hasta el 2027-03-31, y para bajarlos hace falta una cuenta. Después hay que volver a hacerlos desde la etiqueta, con `tools/packages.py`, que pide Rust. Para que duren hay que ponerlos en una página de versión de GitHub, y eso es publicar.
- **Dos mensajes se pueden mejorar.** La prueba de la lista de huellas (RF-29) no dice qué línea está mal. La que busca Qt a escondidas (RF-24) dice qué módulo se cargaba, y no quién lo pide.

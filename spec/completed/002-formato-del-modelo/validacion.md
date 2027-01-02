# Validación 002. Formato del modelo y lista de órdenes

Tarea T55. Hecha el 2027-01-02, en el equipo de [referencia](../../constitution/tech-stack.md#7-sistemas-y-pruebas) y en las máquinas de GitHub, sobre el commit `0db4d4e`.

**Veredicto**: los 63 requisitos se cumplen, en Windows y en Linux. Los tiempos máximos también, aunque medidos con el equipo ocupado. La propietaria la dio por cerrada ese mismo día.

## Las pasadas

| Dónde | Resultado |
|---|---|
| Windows 11, el equipo de referencia | 712 de 712, «vale para publicar» |
| Windows y Ubuntu 22.04, en [GitHub](https://github.com/samuelsl27/OGR-Core3D/actions/runs/53294953770) | 709 de 712 en cada uno. Las tres que faltan son las de tiempo, que allí se saltan y lo dicen |
| `cargo fmt --check`, `cargo clippy --all-targets` y `cargo test` | Sin avisos, y todo bien |
| OGR Slip3D, enlazado con este común, en Windows | 65 de 65 |

## Los tiempos

El modelo de referencia, con 114 MB de archivos dentro. En el equipo de referencia, con las pruebas solas y **con un cálculo de otra sesión ocupando 14 de los 16 núcleos**, que no se podía parar. Aun así cumplen, y con el equipo libre no tienen por qué ser peores. Es la mediana, sin contar la primera pasada; en las órdenes, la peor de 200.

| Qué | Como mucho | Medido |
|---|---|---|
| Abrirlo desde Python, con sus copias comprobadas | 1 s | 0,31 s, de 0,30 a 0,32 |
| Guardarlo | 2 s | 0,54 s, de 0,53 a 0,58 |
| Traer un archivo de 64 MB | 0,5 s | 0,10 s, de 0,09 a 0,11 |
| Dar una orden | 50 ms | 38 ms, la peor |
| Deshacer o rehacer un paso | 50 ms | Menos de 0,1 ms |
| Comprobarlo entero | 100 ms | 22 ms, de 13 a 30 |
| Leerlo desde la línea de órdenes | 0,5 s | 0,04 s |

## Requisito a requisito

Las pruebas de Python están en `tests/`, y sus nombres acaban en `_v012`. Todas pasan.

| Requisito | Qué lo comprueba |
|---|---|
| RF-1 | `test_save` (`what_is_in_the_file`, `something_else_opens_it`), `test_hard_names` |
| RF-2 | `test_written` (`numbers_come_back_to_the_last_digit`), `test_model_numbers`, con 300 000 números, y `test_by_chance`, con 500 proyectos hechos al azar |
| RF-3 | `test_written` (`the_same_model_by_two_ways`, `only_who_saved_it_changes`), `test_save` (`twice_the_same_file_byte_by_byte`) |
| RF-4 | `test_save` (`one_with_nothing_and_one_that_is_not_finished`), `test_written` (`a_half_made_one`) |
| RF-5 | `test_format`, `test_written` |
| RF-6, RF-33 | `test_earlier_format`, con una versión 2 inventada, y `test_engine_limits` en el motor |
| RF-7 | `test_written`, `test_hostile`, `test_addon_versions`, y `test_engine_opens`: 45 archivos malos, iguales para los dos lectores |
| RF-8 | `test_review` (`TestStrangers`), `test_two_programs` |
| RF-9 | `test_save_fails`: disco lleno, estropeado, sin permiso, y el programa o el equipo que se paran a mitad |
| RF-10 | `test_save_over` |
| RF-11 | `test_hostile` (`TestToDoHarm`, `nothing_in_it_is_run`), `test_engine_opens` |
| RF-12, RF-59 | `test_save` (`TestWhere`), `test_two_programs` |
| RF-13 a RF-16 | `test_files`; las copias que nadie usa, en `test_check_warns` |
| RF-17, RF-18 | `test_project` (`who_does_it_is_not_taken_from_the_computer`), `test_units` (`TestNew`) |
| RF-19, RF-20 | `test_units`, contra las definiciones, y `test_ogr_core` |
| RF-21 a RF-23 | `test_origin`; con los datos de un programa, `test_addon` |
| RF-24, RF-25 | `test_pieces`, `test_model` |
| RF-26 | `test_project` (`TestNames`), `test_pieces`, `test_materials` |
| RF-27, RF-28 | `test_pieces`, `test_materials`, `test_files` |
| RF-29, RF-30 | `test_kinds_that_name` (`TestFaces`) |
| RF-31 | `test_check` (`TestNotThere`), `test_two_programs` |
| RF-32, RF-35 | `test_materials` |
| RF-34 | `test_addon_groups` (`the_same_value_is_for_both`), `test_review`, y `test_format_document` para la lista de nombres |
| RF-36 a RF-38, RF-40, RF-41 | `test_project` |
| RF-39 | `test_project` (`a_thousand_undone_and_done_again`), `test_by_chance` |
| RF-42, RF-62 | `test_script` |
| RF-43 | `test_script_again` |
| RF-44 | `test_by_chance` (`the_window_cannot_be_loaded`): todo, sin Qt |
| RF-45 | `test_notices` |
| RF-46, RF-47 | `test_check`, `test_check_warns`, `test_addon_groups` |
| RF-48 | `test_accepted` |
| RF-49, RF-50, RF-63 | `test_addon`, `test_addon_groups`, `test_kinds`, `test_kinds_that_name` |
| RF-51 | `test_fingerprint`: cambia uno a uno cada dato de los cuatro ejemplos |
| RF-52 | `engine/cli/tests/orders.rs`, con la ruta de programas vacía, y `test_engine_opens` |
| RF-53 | `test_engine_reads`, `test_engine_limits`, `test_engine_fingerprint`, `test_engine_opens` y `test_by_chance` |
| RF-54 | `test_examples` |
| RF-55 | `test_hidden_project` |
| RF-56 | `test_save_over` (`TestLaterFormat`) |
| RF-57 | `test_damaged_copy`, `test_review`, `test_two_programs` |
| RF-58 | `test_addon_versions`, `test_review`, `test_engine_limits` |
| RF-60 | `test_model`, `test_pieces` |
| RF-61 | `test_project` (`numbers_are_in_the_units_of_the_file`) |

Los [casos límite](spec.md#casos-límite) también tienen su prueba, salvo uno que se ha hecho a mano: **el archivo de más de 4 GB**. Uno de 4,6 GB vuelve igual, y los tiempos están en las [tareas](tasks.md#10-cerrar).

**De dónde salen los valores esperados.** Las unidades, de las definiciones del pie y de la libra. La cuenta de la huella, de los ejemplos publicados con su norma. Lo demás no es un número calculado: es el modelo de partida, que tiene que volver igual, o lo que dicen los dos lectores, hechos por separado. Las huellas de los ejemplos las dan los dos.

## Los demás criterios

| Criterio | Cómo está |
|---|---|
| La huella de los ejemplos, la misma en Linux que en Windows | Los dos lectores dan en Linux la del ejemplo del documento del formato, que se sacó en Windows. Las de los cuatro ejemplos se han fijado después en `test_engine_fingerprint`, y se comprueban allí al subir este cierre |
| Los cuatro ejemplos, hechos, y abiertos con el motor sin Python | Hecho |
| Un documento que explica el formato | [Hecho](../../../docs/formato-del-proyecto.md). Una prueba falla si deja de coincidir |
| [Tecnología](../../constitution/tech-stack.md#8-los-demás-contratos) y las licencias de lo que trae OGR-Core | Hecho, también en [`THIRD_PARTY.md`](../../../THIRD_PARTY.md) |
| [Convenios](../../constitution/convenios.md) | Hecho: las unidades del archivo, en §5, y hacia dónde mira una cara, en §2 |
| Lo que hay que pedir a OGR-Core y a OGR Slip3D | Escrito fuera de este repositorio. Lo hace una sesión de cada uno, y a Slip3D no le toca hasta la etiqueta v0.1.2 |

**La lista de interfaz**, lo que no se ve en pantalla: cada acción se deshace y deja su orden (`test_by_chance`), un campo sin valor está vacío (`test_addon_groups`), un aviso dice qué pasa, dónde y qué hacer, en los dos idiomas (`test_notices`), y un valor que no vale dice entre qué límites valdría (`test_kinds`).

## Lo que queda apuntado

- **En Mac no se ha probado nada de la 002.** Se prueba al sacar una versión.
- **Dar una orden es lo que va más justo de tiempo.** Casi todas tardan menos de 1 ms. La peor coincide con Python buscando memoria que ya no se usa. Con la ventana puede crecer: se mira en la 007.
- **El formato no tiene todavía magnitudes de aceleración ni de viscosidad**, que pedirá OGR Move. Se añaden cuando haga falta, sin cambiar lo que hay.
- Tres cosas solo las mira Python: los nombres iguales, una copia que trae más de lo que dice, y que quepa en el disco. El motor dice que no las ha mirado.

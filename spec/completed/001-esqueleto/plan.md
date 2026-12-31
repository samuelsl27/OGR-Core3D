# Plan 001. Esqueleto

> Estado: aprobado por la propietaria el 2026-12-30, con los tres cambios de la especificación y la lista de lo que se instala.

Sin código. Cada apartado dice qué requisito cubre. Va con el [plan de Slip3D](https://github.com/samuelsl27/OGR-Slip3D/blob/main/spec/completed/001-esqueleto/plan.md), que se hace a la vez.

## Lo que se ensayó antes de escribirlo

El 2026-12-30, en Windows, con código desechable que no está en ningún repositorio: dos motores compilados aparte, que cogen la misma pieza de un repositorio, uno por su carpeta y el otro por una etiqueta.

| Qué se miró | Qué salió |
|---|---|
| ¿Conviven los dos en el mismo programa? | Sí. Dan lo mismo, dígito a dígito, con 1 000 000 de filas |
| ¿Un fallo por dentro cierra el programa? | No. Llega a Python como un error, y el motor sigue funcionando |
| ¿Cuánto ocupa cada uno? | 214 kB, casi todo la unión con Python, que va en los dos |
| ¿Cuánto tarda la operación de prueba? | Mediana de 3,8 y 3,4 ms en 30 pasadas; la peor, 57 ms. NumPy tarda 26 ms |
| ¿Se puede enlazar la carpeta sin tocar nada de git? | Sí, pero no a la primera: Rust reescribe su archivo de versiones, que está en git. Se arregla diciéndole que use una copia |
| ¿Se nota que un motor se compiló con un código que ya ha cambiado? | Sí, por la huella |
| ¿Llevan los paquetes algo que no puede ser público? | **Sí.** Lo compilado llevaba dentro la carpeta de usuario del ordenador, y el paquete, un inventario de piezas con otra ruta. Hay receta para quitar las dos cosas |

Falta lo mismo en Linux, y pedir la etiqueta a GitHub en lugar de a una carpeta.

## Lo que hay que cambiar en la especificación

Aprobados con este plan. Ya están escritos allí.

| Requisito | Cambio | Por qué |
|---|---|---|
| RF-5 y casos límite | La tabla de la línea de órdenes separa las columnas con **punto y coma**, y no con coma | Con comas, «1,5» se lee como dos columnas, 1 y 5, y no hay forma de avisar. Con punto y coma, cualquier coma es un error que se puede explicar |
| Tiempo máximo | La operación de prueba, **20 ms** de mediana en 20 pasadas, en lugar de 50 ms | Ya hay medida: 3,8 ms. Se deja cinco veces más, y se toma la mediana porque una pasada suelta depende de lo que haga el ordenador |
| RF-27 | La búsqueda mira también dentro de los paquetes compilados | Es donde apareció la carpeta de usuario |

## Decisiones

| Decisión | Alternativa descartada, y por qué | Requisito |
|---|---|---|
| **Tres paquetes de Python, uno por capa**, con el mismo número: `ogr3d-engine`, `ogr3d-core` y `ogr3d-gui`. Solo el primero lleva algo compilado | Uno solo: quien cambia la ventana tendría que compilar o sacar a mano el motor de otro paquete, y quien calcula por lotes cargaría con Qt | RF-1, RF-19, RF-21, H2 |
| El motor se empaqueta con maturin, y los otros dos, con setuptools, como OGR-GUI | Todo con maturin: solo admite una carpeta de Python, y aquí son `core/` y `gui/` | RF-21 |
| **La operación de prueba vive en `terrain`** y se llama `probe_table`. Se quita cuando la 003 traiga la primera operación de verdad, con su línea en el registro de cambios | En `base`: no probaría que un programa usa una pieza además de la base. Una pieza inventada: habría que borrarla entera | RF-1, RF-3 |
| Los paquetes son solo para Python 3.14 | Uno que valga también para las siguientes: se instalaría en versiones que nadie ha probado, contra lo decidido | RF-21 |
| Ningún fallo de Rust sale tal cual: la puerta lo recoge y lo entrega como error de Python, con su texto. Mientras calcula, deja libre a Python | Lo de fábrica: un tipo de error que los programas no suelen recoger, y que los cierra. Ya pasó en OGR FEM2D | RF-7 |
| La línea de órdenes se llama `ogr3d`, tiene dos órdenes, `version` y `probe`, y escribe los números con los dígitos justos para leer el mismo | Una biblioteca para leer las órdenes: para dos no hace falta | RF-4, RF-5 |
| **La huella de una pieza sale de su código**, al compilarla, sin contar los finales de línea. Python hace la misma cuenta sobre la carpeta | La fecha de los archivos: cambia al descargar. El commit: no ve lo que está sin guardar | RF-2 |
| **La lista de lo prometido es un archivo de texto**, `promised.toml`, que va dentro de `ogr3d-core`. Una prueba la compara con lo que hay: en Python, preguntándole al paquete; en Rust, leyendo el código con `syn` | Sacarla del código: la lista cambiaría sola, y es lo que se quiere evitar. La herramienta oficial de Rust: pide una versión sin terminar del compilador | RF-16, RF-17 |
| Los cambios de la lista se miran contra la última etiqueta de git. Sin historial, la prueba cuenta como «no hecha» | Guardar una copia de la lista anterior: habría que acordarse de cambiarla | RF-18, RF-20 |
| En las piezas prometidas, Rust se niega a compilar algo público a lo que no se llega desde fuera. Así, lo público y lo prometido son lo mismo | Buscar a ojo lo que sobra | RF-17 |
| **Lo que comparten las puertas a Python va en una pieza, `door`**: leer una tabla diciendo dónde está mal, dejar libre a Python mientras se calcula y entregar los errores. Añadida al empezar Slip3D | Repetirlo en la puerta de cada programa: unas 60 líneas, cuatro veces | RF-7, RF-23 |
| Quién puede usar a quién va en `engine/pieces.toml`. La prueba lee los archivos de cada pieza y el de versiones, y sigue la cadena entera hasta Python | Preguntar al compilador: la prueba no correría sin Rust | RF-22, RF-23 |
| El núcleo se comprueba de dos maneras: leyendo su código, y cargándolo entero con Qt prohibido | Solo leer: no ve lo que carga otra biblioteca | RF-24 |
| **Lo prohibido se guarda como huellas**, partiendo de la prueba de los programas de bloques. La lista que se puede leer y la herramienta que hace las huellas se quedan fuera, con la propietaria | Una lista cifrada: habría que repartir la clave | RF-27, RF-29 |
| Correos y rutas de un ordenador se buscan por su forma, sin lista. El correo anónimo de GitHub y el de la herramienta que firma se admiten | Por huellas: solo encontrarían los conocidos | RF-27 |
| Las comprobaciones son funciones a las que se les da una carpeta. Cada programa las llama con la suya, y los casos que tienen que fallar son carpetas pequeñas hechas en el momento | Pruebas que solo miran este repositorio: cada programa las copiaría | RF-30, RF-31 |
| **Cada pasada termina con un veredicto**: si vale para publicar y, si no, por qué. No vale si hubo un filtro, si algo quedó sin hacer o si el común está enlazado | Que lo recuerde quien publica | RF-27, RF-33 |
| Las pruebas de Rust se lanzan desde el mismo lanzador. Sin Rust, cuentan como «no hecha» | Dos órdenes: un día se olvida una | RF-33 |
| Los paquetes para publicar los hace **una herramienta de aquí**, `tools/packages.py`, que quita las rutas del ordenador, deja fuera el inventario de piezas y mira el resultado. Sirve igual aquí y en GitHub | Escribirlo en el trabajo de GitHub: hoy no arranca | RF-21, RF-27 |
| **La herramienta que enlaza este repositorio con un programa vive aquí**, `tools/link.py`, y se le dice qué programa | Una en cada programa: serían cuatro copias. Para enlazar hace falta esta carpeta, así que siempre está a mano | H1 |
| **La ventana se monta con piezas de OGR-GUI**: temas, preferencias por programa, buscador de órdenes y traducción. De aquí son los menús, «Acerca de» y el aviso de los motores | Escribirlas otra vez: la constitución lo prohíbe | RF-9, RF-11 a RF-13, RF-15 |
| Un motor que falta o no es el esperado se dice en una franja dentro de la ventana, con las dos versiones y qué hacer, y también en «Acerca de» | Un cuadro que hay que cerrar: se cierra sin leer, y después no queda rastro | RF-14 |
| La ventana rehace sus menús y textos al cambiar de idioma | Avisar de que hay que reiniciar, como los programas 2D: la especificación pide que sea al momento, y una ventana vacía lo pone fácil | RF-10 |
| Los datos que da un programa van en un solo objeto: nombre, versión, motores, textos en español y nombre para sus preferencias | Heredar de la ventana: el programa dependería de cómo está hecha por dentro | RF-8, RF-11 |
| La ventana le dice a Windows su nombre y la orden que la abre, con `ctypes`, que viene con Python. Añadida el 2026-12-31 | Dejarlo para el acceso directo del instalador: sin instalar seguiría saliendo «Python». Otra biblioteca: sería una dependencia más para una sola llamada | RF-37 |

## Capas y archivos

- `engine/`: el conjunto de Rust, con un solo número de versión, su archivo de versiones y `pieces.toml`.
  - `base/`: errores, versión y huella.
  - `terrain/`: la operación de prueba.
  - `cli/`: `ogr3d`.
  - `python/`: la puerta, y el paquete `ogr3d_engine`.
  - `door/`: lo que comparten las puertas a Python.
  - `promised/`: herramienta de las pruebas que dice qué es público en Rust. No va en ningún paquete.
- `core/`: el paquete `ogr3d_core`. Versión, comprobar un motor, saber si está enlazado, `promised.toml`, y `checks/` con licencia, lo que no es público, enlaces, Qt y veredicto.
- `gui/`: el paquete `ogr3d_gui`. Los datos del programa, la ventana, «Acerca de», los textos en español, y lo que necesita el lanzador de pruebas cuando hay ventana.
- `tools/`: `packages.py`, `link.py` y `pictures.py`, que hace las capturas de la ventana de un programa. Es una carpeta nueva: entra en la tabla de `AGENTS.md`.
- `tests/`: el lanzador, que es el de OGR-Core apuntando aquí, y las pruebas.
- `CHANGELOG.md` y `THIRD_PARTY.md`, con las bibliotecas que van dentro de lo compilado y sus licencias, que piden que se las nombre. Viaja dentro del paquete del motor y al lado de `ogr3d`. Una prueba lo compara con lo que mete Rust.
- `.github/workflows/tests.yml`: el que hay, que solo saluda, se sustituye.

Llevan las dos líneas de licencia los archivos de Python, Rust, TOML, YAML y guiones. Quedan fuera los que no admiten comentarios, los que escribe una herramienta, como `Cargo.lock`, y los documentos (RF-26).

## Lo prometido a los programas

Es la primera lista. Todo entra, con la versión **0.1.0**, y ningún programa tiene que cambiar nada.

| De | Se promete |
|---|---|
| `ogr3d_engine` | `version`, `pieces` (nombre, versión y huella de cada una) y `probe_table` |
| `ogr3d_core` | La versión del común; comprobar un motor contra lo esperado; saber si el común está enlazado, y desde dónde; la lista de lo prometido |
| `ogr3d_core.checks` | Licencia, lo que no es público, enlaces, partes de Qt y veredicto |
| `ogr3d_gui` | Los datos de un programa y abrir su ventana; lo que necesita su lanzador de pruebas |
| Rust | Las piezas `ogr3d-base`, `ogr3d-terrain` y `ogr3d-door` |

Quedan sin prometer `cli`, `python`, `promised` y las dos herramientas.

## Formatos

- **Tabla de la línea de órdenes**: texto en UTF-8, una fila por línea, columnas separadas por punto y coma, punto decimal, sin cabecera. Una fila, `1.5;2.0;-3.25`. La salida lleva el número de filas en una línea y las sumas en otra.
- **`promised.toml`** y **`pieces.toml`**: se leen a mano y no llevan versión, porque viajan con el código.

El archivo del modelo, el de resultados y las órdenes no se tocan. No hay archivos antiguos.

## Signos y unidades

Ninguna fila de los [convenios](../../constitution/convenios.md) aplica: la operación de prueba suma números sin unidad ni signo convenido.

## Validación numérica

La columna 1, 2, …, *n* suma *n*(*n*+1)/2. Con *n* = 1 000 000 da 500 000 500 000. Es exacto, porque todas las sumas parciales son enteros menores que 2⁵³. **Sin tolerancia**: se comparan los bits, también entre la puerta y la línea de órdenes.

## Tiempo máximo

Cubre RF-35.

| Qué | Cómo se mide |
|---|---|
| Abrir la ventana, 2 s | Se lanza el programa aparte y él avisa cuando se ha dibujado. Mediana de cinco, después de una que no cuenta |
| La operación de prueba, 20 ms | Mediana de 20, después de una que no cuenta, con un solo hilo |

Van en un archivo que el lanzador corre solo, al final. En GitHub se saltan y lo dicen. Abrir se mide sin mostrar la ventana, como todas las pruebas; a la vista, el 2026-12-30, tardó entre 0,8 y 1,3 s. La primera apertura tras encender se mide a mano, una vez, y se escribe en la validación.

## Pruebas

- **Motor**: la suma exacta, una fila, una columna, tabla vacía, filas desiguales, infinito y no-número, con su fila y su columna (RF-3, RF-6). Que la línea de órdenes no necesita Python: se mira qué bibliotecas pide y se lanza sin él a la vista.
- **Python sin ventana**: la puerta y la línea de órdenes dan los mismos bits; un fallo por dentro no cierra el programa; dos hilos a la vez; motor que falta y motor de otra versión; número de versión en todos los sitios.
- **Reparto**: cada prueba de RF-17 a RF-28 y la de RF-36, con su caso que falla. Los nombres prohibidos de los casos son inventados.
- **Ventana, idiomas y temas**: con las comprobaciones de OGR-GUI para textos sin traducir, acciones fuera de los menús y cosas apagadas sin motivo; cambio al momento; preferencias de dos programas a la vez; una preferencia que ya no existe (RF-9 a RF-15). Cada prueba usa una carpeta de preferencias propia, y el lanzador avisa si algo queda cambiado (RF-32). Además se mira en pantalla, en Windows y en Linux.
- **Paquetes**: se instalan en un Python vacío, sin Rust a la vista, y arrancan.

### En GitHub

Windows y Linux en cada cambio, con el historial entero y permiso solo para leer (RF-33). Mac, con una etiqueta o a mano (RF-34). Con una etiqueta, además, hace los paquetes y los deja para descargar. En Linux hace capturas de la ventana, para que las mire una persona.

Linux es **Ubuntu 22.04**, el más antiguo que se promete. GitHub [retira esas máquinas el 17 de abril de 2027](https://github.com/actions/runner-images/issues/14254), y antes las para cuatro días sueltos. Para entonces hay que haber subido el mínimo, que ya tocaba por esas fechas, o hacer los paquetes de otra manera.

## Bibliotecas nuevas

Lista aprobada por la propietaria. Versiones miradas el 2026-12-30.

**En cada repositorio, dentro de su carpeta `.venv`**, que no está en git y se quita borrándola. Alrededor de 1 GB cada una. No cambia nada del resto del ordenador.

| Qué | Versión | Licencia | Para qué |
|---|---|---|---|
| maturin | 1.17.3 | MIT o Apache-2.0 | Empaquetar el motor |
| NumPy | 2.6.0 | BSD-3 y otras compatibles | Pasar tablas |
| OGR-GUI | v0.2.11 | AGPL-3 | La ventana. Trae qtawesome 1.4.2 (MIT) y Matplotlib 3.11.2 (la suya, tipo PSF) |
| PySide6 | 6.12.1 | LGPL-3 | Qt. Entero, porque lo pide OGR-GUI; aquí solo se usa el paquete básico |
| OGR-Core | v0.2.39 | AGPL-3 | Solo para las pruebas. Trae SciPy 1.18.1, Shapely 2.2.0, h5py 3.16.0 y ReportLab 5.2.0 (BSD), y ezdxf 1.4.5 (MIT) |

**Las que baja Rust al compilar**: PyO3 0.30.1 (MIT o Apache-2.0), su unión con NumPy, `numpy` 0.30.0 (BSD-2), y, solo para las pruebas, `syn` 2.0.119 (MIT o Apache-2.0).

**Para probar en Linux** no se instala nada en el ordenador: se hace en las máquinas de GitHub, que ya traen Ubuntu 22.04. Allí se ponen las bibliotecas de pantalla que pide Qt y, para las capturas, `xvfb`, una pantalla simulada. Todo se borra al acabar cada trabajo.

Ubuntu 22.04 y no uno más nuevo por dos motivos: es el más antiguo que se promete, y lo compilado en un Linux nuevo puede no arrancar en uno viejo. Recibe arreglos hasta [mayo de 2027](https://ubuntu.com/about/release-cycle); después habrá que subir el mínimo.

Python 3.14 y Rust 1.99.1 ya están en Windows. No se instala ninguna otra cosa.

## Cuándo se vuelve a pedir permiso

La aprobación del plan vale para instalar lo de la lista. **No vale** para guardar cambios en git, subirlos, poner la etiqueta v0.1.0 ni publicar sus paquetes. Cada una se pide cuando toque. La etiqueta hace falta para terminar: hasta que esté en GitHub, Slip3D no puede pedirla.

## Riesgos

- **Linux está sin ensayar.** Puede que lo compilado pida una versión de glibc mayor que la 2.34. Se ve en la primera tarea de Linux, que por eso va pronto.
- **Qt entero en el equipo de desarrollo.** La prueba impide usar lo que sobra, pero está instalado. Hay que pedir a OGR-GUI que lo cambie antes del primer instalador.
- **Los paquetes no están en PyPI**, el almacén público de Python, y las instrucciones no los buscan allí por su nombre. Se piden siempre por su etiqueta o desde una carpeta.
- **Una huella no esconde un nombre a quien lo adivina.** Ya está fuera de alcance.
- **214 kB por motor no dicen cuánto pesará lo repetido** cuando las piezas tengan contenido. El motor entero de OGR FEM2D, con sus bibliotecas, ocupa 3 MB, y da una idea.

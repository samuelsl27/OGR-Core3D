# Tareas 001. Esqueleto

> Estado: aprobadas por la propietaria el 2026-12-30. Se le enseña el resultado **al acabar cada bloque**, y no tarea a tarea, por decisión suya.

En orden de dependencia. Media hora como mucho cada una, la prueba primero, y se marca `[x]` al terminarla con todas las pruebas en verde. Una cada vez.

«Slip3D T4» es la tarea 4 de la lista de ese repositorio. Toda prueba del reparto lleva, en la misma tarea, **su caso que falla** (RF-31).

## Lo primero: el lanzador y lo que vigila lo que se escribe

- [x] **T1** Los paquetes `ogr3d_core` y `ogr3d_gui`, vacíos, y el lanzador de pruebas de OGR-Core apuntando aquí. RF-32
  - Hecho cuando: `python tests/_runner.py` corre una prueba que mira que el Python es 3.14 y que los dos paquetes son los de esta carpeta.
- [x] **T2** Comprobación de licencia y autor. RF-26, RF-30
  - Hecho cuando: pasa aquí, y falla con un archivo sin las dos líneas, diciendo cuál.
- [x] **T3** Comprobación de enlaces internos. RF-28, RF-30
  - Hecho cuando: pasa aquí, y falla con un enlace roto, con un apartado que no existe y con uno que sale del repositorio.
- [x] **T4** Lo que no puede ser público, por su forma: correos y rutas de un ordenador, en el texto, el nombre y la ruta de los archivos. RF-27, RF-30
  - Hecho cuando: pasa aquí, falla con cada caso inventado diciendo archivo y línea, y admite los dos correos anónimos.
- [x] **T5** Los nombres prohibidos, por huellas, y la herramienta que las hace, que se queda fuera del repositorio. RF-27, RF-29
  - Hecho cuando: encuentra un nombre inventado en mayúsculas, partido con un guion y pegado a un número; encuentra lo mismo que la búsqueda que se usa hoy; y ningún archivo de aquí lleva un nombre.
- [x] **T6** Los datos ocultos de imágenes y PDF. RF-27
  - Hecho cuando: encuentra un nombre inventado en los datos de cada tipo, y avisa si no los puede leer.
- [x] **T7** El historial, los mensajes, las ramas y las etiquetas de git. RF-27
  - Hecho cuando: sobre repositorios hechos en el momento, encuentra algo borrado que sigue en el historial, y lo que haya en un mensaje, una rama y una etiqueta. Sin historial, cuenta como «no hecha».
- [x] **T8** El veredicto al final de cada pasada: si vale para publicar y, si no, por qué. RF-27, RF-30
  - Hecho cuando: dice «no vale» con un filtro, con algo sin hacer y con un fallo, también al correr en varios procesos.

## El motor

- [x] **T9** El conjunto de Rust y la pieza `base`: errores y versión. Sus pruebas, desde el mismo lanzador. RF-1
  - Hecho cuando: el lanzador pasa las pruebas de Rust, y sin Rust a la vista las cuenta como «no hechas».
- [x] **T10** La huella del código de cada pieza, en Rust y en Python. RF-2
  - Hecho cuando: las dos cuentas dan lo mismo, cambia al tocar una letra y no cambia con los finales de línea.
- [x] **T11** La pieza `terrain`, con la operación de prueba. RF-3, RF-6
  - Hecho cuando: da la suma exacta con 1 000 000 de filas, con una fila y con una columna, y cada error dice su fila y su columna desde 1.
- [x] **T12** La línea de órdenes, `ogr3d`. RF-2, RF-3, RF-5, RF-6
  - Hecho cuando: hace las dos órdenes sin Python a la vista; explica la coma decimal y el archivo que no existe; y abre una ruta con espacios, tildes y eñes.
- [x] **T13** La puerta a Python y el paquete `ogr3d_engine`. RF-2, RF-3, RF-4, RF-6
  - Hecho cuando: da los mismos bits que la línea de órdenes, y las filas desiguales dicen cuál.
- [x] **T14** Un fallo por dentro, y dos hilos a la vez. RF-7
  - Hecho cuando: el fallo llega como un error normal con su texto, la siguiente llamada funciona, y dos hilos dan lo mismo que uno.
- [x] **T15** Un solo número de versión. RF-19
  - Hecho cuando: falla si Rust, uno de los paquetes o la etiqueta dicen otro, y admite la marca «en desarrollo», que cada lenguaje escribe a su manera.

## Las capas

- [x] **T16** Quién puede usar a quién, en `pieces.toml`, y ninguna pieza con Python fuera de la puerta. RF-22, RF-23
  - Hecho cuando: falla con una pieza que usa otra sin permiso, y con una que llega a Python a través de una biblioteca.
- [x] **T17** El núcleo sin Qt ni ventana, y solo el paquete básico de Qt en todo el código. RF-24, RF-30, RF-36
  - Hecho cuando: falla con Qt escrito en el código, con Qt cargado a escondidas y con una parte de Qt de fuera del básico.
- [x] **T18** Nadie nombra a un programa en `engine/`, `core/` y `gui/`. RF-25
  - Hecho cuando: falla con los cuatro nombres en sus formas, y deja pasar la palabra inglesa *move*.

## Los paquetes y el enlace con un programa

- [x] **T19** `tools/packages.py`: hacer los paquetes sin rutas del ordenador ni inventario, y mirar lo que sale. RF-21, RF-27
  - Hecho cuando: los tres paquetes y `ogr3d` salen limpios, y la comprobación falla con uno hecho sin la receta.
- [x] **T20** Instalar esos paquetes en un Python vacío, sin Rust a la vista. RF-21
  - Hecho cuando: arrancan, y con otra versión de Python no se instalan y se dice por qué.
- [x] **T21** `tools/link.py`: enlazar este repositorio con un programa, y soltarlo. H1
  - Hecho cuando: con un programa inventado, git no ve ningún cambio en él, su motor usa el código de esta carpeta, y al soltarlo no queda nada.
- [x] **T22** Primera pasada en Linux: el motor, los paquetes y el lanzador. RF-21. En las máquinas de GitHub
  - Hecho cuando: pasan las pruebas que haya, y los paquetes no piden una glibc mayor que la 2.34.

## Lo prometido

- [x] **T23** `promised.toml` y su comparación con lo que ofrece Python. RF-16, RF-17
  - Hecho cuando: falla y dice qué sobra, qué falta o qué ha cambiado, y la lista viaja en el paquete.
- [x] **T24** Lo mismo con lo que ofrecen las piezas de Rust. RF-16, RF-17
  - Hecho cuando: falla igual, y Rust no compila si hay algo público a lo que no se llega.
- [x] **T25** La lista contra la última etiqueta, y el registro de cambios. RF-18, RF-20
  - Hecho cuando: falla si la lista cambia sin subir el número, sin su línea o sin decir qué tiene que hacer cada programa. Sin ninguna etiqueta, todo entra como nuevo.
- [x] **T41** La pieza `door`, con lo que comparten las puertas a Python. RF-7, RF-23. Añadida el 2026-12-30, al empezar Slip3D
  - Hecho cuando: la puerta de aquí la usa y da lo mismo que antes, está en la lista de lo prometido, y la prueba del reparto sigue fallando si otra pieza llega a Python.

## La ventana

- [x] **T26** Comprobar un motor contra lo esperado, y saber si el común está enlazado. RF-14
  - Hecho cuando: distingue el motor correcto, el que falta, el de otra versión y el que se compiló con otro código.
- [x] **T27** Los datos de un programa y la ventana con sus menús y el buscador. RF-8, RF-9, RF-15
  - Hecho cuando: se abre con un programa inventado, toda acción está en un menú y en el buscador, y no hay nada apagado ni ningún menú vacío.
- [x] **T28** Tema e idioma, al momento. RF-10, RF-15
  - Hecho cuando: cambian los menús, los textos y los colores sin reiniciar, y no queda ningún texto sin traducir.
- [x] **T29** Las preferencias de cada programa. RF-11, RF-12
  - Hecho cuando: la primera vez sale en inglés y claro, después recuerda, dos programas no se pisan, y un tema o un idioma que ya no existe no se usa.
- [x] **T30** «Acerca de», con todo lo que pide RF-13 y un botón para copiarlo. RF-13
  - Hecho cuando: cabe en 1366 × 768 y con la escala al 150 %, y lo copiado dice lo mismo que se ve.
- [x] **T31** La franja que avisa de un motor que falta o no es el esperado. RF-14
  - Hecho cuando: la ventana se abre en los dos casos, y dice cuál es, qué esperaba, qué ha encontrado y qué hacer.
- [x] **T32** Lo que un programa necesita para probar su ventana, ofrecido desde aquí. RF-30, RF-32
  - Hecho cuando: el lanzador de aquí lo usa, está en la lista de lo prometido y avisa si una prueba deja algo cambiado.
- [x] **T33** Las pruebas de tiempo. RF-35
  - Hecho cuando: miden los dos topes, corren solas al final, y en GitHub se saltan y lo dicen.
- [x] **T42** El nombre del programa en la barra de tareas de Windows. RF-37. Añadida el 2026-12-31, al validar Slip3D
  - Hecho cuando: el botón de la barra dice el nombre, la orden que se le da abre el programa desde otra carpeta, y al cerrar no queda nada puesto.

## Cerrar

- [x] **T34** El trabajo de GitHub. RF-33, RF-34
  - Hecho cuando: está escrito, su contenido se lee sin errores, y consta que no se ha podido comprobar allí.
- [x] **T35** `AGENTS.md` con cómo se compila y se prueba, `README`, `THIRD_PARTY.md` y la tabla de carpetas. Escrito, además, lo que hay que pedir a OGR-Core y a OGR-GUI
  - Hecho cuando: siguiendo `AGENTS.md` desde una copia nueva, se compila y pasan las pruebas.
- [x] **T36** Ver la ventana en Windows, con `/ux-review`: dos idiomas, dos temas y solo con el teclado. RF-9 a RF-15
  - Hecho cuando: la lista de interfaz está marcada, con sus capturas miradas.
- [x] **T37** Todas las pruebas y la ventana, en Linux, en las máquinas de GitHub. La ventana, en capturas que hace `tools/pictures.py`
  - Hecho cuando: pasan todas, y la ventana se ha visto en los dos idiomas y los dos temas.
- [x] **T38** Romper a propósito, una a una, las pruebas del reparto. RF-31
  - Hecho cuando: está escrito qué dijo cada una, y todo vuelve a verde. En [faltas](faltas.md).
- [x] **T39** La etiqueta v0.1.0 y sus paquetes para Windows y Linux. RF-18, RF-19, RF-21. **Pide permiso aparte** para guardar en git, subir, etiquetar y publicar
  - Hecho cuando: la última pasada dice «vale para publicar», la etiqueta está en GitHub y el registro de cambios dice qué ha salido en Mac.
- [ ] **T40** Validación final. Todos los requisitos. **Espera a Slip3D T17**, que pasa sus pruebas con la etiqueta
  - Hecho cuando: cada requisito tiene su prueba en verde, los tiempos están medidos, la lista de interfaz está marcada, el ADR-0001 y [tecnología](../../constitution/tech-stack.md) dicen qué ha salido de las tres preguntas, y la especificación está en `spec/completed/`.

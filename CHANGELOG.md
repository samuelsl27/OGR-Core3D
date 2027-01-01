# Registro de cambios

Una parte por versión, la más nueva arriba. Mientras no sale, lleva «en desarrollo» en lugar de la fecha.

Lo que un programa puede usar de este repositorio está en [`promised.toml`](core/ogr3d_core/promised.toml). Hasta la 1.0, quitar o cambiar algo de esa lista sube el segundo número de la versión; lo demás, el tercero. Todo cambio de la lista se dice aquí con su nombre entero, y si se quita o se cambia algo, con «**Qué hay que hacer:**» y lo que le toca a cada programa. Una prueba lo comprueba contra la última etiqueta.

## 0.1.2 (en desarrollo)

- El núcleo pide OGR-Core, por su etiqueta, para las unidades. Hasta ahora solo lo usaban las pruebas. Llega con el núcleo a cada programa, también para sus pruebas, así que conviene que los programas **dejen de pedirlo por su cuenta**: si uno pide otra etiqueta, `pip` no lo instala. Para instalar los paquetes de una versión hace falta tener git.
- Una pieza nueva de Rust, `ogr3d-model`, para el modelo escrito. Por ahora solo dice cuál es: `ogr3d_model::PIECE`.
- La huella del código de una pieza del motor cuenta también los `.json` de su `src`. La de una pieza que no los lleva no cambia.

## 0.1.1 (2026-12-31)

- En Windows, el botón de la barra de tareas lleva el nombre del programa, y no «Python». Si se ancla, vuelve a abrir el programa. Los programas no tienen que cambiar nada.

**Probado.** En Windows 11, todas las pruebas, también las de tiempo, y el nombre leído en la barra con un programa abierto. En las máquinas de GitHub, todas menos las de tiempo, en Windows, en Linux (Ubuntu 22.04) y en Mac (macOS 15).

**Sin probar.** Anclarlo con el ratón. Si la orden que abre el programa pasa de 255 letras, Windows no la admite: se abre igual, y en la barra se sigue llamando «Python».

## 0.1.0 (2026-12-31)

La primera. Todo lo que promete es nuevo, así que ningún programa tiene que cambiar nada.

- El motor, `ogr3d_engine`: su versión, sus piezas y una operación de prueba, que se quitará cuando haya una de verdad.
- El núcleo, `ogr3d_core`: la versión, la lista de lo prometido, comprobar que un motor es el esperado, saber si este repositorio está enlazado, y lo que cada repositorio comprueba de sí mismo.
- La ventana, `ogr3d_gui`: los datos de un programa y abrirla, con sus menús, los dos idiomas, los dos temas, «Acerca de» y el aviso de un motor que falta o no es el esperado. También lo que necesita un programa para probar la suya.
- Las piezas de Rust que puede usar el motor de un programa: `ogr3d-base`, `ogr3d-terrain` y `ogr3d-door`, que es para su puerta a Python.

**Probado.** En Windows 11, todas las pruebas, también las de tiempo, y la ventana a la vista. En las máquinas de GitHub, todas menos las de tiempo, en Windows, en Linux (Ubuntu 22.04) y en Mac (macOS 15, con procesador de Apple); la ventana, en capturas hechas en Linux. En Mac pasan, aunque no se promete.

**Sin probar.** Un Linux con su escritorio, Debian 12 y la ventana en Mac.

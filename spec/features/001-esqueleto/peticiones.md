# Peticiones 001. Lo que se pide a otros repositorios

Sale de la especificación [001](spec.md). Aquí se deja escrito; **lo hace una sesión de cada repositorio, y no esta**. Ninguna impide cerrar la 001.

## A OGR-Core

**Cuándo**: con la etiqueta v0.1.0 de este repositorio ya puesta. Antes, la fila apuntaría a algo que no existe.

**Qué se usa de él**: solo el lanzador de pruebas y su comprobación de rastros, `ogr_core.testing`. Entra por el extra `test` y ningún programa lo instala. El núcleo de cálculo se usará con la especificación 002.

1. **La fila en `docs/consumidores.md`**:

   | Programa | Repositorio | Núcleo que fija | Desde | Suite entera |
   |---|---|---|---|---|
   | OGR Core3D | `samuelsl27/OGR-Core3D` | `v0.2.39` | su v0.1.0 | `python tests/_runner.py` |

   La versión está en el extra `test` de `core/pyproject.toml`.

2. **Que sus versiones no esperen a estas pruebas.** Está decidido en la [tecnología](../../constitution/tech-stack.md#1-lo-decidido): si una versión suya rompe algo aquí, se sigue con la anterior hasta arreglarlo. Su prueba `tests/test_ci_programs_v023.py` pide, para cada programa de la tabla, un trabajo de GitHub o una razón escrita para no tenerlo. La razón es esa, y además que este repositorio pide Python 3.14 y Rust.

3. **Mirar si su trabajo `pins` admite la fila.** Compara cada una con el `pyproject.toml` de la rama principal, y aquí ese archivo no está en la raíz.

OGR Slip3D fija la misma versión en `app/pyproject.toml`, para lo mismo. Si conviene que tenga su fila lo decide OGR-Core.

## A OGR-GUI

**Cuándo**: antes del primer instalador de un programa 3D.

1. **Pedir solo el paquete básico de Qt**: `PySide6-Essentials` en lugar de `PySide6`, con las mismas condiciones de versión. El entero añade partes que no usa y que [solo se ofrecen con licencia GPL](https://doc.qt.io/qt-6/licensing.html), como las gráficas. La tecnología de los programas 3D las deja fuera de lo que se reparte.

   **La evidencia**: en su v0.2.11, todo lo que `ogr_ui` toma de Qt viene de `QtCore`, `QtGui`, `QtWidgets` y `QtTest`, que están en el básico. Aquí la ventana funciona sin usar nada más, y una prueba lo comprueba.

   **Lo que hay que mirar allí**: qué programa de la suite usa partes de fuera del básico y las recibe hoy por OGR-GUI. Tendría que pedirlas él.

2. **La fila en su `docs/consumidores.md`**: OGR Core3D, `samuelsl27/OGR-Core3D`, `v0.2.11`, en `gui/pyproject.toml`, desde su v0.1.0. Los programas 3D la reciben con la etiqueta de este repositorio.

3. **La barra de menús se mueve al cambiar de tema.** En su v0.2.11, el tema claro le deja un margen (`padding: 2px 6px`, y `spacing: 3px`) que el oscuro no tiene, en `ogr_ui/themes/__init__.py`. Al pasar de uno a otro, los menús se corren unos píxeles y todo lo de debajo sube. Es un detalle (P3) y lo hacen todos los programas que usen los dos temas.

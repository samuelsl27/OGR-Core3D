# Tecnología

> Aprobado por la propietaria el 2026-12-30.

Tres estados: **decidido**, por la propietaria el 2026-12-30; **propuesto**, que espera su respuesta; y **por especificar**, que se cierra en la especificación que lo use. Nada propuesto se da por hecho.

## 1. Lo decidido

| Qué | Decisión |
|---|---|
| Repositorios | Cinco: este, con lo común, y uno por programa. Nacen en privado. El común y Slip3D se abren con el esqueleto; los demás, cuando sirvan |
| Programas | Cuatro, que se instalan por separado, con la misma ventana y el mismo tipo de archivo por dentro |
| Cálculo | Todo en Rust, desde el primer día |
| Ventana y archivos | Python con Qt 6 |
| Por dónde se empieza | OGR Slip3D |
| Pruebas en GitHub | Una sola versión de Python, la **3.14**. Windows y Linux en cada cambio; Mac, solo al sacar una versión |
| Windows | Se exige **Windows 11**. Es lo que pide Qt 6.12, la versión que ya se usa para desarrollar los programas 2D |
| OGR-Core | Se usa **sin que las pruebas de 3D frenen sus versiones**, como los programas de bloques. Si una versión rompe algo aquí, se sigue con la anterior hasta arreglarlo |
| Otras condiciones | Se conserva la opción de ofrecer algún día un servicio de pago con otras condiciones, como en 2D. Por eso no se enlaza código GPL o AGPL de otros (§6), y cada repositorio lleva `CLA.md` y `CONTRIBUTING.md`, como OGR-GUI y OGR-Core |

El porqué, y lo que se descartó, en el [ADR-0001](../../docs/decisiones/ADR-0001-cinco-repositorios-y-un-lenguaje-por-capa.md).

## 2. Lo propuesto, que espera respuesta

Nada por ahora. Las tres últimas (Windows 11, Python 3.14 y las versiones de OGR-Core) las contestó la propietaria el 2026-12-30 y están en §1. Lo que siga sin decidir se cierra en su especificación.

## 3. Las capas

```
un programa, en su repositorio        este repositorio
──────────────────────────────        ────────────────────────────────────
app/     diálogos, vistas        →    gui/      ventana común, sobre OGR-GUI
                                        ↓
                                      core/     proyecto y órdenes, sin Qt;
                                        ↓       usa OGR-Core
engine/  su método, en Rust      →    engine/   las piezas de cálculo, en Rust,
                                                y su puerta a Python
```

Las flechas van de quien usa a lo usado. Nadie conoce a quien tiene encima. Lo vigila una prueba desde la especificación 001, que falla si:

- `engine/`, `core/` o `gui/` nombran a un programa;
- `core/` importa Qt, o algo de `gui/`;
- una pieza del motor que no sea la puerta, o lo que las puertas comparten, depende de Python;
- una pieza del motor usa otra que no tiene en su lista.

Cada programa lleva la suya, que falla si usa a otro programa, o algo del común que no está en la lista de lo prometido.

### Las piezas del motor

| Carpeta | Qué lleva | Quién la usa |
|---|---|---|
| `base` | Errores, reparto entre núcleos, vectores y tensores | Todas |
| `model` | Qué puede llevar un proyecto, leer el modelo escrito y sacar su huella | Los cuatro |
| `terrain` | Superficies, la lista de piezas, **qué hay en un punto y en una vertical**, presión de agua dada | Los cuatro |
| `random` | Distribuciones, muestreo y campos aleatorios | Los cuatro |
| `results` | Escribir y leer resultados; piel, cortes e isosuperficies para la vista | Los cuatro |
| `laws` | Resistencia, leyes tensión-deformación y curvas de agua del suelo | Slip3D, FEM3D y Move |
| `solids` | Formas, uniones y cortes, juntar superficies | Slip3D y FEM3D |
| `mesh` | Limpiar el contorno, mallar, desdoblar juntas y medir la calidad | FEM3D; Slip3D para la filtración |
| `equations` | Matriz dispersa y cómo se resuelve | FEM3D y la filtración |
| `seepage` | Flujo de agua, permanente y transitorio | Slip3D y FEM3D |
| `cli` | El motor desde la línea de órdenes, sin Python | Los cuatro |
| `door` | Lo que comparten las puertas a Python: leer las tablas que llegan y devolver los errores | Solo las puertas, la de aquí y la de cada programa |
| `python` | La puerta | El núcleo |

Los métodos viven en su programa: `equilibrium` en Slip3D, `rockfall` en MoveBlock, `runout` en Move y `elements` en FEM3D. Por eso `seepage` no depende de los elementos de FEM3D, y Slip3D calcula su agua sin cargar con él.

La lista exacta de quién puede usar a quién está en [`engine/pieces.toml`](../../engine/pieces.toml), que lee la prueba. Hay una pieza más, `promised`, que solo sirve a las pruebas: lee lo que ofrecen las demás.

Con la especificación 001 quedaron cerrados los nombres de `base`, `terrain`, `door`, `cli` y `python`, y los de los paquetes de Python: `ogr3d_engine`, `ogr3d_core` y `ogr3d_gui`. Con la 002, el de `model`. Los de las piezas que todavía no existen son una propuesta.

## 4. Lo que el común promete a los programas

Cerrado con la especificación 001, y comprobado con OGR Slip3D el 2026-12-31. El modelo de ejemplo de cada tipo de cálculo llegó con la 002.

| Qué | Cómo |
|---|---|
| **La lista de lo prometido** | [Un archivo](../../core/ogr3d_core/promised.toml) con todo lo que un programa puede usar, de Python y de Rust. Una prueba falla si cambia sin querer |
| **El número de versión** | Quitar o cambiar algo de la lista sube el número y se escribe en el registro de cambios, con lo que hay que hacer en el programa |
| **Cómo se fija** | Cada programa pide una etiqueta de este repositorio, la misma para la parte de Rust y la de Python |
| **Lo compilado** | Cada versión da sus paquetes compilados para Windows y Linux. Para tocar la ventana de un programa basta con Python; Rust solo hace falta para tocar su cálculo |
| **El motor de cada programa** | Se compila aparte, y coge de aquí el código de las piezas que necesita. Entre los dos pasan tablas de números y el modelo escrito, no objetos de Rust. El precio: algunas piezas van dos veces en el instalador. **Comprobado** en Windows y en Linux; hoy se repiten 250 kB ([medida](../../docs/decisiones/ADR-0001-cinco-repositorios-y-un-lenguaje-por-capa.md#lo-que-ha-salido-de-la-especificación-001)) |
| **Qué hace falta para etiquetar** | Las pruebas de este repositorio, que llevan un modelo de ejemplo de cada tipo de cálculo. No se espera a las de los programas |

Para que un cambio aquí no cueste horas en llegar al programa:

- **Se trabaja en los dos a la vez**, en el ordenador, con el común enlazado desde su carpeta. Solo se etiqueta al terminar una mejora.
- **Un programa no se publica con el común enlazado**: una prueba exige que esté fijado por etiqueta.
- **Un programa que se queda más de tres versiones atrás recibe un aviso** en sus pruebas. No las para.

## 5. Con qué se hace

Ninguna biblioteca entra hasta que la pide una especificación aprobada, y la propietaria da el sí a instalarla. Versiones miradas el 2026-12-30, salvo las tres de Rust de la 002, del 2027-01-01, y las marcadas con *, que son del estudio anterior y hay que volver a mirar.

| Para qué | Qué | Licencia | Entra con |
|---|---|---|---|
| Puerta entre Rust y Python | PyO3 0.30.1, con maturin 1.17.3 | MIT o Apache-2.0 | 001 |
| Pasar tablas entre Rust y Python | NumPy 2.6.0 y, en Rust, `numpy` 0.30.0 | BSD-3 y BSD-2 | 001 |
| Ventana | PySide6 Essentials 6.12.1 | LGPL-3 | 001 |
| Interfaz común de la suite | OGR-GUI, fijada por etiqueta | AGPL-3 | 001 |
| Unidades, DXF, informe y modelos 2D | OGR-Core, fijada por etiqueta | AGPL-3 | 002 |
| Leer el modelo escrito, en Rust | `serde_json` 1.0.158, con su opción de números exactos | MIT o Apache-2.0 | 002 |
| La huella del modelo | `sha2` 0.11.3 | MIT o Apache-2.0 | 002 |
| Descomprimir el modelo, en la línea de órdenes | `miniz_oxide` 0.9.1 | MIT, Zlib o Apache-2.0 | 002 |
| Triangular el terreno | `spade` 2.15.1 | MIT o Apache-2.0 | 003 |
| Vista 3D | VTK 9.7.3 | BSD | 006 |
| Archivo de resultados | `hdf5-metno` 0.15.5 | MIT o Apache-2.0 | 008 |
| Juntar superficies | geogram 1.10.2*, sin sus módulos opcionales TetGen y Triangle | BSD | `solids` |
| Sistemas de ecuaciones | `faer` 0.24.4 | MIT | `equations` |
| Mallador, hasta tener uno propio | Gmsh 5.0.0, **en un programa aparte** | AGPL-3 | `mesh` |
| Mallador de reserva | Netgen 6.2.2608 | LGPL-2.1 | Solo si el anterior no vale |
| Piezas de CAD | OCCT 8.0.2* | LGPL-2.1 | Después de la primera versión |

Reglas:

- **Nada de C++ propio.** Lo que esté en C++ es de otros y va detrás de una puerta propia pequeña, para poder cambiarlo.
- **Lo que hay en OGR-Core y OGR-GUI se usa, y no se copia.** Lo que falte y sirva también en 2D se les propone.
- **La vista 3D parte una vez del código de los programas de bloques**, y desde ahí es de aquí. Al copiarla se copian sus defectos conocidos, el dibujo en los Linux actuales y en los Mac sin tarjeta gráfica. Hay que resolverlos antes de publicar.

## 6. Licencias de lo que se usa

Los cinco repositorios son AGPL-3.0-or-later. Esto es una lectura técnica, no un dictamen jurídico.

| | Qué | Por qué |
|---|---|---|
| **Vale** | MIT, BSD, Apache-2.0; LGPL si se enlaza de forma dinámica | Compatibles, y no cierran nada |
| **Fuera, para conservar la opción de otras condiciones (§1)** | Gmsh enlazado, TetGen, CGAL, UMFPACK, CHOLMOD supernodal, PyQt6 y los módulos de Qt que solo son GPL | Son GPL o AGPL de otros: el programa entero quedaría atado a ella |
| **Fuera en cualquier caso** | MUMPS, SCOTCH, PaStiX, MKL PARDISO, cuDSS, HSL, Triangle, MeshLib y trueform | Condiciones incompatibles con la AGPL, propietarias o que limitan el uso |

Una biblioteca que no esté en esta tabla no entra sin mirar antes su licencia y anotarla aquí.

**Lo que trae OGR-Core**, que se instala con el núcleo desde la 002, mirado el 2027-01-01 en lo instalado: SciPy, h5py y ReportLab, BSD; Shapely, BSD, con GEOS dentro, que es LGPL-2.1 y va en su propia biblioteca; ezdxf, MIT, y las cinco que traen estas, MIT o parecidas. Todas valen. ReportLab lleva además una letra, DarkGarden, con licencia GPL-2.0. No se usa ni se enlaza, y **un instalador la deja fuera**. La lista entera, en [obras de otros](../../THIRD_PARTY.md#installed-beside-it).

**El mallador va en un programa aparte**, al que se le pasa un archivo y devuelve otro. Se entiende que así su licencia no alcanza al resto, y además se puede cambiar por otro sin tocar lo demás. **Se quiere uno propio, en Rust**, que lo sustituya: primero por capas, y el general al final. Consultar a un abogado solo hará falta si un día se ofrece un servicio de pago con Gmsh todavía dentro. Decidido el 2026-12-30; la primera entrega de Slip3D no usa mallas.

## 7. Sistemas y pruebas

| Qué | Cómo | Estado |
|---|---|---|
| Python | **Una sola versión, la 3.14.** Python no tiene versiones de largo soporte, y esta recibe arreglos hasta octubre de 2030. Los paquetes declaran solo esa, para que nadie los instale con otra sin probar | Decidido |
| Máquinas de GitHub, en cada cambio | Windows y Linux | Decidido |
| Máquinas de GitHub, al sacar una versión | Lo mismo, y además Mac. Se corrige lo que salga antes de publicar | Decidido |
| Windows | Windows 11 | Decidido |
| macOS | 14.4 o posterior, solo con procesador de Apple | Por especificar |
| Linux | x86-64 con glibc 2.34 o posterior, como Ubuntu 22.04 y Debian 12. Es lo que pide Qt 6.12.1 | Decidido (001) |
| Lanzador de pruebas de Python | El de OGR-Core, como en la suite. Sin `pytest` | Decidido (001) |
| Pruebas de Rust | `cargo test`, desde el mismo lanzador | Decidido (001) |

La versión de Python se vuelve a mirar una vez al año. Quien use un instalador no lo nota, porque lleva la suya dentro.

**Este repositorio se abre antes que los programas**, porque sus máquinas de GitHub tienen que leerlo y en privado no podrían: el permiso de cada trabajo solo vale para su propio repositorio ([ayuda de GitHub](https://docs.github.com/en/actions/concepts/security/github_token)).

**Tiempos máximos.** Cada especificación de motor o de vista escribe cuánto puede tardar, con qué tamaño de modelo, con cuántos hilos y en qué equipo. El de referencia tiene 16 núcleos, 64 GB, gráfica integrada y Windows 11. Las pruebas de tiempo corren solas, sin otra cosa en marcha, y no cuentan en las máquinas de GitHub, que cambian de una vez a otra.

## 8. Los demás contratos

Lo que una pieza promete a otra se escribe antes que el código, lleva número de versión, y una prueba comprueba que los dos lados cumplen. El archivo del modelo y las órdenes están cerrados con la especificación 002. **Los otros tres son una propuesta**, que se cierra en la suya.

| Contrato | En qué consiste | Dónde se cierra |
|---|---|---|
| Archivo del modelo | Un ZIP con el modelo en JSON y una copia de cada archivo traído, [el mismo formato en los cuatro](../../docs/formato-del-proyecto.md). Las propiedades de un material van **por grupos, y no por programa**: cada grupo está una vez y lo usan todos los que lo necesiten. Los nombres ya cogidos están en [una lista](../../docs/grupos-de-propiedades.md). Lo que es de un programa que no está **se conserva** | Cerrado (002) |
| Órdenes | Nombre y datos, y **no hay otra manera de cambiar el modelo**. Las comunes, en el núcleo; las de cada programa, con su nombre delante. Cada una se deshace, y juntas hacen un guion que repite el modelo | Cerrado (002) |
| Archivo de resultados | HDF5, al lado del modelo. Dice con qué método y con qué modelo se calculó. Lo que se dibuja lo abre cualquier visor científico | 008 |
| De un programa a otro | Archivos. Ninguno llama a otro. El que recibe avisa si el original ha cambiado | La especificación de cada paso |
| Puertas del motor | «¿Qué hay aquí?», mallador, ecuaciones, ley, contacto entre suelo y estructura, y vista con reloj | La especificación de cada pieza |

## 9. Otras decisiones técnicas

- **Solo tetraedros.** Cuál, lo decide un ensayo antes de escribir los elementos de FEM3D.
- **La matriz, simétrica de fábrica.** Pide la mitad de memoria. La puerta admite la otra.
- **El agua tiene un solo cálculo, implícito**, para las dos maneras de resolver.
- **El motor se puede usar sin Python** desde la primera entrega.

## 10. Lo que se vuelve a mirar

**La ventana en Rust**, en el primer trimestre de 2027 y después una vez al año. El criterio está en el [ADR-0001](../../docs/decisiones/ADR-0001-cinco-repositorios-y-un-lenguaje-por-capa.md#cuándo-se-vuelve-a-mirar).

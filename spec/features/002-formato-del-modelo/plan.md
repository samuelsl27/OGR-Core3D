# Plan 002. Formato del modelo y lista de órdenes

> Estado: aprobado por la propietaria el 2027-01-01, con los tres cambios de la especificación, los de la constitución y la lista de lo que se baja.

Sin código. Cada apartado dice qué requisito cubre.

## Lo que se ensayó antes de escribirlo

El 2027-01-01, en Windows y con Python 3.14, con código desechable que no está en ningún repositorio. Otras sesiones calculaban a la vez en el equipo, así que los tiempos son más bien altos. El proyecto es el del [tiempo máximo](spec.md#tiempo-máximo): 114 MB en dos archivos.

| Qué se miró | Qué salió |
|---|---|
| ¿Cuánto tarda en abrirse? | El modelo, 1 ms. Comprobar además que las dos copias no están dañadas y sacarlas, **0,43 s**; sin comprimir, 0,21 s |
| ¿Y en guardarse? | 0,50 s comprimiendo poco, y queda en 50 MB. Sin comprimir, 0,22 s |
| ¿Y en traer un archivo de 64 MB? | 0,11 s, con su huella |
| ¿Se puede deshacer guardando cada modelo entero? | Sí. Cada uno comparte con el anterior lo que no cambia: 1000 órdenes y deshacerlas, 8 ms |
| ¿Vuelven igual los números escritos como texto? | Sí, 300 000 al azar. Pero el lector de Python se traga tres cosas que no puede aceptar: `1e999` lo lee como infinito, `NaN` lo admite, y de un dato repetido se queda con el último sin decirlo |
| ¿Son exactas las unidades de OGR-Core? | Sí: el peor error relativo es 7·10⁻¹⁵, y se pide 10⁻¹² |
| ¿Ha cambiado OGR-Core en lo que se usa aquí? | No. Entre la v0.2.39, que ya está instalada, y la v0.2.42, las unidades son las mismas |
| Si el núcleo pide OGR-Core por su dirección, ¿qué pasa con los programas? | Les llega solo, sin nombrarlo. Si un programa pide la misma etiqueta para sus pruebas, se instala bien. Si pide otra, `pip` se niega |
| ¿Funcionan las rutas de más de 260 letras? | En este equipo sí, pero porque Windows las tiene activadas. En otros hay que pedirlas de una manera especial, que también se probó y funciona |

No se ha ensayado la parte de Rust, porque pide bajar bibliotecas.

## Lo que hay que cambiar en la especificación

Aprobados con este plan y escritos allí el 2027-01-01.

| Requisito | Cambio | Por qué |
|---|---|---|
| Tiempo máximo | Abrir, **1 s** en lugar de 0,5 s | Ya hay medida: 0,43 s, comprobando todas las copias. Con 0,5 s la prueba fallaría cualquier día. Abrir sin comprobarlas tardaría 1 ms, y un archivo dañado saldría horas después |
| RF-58 | Con los datos de cada programa y de cada grupo se guarda su versión y **qué es cada dato**. De ahí sale qué piezas, materiales, copias y grupos usan | Si solo se guarda la lista de lo que usan, el motor no puede sacar la misma huella que Python (RF-52) sin conocer el programa |
| Lo prometido a los programas | Slip3D **deja de pedir OGR-Core por su cuenta**, en lugar de pedir la misma etiqueta | Ya le llega con el común, también para sus pruebas. Así la etiqueta está escrita en un solo sitio, y no puede haber dos distintas |

Y en la constitución, al programarlo:

| Dónde | Qué |
|---|---|
| [Tecnología, las piezas del motor](../../constitution/tech-stack.md#las-piezas-del-motor) | Una pieza nueva, `model`: lee el modelo escrito y saca su huella. La usan los cuatro programas |
| [Tecnología, §5](../../constitution/tech-stack.md#5-con-qué-se-hace), [§6](../../constitution/tech-stack.md#6-licencias-de-lo-que-se-usa) y [§8](../../constitution/tech-stack.md#8-los-demás-contratos) | Las bibliotecas de abajo, con su licencia. El archivo del modelo y las órdenes dejan de ser una propuesta. Cada material lleva grupos, y no un bloque por programa |
| [Convenios, §5](../../constitution/convenios.md#5-unidades) | Una frase: «En el archivo del modelo, las mismas que dentro del motor, salvo los ángulos, que van en grados» |
| [Convenios, §2](../../constitution/convenios.md#2-ejes-y-orientaciones) | Una fila: una cara mira hacia el aire o hacia el hueco; si no los hay, hacia fuera de su pieza |

## Decisiones

### El archivo

| Decisión | Alternativa descartada, y por qué | Requisito |
|---|---|---|
| **Un ZIP con `model.json` y una carpeta `files/`.** Python lo lee y lo escribe sin ninguna biblioteca añadida | HDF5: el modelo no se podría leer con un editor de texto. Solo JSON, con las copias dentro como letras: un tercio más grande, y no hay quien lo abra | RF-1, RF-4, RF-17 |
| **Al abrir se leen y se comprueban todas las copias, y se sacan a una carpeta de trabajo** propia del proyecto, que se borra al cerrarlo | Leerlas del proyecto cuando hagan falta: si otro programa lo guarda entretanto, se pierden, y los daños no se ven hasta entonces. Tenerlas en la memoria: no cabría un archivo de varios GB | RF-11, RF-57 |
| En la carpeta de trabajo el nombre lo pone el programa, y del ZIP solo se saca lo que nombra el modelo, hasta el tamaño que dice | Sacar todo con los nombres que traiga: es como se cuela un archivo fuera de su sitio | RF-11 |
| **Guardar escribe un archivo nuevo al lado y, cuando está entero, lo cambia por el anterior** | Escribir encima: un fallo a medias deja los dos perdidos | RF-9 |
| Para saber si el archivo ha cambiado se compara su final, donde un ZIP lleva la cuenta de todo lo que tiene. Cuesta 0,2 ms | La fecha: la cambian las copias de seguridad, y dos guardados seguidos pueden llevar la misma | RF-10 |
| Las copias se comprimen poco, y no se tocan las que no se reducen al menos una quinta parte, como las que ya vienen comprimidas | Comprimir más: 2,6 s para quedar en 34 MB en lugar de 50 | Tiempo máximo |
| Dentro del ZIP no va ninguna fecha, y el texto se escribe siempre en el mismo orden | Dejar la hora: dos guardados del mismo modelo serían archivos distintos | RF-3 |

### Qué puede llevar

| Decisión | Alternativa descartada, y por qué | Requisito |
|---|---|---|
| **Lo que puede llevar el archivo está descrito una vez, en `format.json`**, dentro de la pieza `model` del motor: cada dato, con qué es, sus límites, su valor de partida y si cuenta para la huella. Python se lo pide al motor, y los dos leen y comprueban con él | Escribirlo en los dos lados: un día dejan de coincidir. Un solo lector, en Rust: no habría con qué comparar, y las órdenes se comprueban en Python | RF-5, RF-7, RF-33, RF-53 |
| Un dato es una de estas clases: número con su magnitud, entero, sí o no, texto, una de varias opciones, color, día, punto, pieza, material, copia, sitio de unas caras, lista o ficha con más datos | Un esquema general, de los que hay hechos: no saben qué es una pieza ni una unidad, y piden otra biblioteca en cada lado | RF-63, RF-29, RF-30 |
| **Un programa describe sus datos con esas mismas clases, y la descripción se guarda con ellos.** Por eso, aunque el programa no esté, se sabe qué piezas usa, se avisa al quitarlas y sale su huella | Guardar los datos cerrados: lo que usan quedaría a ciegas | RF-8, RF-58, RF-63 |
| Cada pieza, material y copia lleva una letra y un número, como `p3`. El último número usado se guarda, y no se vuelve a dar aunque se borre | Números al azar: repetir un guion daría otro archivo | RF-60, RF-27 |
| El archivo recuerda el último nombre de lo que se quitó, mientras algo lo use | Quitar también la referencia: no se podría decir qué falta | RF-28, RF-31 |
| **Un dato que se añada en una versión futura trae en `format.json` desde cuándo está y qué vale si falta.** Así los dos lados leen igual un proyecto antiguo | Un programa de conversión por versión y por lenguaje. Hará falta si un día algo cambia de sitio, y entonces se escribe | RF-6, RF-56 |
| El lector rechaza el infinito, `NaN`, los números que no caben, los datos repetidos y los que no conoce | Lo de fábrica: los tres primeros pasan sin avisar | RF-2, RF-7 |
| Un programa da su conversión si cambia la forma de sus datos. Un grupo lo trae quien lo define, sea el común o un programa | Que la escriba el común: tendría que conocer a cada programa | RF-34, RF-58 |

### El modelo y las órdenes

| Decisión | Alternativa descartada, y por qué | Requisito |
|---|---|---|
| **El modelo no se modifica nunca: cada orden devuelve otro**, que comparte con el anterior todo lo que no cambia. Deshacer es volver al de antes | Que cada orden sepa deshacerse: hay que escribir y probar dos veces cada una, y la que falle deja el modelo a medias | RF-37, RF-39 a RF-41 |
| Con eso, una orden que falla no deja nada, varias son un solo paso, y una que no cambia nada se ve porque el modelo es igual. No se pone límite a los pasos | Quedarse con los últimos 200: no ahorra nada que se note | RF-39 a RF-42 |
| **Una sola manera de dar órdenes**: el nombre y los datos, como `do("material.add", name="Clay", unit_weight=19.0)`. La usan la ventana, el guion y quien programa | Además, una función por orden: serían dos maneras, y las de los programas se quedarían fuera | RF-36, RF-44, RF-50 |
| Los datos de una orden se describen con las mismas clases. En el archivo va la identidad, y en la orden, el nombre | Comprobar a mano en cada orden: los avisos saldrían distintos | RF-26, RF-38, RF-61 |
| **Lo que añade un programa va en un solo objeto**, `Addon`, que se da al crear o abrir el proyecto: su nombre, versión y extensión, cómo son sus datos, sus órdenes, sus grupos, sus avisos y qué propiedades necesita | Apuntarse en una lista general al cargarse: dos programas a la vez se mezclarían, y una prueba dejaría rastro | RF-12, RF-49, RF-50 |
| Si al abrir hay datos de otro programa, guardar va al mismo archivo | Hacer otro con la extensión propia: quedarían dos proyectos del mismo trabajo, cada uno con una parte | RF-59 |
| Traer un archivo lo copia a la carpeta de trabajo y saca su huella de una vez. Cambiarlo conserva su identidad, su unidad y la manera de leerlo | Guardar solo dónde está y copiarlo al guardar: si cambia entretanto, el modelo no es el que se vio | RF-13 a RF-16 |
| El origen lo pone la misma orden que trae las coordenadas, así que se deshace con ella | Una orden aparte: deshacer una sola lo dejaría a medias | RF-21 a RF-23 |
| **El guion es un programa de Python corriente**, con las órdenes una debajo de otra. Empieza diciendo de qué se parte y dónde buscar los archivos | Un formato propio: habría que escribir quien lo lea | RF-42, RF-43, RF-62 |
| El guion busca los archivos por tamaño y después por huella | Sacar la huella de todo lo que haya en la carpeta: con una carpeta grande no acabaría | RF-43 |

### Avisos, unidades y huella

| Decisión | Alternativa descartada, y por qué | Requisito |
|---|---|---|
| **El núcleo lleva sus textos en inglés y su lista en español**, sin usar OGR-GUI. La ventana añade esa lista a las suyas, como ya hace con las de cada programa | Traducir solo en la ventana: desde Python no habría español | RF-45 |
| Un aviso lleva nombre, nivel, a qué se refiere, con qué valores y su texto. Darlo por visto guarda lo primero y lo tercero con sus valores | Guardar el texto: cambiar una palabra lo haría volver | RF-46 a RF-48 |
| Las unidades salen de OGR-Core, en un solo módulo del núcleo. Quien crea el proyecto dice cuáles. También sale de allí el color de un material nuevo, para que sea el de los demás programas de la suite | Escribirlas otra vez aquí: ya están probadas allí, y son las de toda la suite | RF-18 a RF-20 |
| El peso que vale encima y debajo del agua lo da el modelo, con una sola función | Que lo elija cada programa: cuatro veces la misma regla | RF-24, RF-25, RF-32, RF-35 |
| **La huella es SHA-256 de lo que llega al cálculo**, con cada número como sus ocho bytes y no como texto. El origen entra. Se queda fuera lo que no cuenta, lo que no se usa y lo que conserva su valor de partida. Una pieza cuenta por su sitio en la lista, y un material, por lo que lleva | La huella del archivo: cambiaría con un comentario. Los números como texto: Python y Rust los escriben distinto (`1e+16` y `1e16`) | RF-51 |
| **La pieza `model` del motor lee el texto y da el modelo; la línea de órdenes, además, abre el ZIP.** Solo lee `model.json`, así que el lector es nuestro y corto, con una biblioteca para descomprimir | La biblioteca habitual para ZIP: trae más de diez detrás, para hacer cosas que aquí no se hacen | RF-52, RF-53 |
| La prueba de lo que no puede ser público reconoce un proyecto, mira el modelo y mira cada copia como un archivo más | Dejar los ejemplos fuera de la búsqueda: es donde se colaría algo | RF-55 |
| Los cuatro ejemplos van dentro del núcleo: el guion y el proyecto que sale de él | En las pruebas: los programas no los tendrían | RF-54 |

## Capas y archivos

- `engine/model/`: la pieza nueva. `format.json`, leer el modelo, sus clases de datos y la huella.
- `engine/cli/`: abrir el ZIP y una orden más, `ogr3d model`.
- `engine/python/`: entrega `format.json` al núcleo.
- `engine/base/` y `core/ogr3d_core/stamp.py`: la huella del código de una pieza cuenta también sus `.json`. Si no, `format.json` podría cambiar sin que se note que falta compilar.
- `core/ogr3d_core/`:
  - `model.py`: el modelo, las piezas, los materiales, las copias y los sitios.
  - `kinds.py`: las clases de datos, y comprobarlos. `form.py`: pedirle `format.json` al motor.
  - `written.py`: el modelo como texto, y leerlo. `review.py`: qué hay que decir de un modelo.
  - `archive.py`: abrir, guardar y la carpeta de trabajo.
  - `orders.py`: las órdenes comunes. `project.py`: el proyecto, con sus pasos y su guion.
  - `addon.py`, `notices.py`, `spanish.py`, `units.py` y `fingerprint.py`.
  - `examples/`: los cuatro.
  - `checks/hidden.py`: mirar dentro de un proyecto.
- `gui/`: añade la lista en español del núcleo. Nada más.
- `docs/formato-del-proyecto.md`: el formato, parte por parte, con cómo se saca la huella. `docs/grupos-de-propiedades.md`: los nombres que ya están cogidos.

## Lo prometido a los programas

Entra lo de la tabla y nada sale, así que vale el tercer número: la **0.1.2**.

| De | Se promete |
|---|---|
| `ogr3d_core.project` | `new`, `open` y `Project`: dar órdenes, varias en un paso, deshacer, rehacer, comprobar, guion, huella, guardar y cerrar |
| `ogr3d_core.model` | El modelo y lo que lleva, para leerlo |
| `ogr3d_core.addon`, `kinds` | `Addon`, y con qué se describen los datos, las órdenes, los grupos y los avisos |
| `ogr3d_core.notices` | El aviso y sus niveles |
| `ogr3d_core.units` | Convertir un número, y su etiqueta |
| `ogr3d_core.examples` | Los cuatro ejemplos |
| Rust | La pieza `ogr3d-model`: leer el modelo escrito, lo que lleva y su huella |

Qué tiene que hacer Slip3D cuando suba a la 0.1.2: **quitar OGR-Core de sus pruebas** y hacer que su lanzador mire qué etiqueta pide el común. Lo hace una sesión suya. Si tarda, no se rompe nada mientras las dos etiquetas sean la misma, como hoy. La prueba de lo que no puede ser público mira más cosas, y se llama igual.

## Formatos

### El archivo del proyecto

Un ejemplo recortado. Los números son inventados.

```json
{
 "format": 1,
 "saved_by": {"program": "example_slope", "version": "0.1.0"},
 "units": {"length": "m", "force": "kN", "stress": "kPa", "time": "s", "mass": "t", "energy": "kJ", "angle": "deg"},
 "positive": "compression",
 "project": {"title": "Ladera norte", "author": "", "company": "", "comments": "", "seen_in": "metric_kpa", "origin": [680000.0, 4160000.0]},
 "last": {"piece": 2, "material": 1, "file": 1},
 "files": [
  {"id": "f1", "name": "terreno.xyz", "inside": "files/f1_terreno.xyz", "bytes": 48213, "sha256": "9f2c…", "day": "2027-01-01", "unit": "m", "from": [680120.5, 4160310.0], "to": [680870.5, 4160990.0]}
 ],
 "materials": [
  {"id": "m1", "name": "Arcilla", "color": "#b5835a", "unit_weight": 19.0, "saturated_unit_weight": 20.5, "groups": {"example_strength": {"cohesion": 12.0, "friction_angle": 24.0}}}
 ],
 "pieces": [
  {"id": "p1", "name": "Terreno", "role": "terrain", "file": "f1"},
  {"id": "p2", "name": "Suelo", "role": "layer", "material": "m1"}
 ],
 "gone": [],
 "groups": {"example_strength": {"version": 1, "is": {"cohesion": "…", "friction_angle": "…"}}},
 "programs": {"example_slope": {"version": 1, "needs": ["unit_weight", "example_strength"], "is": {"supports": "…"}, "data": {"supports": [
  {"where": {"pieces": ["p2"], "dip": [60.0, 90.0], "facing": "up"}}
 ]}}},
 "accepted": [],
 "assumed": []
}
```

- **Un dato vacío no se escribe.** Nunca va como cero.
- **El nombre de una copia dentro del ZIP** lleva delante su identidad y solo letras, cifras, puntos y guiones. El suyo de verdad va en `name`.
- `gone` es lo que se ha quitado y todavía usa algo, con su último nombre. Lo pedía la tabla de arriba, y al ejemplo le faltaba: se añadió en la T8.
- `is` dice qué es cada dato. `accepted`, los avisos dados por vistos. `assumed`, lo que se puso al abrir un proyecto antiguo.
- En una copia, `unit` es la unidad de longitud en que está. Al hacer la T7 se le cambió el nombre: con el de antes, `length`, se confundía con una longitud de un programa.
- Una cara suelta es `{"piece": "p2", "point": [x, y, z]}`.

No hay proyectos antiguos. Para probar que se leen se usa un `format.json` inventado, con una versión 2.

### Las órdenes

| Sobre | Nombres |
|---|---|
| El proyecto | `project.set`, `project.units`, `project.origin` |
| Los archivos | `file.bring`, `file.change`, `file.remove` |
| Las piezas | `piece.add`, `piece.set`, `piece.move`, `piece.remove` |
| Los materiales | `material.add`, `material.copy`, `material.set`, `material.remove` |
| Los avisos | `notice.accept`, `notice.restore` |

Crear, abrir y guardar son funciones: no se deshacen. Las órdenes de un programa llevan delante su nombre.

### La línea de órdenes

`ogr3d model` y un proyecto. Escribe la versión del formato, quién lo guardó, el origen, cuántas piezas, materiales y copias lleva, y una línea con la huella de cada programa. Si no lo puede leer, dice dónde y termina con error, como `ogr3d probe`. No mira si las copias están dañadas, y lo dice: lo hará cuando haya un cálculo que las use.

## Signos y unidades

De los [convenios](../../constitution/convenios.md): compresión positiva fuera (§1); ejes, buzamiento, dirección y origen (§2); y las unidades (§5), con las dos adiciones de arriba. Aquí no se cambia ningún signo: el archivo y la ventana usan el mismo.

## Validación numérica

| Qué | Referencia | Tolerancia |
|---|---|---|
| Unidades | 1 ft = 0,3048 m y 1 lbf = 4,4482216152605 N, exactos por definición, y las magnitudes que salen de ellos, con fracciones y sin redondeo | 10⁻¹² relativo |
| Origen | (680 123,456; 4 160 789,012) da (680 000; 4 160 000), a mano. Restarlo y sumarlo devuelve el punto | 10⁻⁶ m |
| SHA-256 | Los ejemplos publicados con la norma (NIST, FIPS 180-4) | Ninguna |
| La huella | Python contra Rust. Son dos programas escritos aparte, que comparten `format.json` | Ninguna |
| Guardar, deshacer y guion | El modelo de partida | Ninguna |

Que la huella sea la misma en los dos no prueba que esté bien hecha. Por eso hay otra prueba: cambiar uno a uno todos los datos de un modelo y ver que la huella cambia solo con los que cuentan.

## Tiempo máximo

| Qué | Como mucho | Cómo se mide |
|---|---|---|
| Abrir, con sus copias comprobadas | 1 s | Mediana de cinco, después de una que no cuenta |
| Guardar | 2 s | Igual |
| Traer un archivo de 64 MB | 0,5 s | Igual |
| Dar una orden, deshacer, rehacer | 50 ms | La peor de 200 |
| Comprobar entero | 100 ms | Mediana de 20 |
| `ogr3d model`, con lo que tarda en arrancar | 0,5 s | Mediana de cinco |

El terreno y la nube salen de una fórmula, en el momento, y no se guardan en el repositorio. Van con las pruebas de tiempo que ya hay, que corren solas y al final, y en GitHub se saltan y lo dicen.

## Pruebas

- **Motor**: leer los cuatro ejemplos; cada clase de dato, en su límite y pasado; la huella.
- **Los dos lectores con los mismos archivos malos**: unos treinta, pequeños, hechos en el momento. Cortados, con una errata, con un dato repetido, `1e999`, uno de más, un ZIP que quiere salir de su carpeta o que dice menos de lo que lleva. Los dos tienen que aceptar y rechazar lo mismo (RF-7, RF-11, RF-53).
- **Ida y vuelta**: los ejemplos, y 500 modelos hechos con órdenes al azar, siempre los mismos: guardar, abrir, deshacer hasta el principio, rehacer y repetir el guion.
- **Cada orden**, con su caso que no entra, y que entonces el modelo es el mismo de antes.
- **Guardar**: disco lleno y corte a medias, simulados; carpeta sin permiso; archivo cambiado por otro; ruta larga; nombres con tildes, con la ñ de un Mac y con signos que Windows no admite.
- **Un archivo de más de 4 GB**, con ceros y comprimido: no corre en cada pasada, sino una vez al validar, porque ocupa disco.
- **Dos programas inventados**, uno detrás de otro: cada uno conserva lo del otro, y su huella no se mueve (RF-8, RF-51, RF-59).
- **Avisos**: cada fila de la tabla, en los dos idiomas. Ninguno sin su español.
- **Reparto**: la pieza nueva en `pieces.toml`, lo prometido, y el núcleo cargado con Qt prohibido, que ya se miran.

## Bibliotecas nuevas

**De Python, ninguna que no esté ya.** OGR-Core pasa de ser solo de las pruebas a ir en el programa. Se queda en la v0.2.39, que es la que hay instalada aquí y en Slip3D, porque las unidades de la v0.2.42 son las mismas. De él se usan las unidades, que no cargan ninguna de sus bibliotecas. SciPy, Shapely, h5py y ReportLab tienen licencia BSD, y ezdxf, MIT. Mirado lo instalado al hacer la T1: dentro de Shapely va GEOS, que es LGPL-2.1, y entre las letras de ReportLab hay una GPL-2.0, que no se usa y que un instalador deja fuera.

**De Rust, tres, que baja al compilar.** Detrás vienen otras doce. Miradas el 2027-01-01:

| Qué | Versión | Licencia | Para qué | Trae |
|---|---|---|---|---|
| `serde_json` | 1.0.158 | MIT o Apache-2.0 | Leer el texto, con su opción de números exactos | `serde_core`, `itoa`, `memchr`, `zmij` |
| `sha2` | 0.11.3 | MIT o Apache-2.0 | La huella | `digest`, `block-buffer`, `crypto-common`, `hybrid-array`, `typenum`, `cfg-if` y `cpufeatures`. Sin su opción `oid`, que aquí no hace falta |
| `miniz_oxide` | 0.9.1 | MIT, Zlib o Apache-2.0 | Descomprimir `model.json`. Solo en la línea de órdenes | `adler2` |

Al hacer la T2 se vio que Rust baja también `serde` y `serde_derive`, de los mismos autores y con la misma licencia. `serde_json` las nombra solo para fijar su versión, y **no se compilan**.

Todas tienen la opción de la MIT, compatible con la AGPL, y se apuntan en [obras de otros](../../../THIRD_PARTY.md). Una prueba compara esa lista con lo que mete Rust.

**La orden para preparar el repositorio no cambia**, ni aquí ni en Slip3D. El juego `test` del núcleo se queda, vacío, porque la orden lo nombra. Lo que sí cambia es instalar los paquetes de una versión: hará falta tener git, porque OGR-Core se baja de su etiqueta. Hoy basta con internet. Las pruebas que instalan los paquetes en un Python vacío le ponen también OGR-Core, copiado del que ya hay, como hacen con NumPy.

## Cuándo se vuelve a pedir permiso

La aprobación del plan vale para bajar esas tres bibliotecas de Rust y para los cambios de la constitución de arriba. **No vale** para guardar cambios en git, subirlos, poner la etiqueta v0.1.2 ni publicar.

## Riesgos

- **Que Rust lea cada número igual que Python** depende de la opción de números exactos de `serde_json`. Comprobado en la T2: los 300 000 salen iguales, y sin esa opción fallan 81 686. La prueba se queda, por si una versión nueva de la biblioteca lo cambia.
- **Abrir tarda más cuanto más pesan las copias.** Con lo medido, un archivo de 4 GB serían unos 15 s. Es una cuenta, no una medida, y se mide al validar.
- **Un cierre brusco deja la carpeta de trabajo sin borrar**, con las copias dentro. Recuperar lo que no se guardó es de la 007, y ahí se decide qué se hace con ella.
- **En Windows, un antivirus o una carpeta sincronizada puede tener el archivo cogido** justo al guardar. Se intenta varias veces y, si no se puede, se dice. El anterior queda entero.
- **Si el equipo se apaga mientras se guarda**, el proyecto anterior queda entero, y a su lado, el que se estaba escribiendo, con su mismo nombre y acabado en `.tmp`. Se puede borrar.
- **Entre mirar si el archivo ha cambiado y cambiarlo pasa un instante.** Dos programas que guarden a la vez en ese momento no se enterarían.
- **Que dos programas no usen el mismo nombre de grupo depende de mirar una lista.** Si chocan, se ve al abrir, porque la descripción no coincide, y se dice.
- **El formato se prueba con programas inventados.** El primero de verdad es Slip3D, en su 002, y puede pedir una clase de dato que no está. Añadirla sube la versión del formato, y los proyectos guardados se siguen abriendo.

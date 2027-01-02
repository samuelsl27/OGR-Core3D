# El archivo de un proyecto

Para quien quiera leer un proyecto de estos programas sin ellos, o comprobar qué hay dentro. Es la versión 1 del formato, la misma para los cuatro.

Lo que puede llevar está descrito una sola vez, en [`format.json`](../engine/model/src/format.json), y de ahí lo leen el motor y el núcleo. Este documento lo explica, y una prueba falla si no dicen lo mismo.

## El ZIP

Un proyecto es un archivo ZIP, con la extensión de cada programa. Cualquier programa de ZIP lo abre. Dentro hay:

- `model.json`: el modelo, en texto.
- `files/`: una copia de cada archivo que se trajo.

Y nada más. Si hay otra cosa, el proyecto no se abre, y se dice cuál es. Tampoco se abre si algo va cifrado, comprimido de otra manera que la corriente (*deflate*) o repetido, si el ZIP lleva algo delante o detrás, o si el texto del modelo pasa de 256 MB.

El ZIP no lleva la hora a la que se guardó, y el texto se escribe siempre en el mismo orden. Dos proyectos iguales son el mismo archivo, byte a byte.

## El texto

- Es JSON en UTF-8. Cada dato va una sola vez.
- **Los números están siempre en las mismas unidades**: m, kN, kPa, s, t y kJ, y los ángulos en grados. La compresión es positiva.
- Un número se escribe con las cifras justas para que al leerlo sea el mismo. No valen el infinito ni `NaN`. Un entero llega como mucho a 2⁵³.
- **Lo que está vacío no se escribe.** Nunca va como un cero.
- Una pieza, un material o una copia se nombra por su identidad: `p2`, `m1`, `f1`.
- Un proyecto a medias también se guarda y se abre.

Un ejemplo entero, con números inventados:

```json
{
 "format": 1,
 "saved_by": {"program": "example_slope", "version": "0.1.0"},
 "units": {"length": "m", "force": "kN", "stress": "kPa", "time": "s", "mass": "t", "energy": "kJ", "angle": "deg"},
 "positive": "compression",
 "project": {
  "title": "Ladera norte",
  "author": "",
  "company": "",
  "comments": "",
  "seen_in": "metric_kpa",
  "origin": [680000.0, 4160000.0]
 },
 "last": {"piece": 2, "material": 1, "file": 1},
 "files": [
  {
   "id": "f1",
   "name": "ladera.xyz",
   "inside": "files/f1_ladera.xyz",
   "bytes": 8736,
   "sha256": "30c81892fabe8800532dd010894867e1feb8e123c2ef18d72b7bd6c72cfba1b5",
   "day": "2027-01-01",
   "unit": "m"
  }
 ],
 "materials": [
  {
   "id": "m1",
   "name": "Arcilla",
   "color": "#d4a373",
   "unit_weight": 19.0,
   "saturated_unit_weight": 20.5,
   "groups": {"example_strength": {"cohesion": 12.0, "friction_angle": 24.0}}
  }
 ],
 "pieces": [
  {"id": "p1", "name": "Terreno", "role": "terrain", "file": "f1"},
  {"id": "p2", "name": "Suelo", "role": "layer", "material": "m1"}
 ],
 "gone": [],
 "groups": {
  "example_strength": {
   "version": 1,
   "is": {
    "cohesion": {"kind": "number", "quantity": "pressure", "least": 0.0},
    "friction_angle": {"kind": "number", "quantity": "angle", "least": 0.0, "below": 90.0}
   }
  }
 },
 "programs": {
  "example_slope": {
   "version": 1,
   "groups": ["example_strength"],
   "is": {
    "supports": {
     "kind": "list",
     "of": {
      "kind": "record",
      "fields": {
       "name": {"kind": "text", "must": true, "counts": false},
       "where": {"kind": "faces", "must": true},
       "length": {"kind": "number", "quantity": "length", "above": 0.0, "must": true}
      }
     },
     "start": []
    }
   },
   "data": {
    "supports": [{"name": "Bulones", "where": {"pieces": ["p2"], "dip": [60.0, 90.0], "facing": "up"}, "length": 8.0}]
   }
  }
 },
 "accepted": [],
 "assumed": []
}
```

## Las partes

«Si falta» dice qué pasa si el dato no está en el archivo. «Huella», si cambia la [huella del modelo](#la-huella) cuando cambia el dato.

| Dato | Qué es | Si falta | Huella |
|---|---|---|---|
| `format` | Versión del formato. Hoy, la 1 | No se abre | No |
| `saved_by` | Qué programa lo guardó | No se abre | No |
| `units` | En qué unidades están todos los números. Son siempre las mismas: `m`, `kN`, `kPa`, `s`, `t`, `kJ` y `deg`, que son grados | No se abre | No |
| `positive` | Qué signo lleva la compresión. Siempre `compression`: la compresión es positiva | No se abre | No |
| `project` | Datos generales | No se abre | Sí |
| `last` | Último número dado a una pieza, un material y una copia | No se abre | No |
| `files` | Los archivos traídos | No se abre | Sí |
| `materials` | Los materiales | No se abre | Sí |
| `pieces` | Las piezas, en su orden. El orden cuenta | No se abre | Sí |
| `gone` | Lo que se ha quitado y todavía usa algo, con su último nombre | No se abre | No |
| `groups` | Qué es cada grupo de propiedades que aparece en los materiales | No se abre | No |
| `programs` | Lo que guarda cada programa | No se abre | Sí |
| `accepted` | Los avisos dados por vistos | No se abre | No |
| `assumed` | Lo que se puso al abrir un proyecto de una versión anterior, porque entonces no se guardaba | No se abre | No |

### `saved_by`

| Dato | Qué es | Si falta | Huella |
|---|---|---|---|
| `program` | Su nombre dentro de los proyectos, en minúsculas | No se abre | No |
| `version` | Su versión | No se abre | No |

### `project`

| Dato | Qué es | Si falta | Huella |
|---|---|---|---|
| `title` | Título | Queda vacío | No |
| `author` | Autor. Nunca se toma del ordenador | Queda vacío | No |
| `company` | Empresa | Queda vacío | No |
| `comments` | Comentarios. Puede tener varias líneas | Queda vacío | No |
| `seen_in` | En qué unidades se ve. Solo cambia la ventana, y no los números del archivo: `metric_mpa`, `metric_kpa`, `metric_tonnes`, `imperial_tons`, `imperial_ksf`, `imperial_psf` | `metric_kpa` | No |
| `origin` | Origen, `[x, y]`, en metros. Las coordenadas del archivo son las reales; el motor trabaja restándoselo | Queda vacío | Sí |

### `last`

Un número que se ha dado no se vuelve a dar, aunque lo suyo se quite.

| Dato | Qué es | Si falta | Huella |
|---|---|---|---|
| `piece` | De las piezas | No se abre | No |
| `material` | De los materiales | No se abre | No |
| `file` | De las copias | No se abre | No |

### `files`

Cada copia es un archivo que se trajo, tal como era.

| Dato | Qué es | Si falta | Huella |
|---|---|---|---|
| `id` | Su identidad: `f` y un número | No se abre | No |
| `name` | Cómo se llamaba | No se abre | No |
| `inside` | Dónde está dentro del ZIP: `files/`, su identidad, `_` y un nombre con solo letras sin tilde, cifras, puntos y guiones | No se abre | No |
| `bytes` | Cuánto ocupa | No se abre | No |
| `sha256` | Su SHA-256, en minúsculas | No se abre | Sí |
| `day` | Qué día se trajo | No se abre | No |
| `unit` | En qué unidad de longitud está: `m`, `cm`, `mm`, `km`, `ft`, `in` | No se abre | Sí |
| `from` | Esquina `[x, y]` de lo que abarca, con las menores coordenadas. En metros | Queda vacío | No |
| `to` | La otra esquina | Queda vacío | No |

### `materials`

| Dato | Qué es | Si falta | Huella |
|---|---|---|---|
| `id` | Su identidad: `m` y un número | No se abre | No |
| `name` | Su nombre | No se abre | No |
| `color` | Su color, como `#b5835a` | No se abre | No |
| `unit_weight` | Peso específico por encima del agua, en kN/m³ | Queda vacío | Sí |
| `saturated_unit_weight` | Peso específico por debajo del agua, en kN/m³ | Queda vacío | Sí |
| `groups` | Sus propiedades, por grupos. Cada grupo está una sola vez, aunque lo usen varios programas | Queda vacío | Sí |

### `pieces`

| Dato | Qué es | Si falta | Huella |
|---|---|---|---|
| `id` | Su identidad: `p` y un número | No se abre | No |
| `name` | Su nombre | No se abre | No |
| `role` | Qué es: `terrain`, `boundary`, `excavation`, `zone`, `cut`, `body`, `layer`, `water` | No se abre | Sí |
| `material` | Identidad de su material | Queda vacío | Sí |
| `file` | Identidad de la copia de la que sale su forma | Queda vacío | Sí |

### `gone`

| Dato | Qué es | Si falta | Huella |
|---|---|---|---|
| `id` | La identidad que tenía | No se abre | No |
| `name` | El último nombre que tuvo | No se abre | No |

### `groups`

Cada grupo va por su nombre, como `example_strength`. Los que ya están cogidos, en [grupos de propiedades](grupos-de-propiedades.md).

| Dato | Qué es | Si falta | Huella |
|---|---|---|---|
| `version` | En qué versión están las propiedades del grupo | No se abre | No |
| `is` | Qué es cada una, con las [clases de datos](#las-clases-de-datos) | No se abre | No |

### `programs`

Cada programa va por su nombre, como `example_slope`.

| Dato | Qué es | Si falta | Huella |
|---|---|---|---|
| `version` | En qué versión están sus datos | No se abre | No |
| `groups` | Los nombres de los grupos de propiedades que usa | No se abre | No |
| `is` | Qué es cada dato suyo | No se abre | No |
| `data` | Sus datos | No se abre | Sí |

### `accepted`

| Dato | Qué es | Si falta | Huella |
|---|---|---|---|
| `notice` | El nombre del aviso | No se abre | No |
| `about` | A qué se refería | No se abre | No |

### `accepted.about`

| Dato | Qué es | Si falta | Huella |
|---|---|---|---|
| `id` | La identidad de la pieza, el material o la copia, o el nombre de lo que sea | No se abre | No |
| `with` | Los valores que tenía el aviso. Si cambian, vuelve a salir | No se abre | No |

### `assumed`

| Dato | Qué es | Si falta | Huella |
|---|---|---|---|
| `format` | Versión del formato con la que se abrió | No se abre | No |
| `what` | Qué dato, como `pieces.hardness` | No se abre | No |
| `value` | Qué se puso | No se abre | No |

## Dónde están unas caras

Un apoyo o una carga se pone en unas caras, y se puede decir de dos maneras: con una regla o con una cara suelta. Si lleva `piece` o `point`, es una cara suelta.

La regla vale para todas las caras que la cumplen, también después de cambiar la forma de la pieza.

### `rule`

| Dato | Qué es | Si falta | Huella |
|---|---|---|---|
| `pieces` | Una pieza, o dos si son las caras que comparten | No se abre | Sí |
| `dip` | Buzamiento, del menor al mayor, en grados: de 0 a 90 | Queda vacío | Sí |
| `dip_direction` | Dirección de buzamiento, en grados: de 0 a 360. De 350 a 10 pasa por el norte | Queda vacío | Sí |
| `elevation` | Cota, de la menor a la mayor, en metros | Queda vacío | Sí |
| `facing` | Hacia dónde mira la cara: `up`, `down` | Queda vacío | Sí |

### `face`

| Dato | Qué es | Si falta | Huella |
|---|---|---|---|
| `piece` | De qué pieza es | No se abre | Sí |
| `point` | Un punto `[x, y, z]` de la cara, en coordenadas reales | No se abre | Sí |

## Los datos de cada programa

Cada programa dice, en `is`, qué es cada dato suyo, y lo mismo hace cada grupo de propiedades. Por eso se puede leer un proyecto entero, saber qué piezas usa cada dato y sacar la huella **sin tener el programa**. Lo de un programa que no está se conserva sin tocarlo, aunque otro guarde el proyecto.

### Las clases de datos

Una descripción dice su clase en `kind`, lo que pide cada una, y cuatro cosas más si no son las de partida:

- `must`: no puede faltar. De partida, `false`.
- `start`: qué vale mientras nadie lo dé. De partida, vacío.
- `counts`: si cuenta para la huella. De partida, `true`.
- `since`: desde qué versión está. De partida, la 1.

| Clase | Qué es | Qué más dice |
|---|---|---|
| `number` | Un número, con su [magnitud](#las-magnitudes) | `quantity`, `least`, `most`, `above`, `below` |
| `whole` | Un número entero | `least`, `most` |
| `yes_no` | `true` o `false` | Nada |
| `text` | Un texto | `lines` |
| `choice` | Una de varias opciones | `options` |
| `color` | Un color, como `#b5835a` | Nada |
| `day` | Un día, como `2027-01-01` | Nada |
| `point` | Un punto: una lista con sus coordenadas, en metros | `axes` |
| `range` | Un tramo: una lista con el primer valor y el último | `quantity`, `least`, `most`, `round` |
| `piece` | La identidad de una pieza | Nada |
| `material` | La identidad de un material | Nada |
| `file` | La identidad de una copia | Nada |
| `faces` | [Dónde están unas caras](#dónde-están-unas-caras) | Nada |
| `list` | Una lista de cosas de la misma clase | `of`, `least`, `most` |
| `record` | Varios datos, cada uno con su nombre | `fields` |
| `identity` | Una letra y un número | `letter` |
| `fixed` | Un valor que es siempre el mismo | `value` |
| `sha256` | 64 cifras y letras, de la `0` a la `f` | Nada |
| `map` | Varias cosas de la misma clase, cada una con su nombre | `of` |
| `groups` | Los grupos de un material | Nada |
| `is` | Qué es cada dato: lo que explica esta tabla | Nada |
| `data` | Los datos de un programa | Nada |

Las siete últimas son solo de la parte común, y un programa no puede usarlas. `least` y `most` son el menor y el mayor que valen; `above` y `below`, los que ya no. En una lista, `least` y `most` dicen cuántas cosas puede haber. `round`, en un tramo, que puede dar la vuelta por el cero. `lines`, en un texto, que puede tener varias líneas: `many`.

### Las magnitudes

| Magnitud | Unidad |
|---|---|
| `dimensionless` | Ninguna |
| `angle` | ° |
| `length` | m |
| `small_length` | m |
| `very_small_length` | m |
| `one_over_length` | 1/m |
| `area` | m² |
| `very_small_area` | m² |
| `volume` | m³ |
| `time` | s |
| `velocity` | m/s |
| `flux` | m/s |
| `flow_rate` | m³/s |
| `mass` | t |
| `energy` | kJ |
| `force` | kN |
| `unit_weight` | kN/m³ |
| `pressure` | kPa |
| `bond_strength` | kN/m |
| `stiffness` | kN/m |
| `joint_stiffness` | kPa/m |
| `moment` | kNm |
| `hoop_moment` | kNm/m |

## Al abrirlo

| Qué pasa | Qué se hace |
|---|---|
| No es un proyecto, está cortado, mal escrito o es de una versión posterior | No se abre, y se dice por qué y dónde |
| Lleva un dato que no se conoce, falta uno que no puede faltar o uno es de otra clase | No se abre, y se dice cuál |
| Un valor se sale de sus límites, o algo nombra una pieza que ya no está | Se abre, se dice y no se calcula hasta arreglarlo |
| Una copia está dañada, o falta | Lo mismo |
| El valor es de otro programa, o de un grupo que no se conoce | Se abre y se avisa, sin impedir el cálculo |
| Es de una versión anterior y le falta un dato que entonces no había | Se pone el de partida, se dice y queda apuntado en `assumed` |

Con `ogr3d model` y un proyecto se ve qué lleva, sin Python, y la huella para cada programa que guarde algo en él. De los que aún no guardan nada no la da: el archivo no dice qué grupos usan. Esa orden no mira si las copias están dañadas ni si dos cosas se llaman igual, y lo dice.

## La huella

La huella es un texto de 64 letras y cifras. Cambia si cambia algo que llega al cálculo de un programa, y con nada más. Con ella se sabe si un resultado es del modelo tal como está. Cada programa tiene la suya en el mismo proyecto.

Es el SHA-256 de lo que cuenta, puesto en bytes uno detrás de otro. Cada cosa empieza por una letra:

| Letra | Qué es | Qué sigue |
|---|---|---|
| `n` | Un número | Sus ocho bytes, como los guarda el ordenador (IEEE 754) |
| `w` | Un entero | Ocho bytes |
| `y`, `x` | Sí, no | Nada |
| `t` | Un texto, una opción, un color, un día o un SHA-256 | Cuántos bytes tiene, y el texto en UTF-8 |
| `l` | Una lista, un punto o un tramo | Cuántos hay, y cada uno |
| `r` | Varios datos con su nombre | Cuántos hay, y de cada uno, por orden de nombre: cuántos bytes tiene el nombre, el nombre y el dato |
| `p` | Una pieza | Su puesto en la lista de piezas, desde el 1 |
| `-` | Algo que se nombra y ya no está | Nada |

Cada «cuántos» ocupa ocho bytes. En todos los números va primero el byte de menos valor.

Se empieza por un `r` con `pieces`, `programs` y `project`. Y además:

- **No entra** lo que no cuenta, lo que está vacío ni lo que vale lo mismo que de partida.
- De `programs` entra solo el programa del que se saca la huella, y de él, sus datos.
- Un material y una copia entran donde se nombran, por lo que llevan. Uno que no usa nadie no cuenta.
- De los grupos de un material entran solo los que usa ese programa y llevan algo.

La del ejemplo de arriba, para `example_slope`, sale de esto. Cada línea es una letra y lo que le sigue, con su nombre delante si lo tiene:

```text
r 3
  "pieces" l 2
    r 2
      "file" r 2
        "sha256" t "30c81892fabe8800532dd010894867e1feb8e123c2ef18d72b7bd6c72cfba1b5"
        "unit" t "m"
      "role" t "terrain"
    r 2
      "material" r 3
        "groups" r 1
          "example_strength" r 2
            "cohesion" n 12.0
            "friction_angle" n 24.0
        "saturated_unit_weight" n 20.5
        "unit_weight" n 19.0
      "role" t "layer"
  "programs" r 1
    "data" r 1
      "supports" l 1
        r 2
          "length" n 8.0
          "where" r 3
            "dip" l 2
              n 60.0
              n 90.0
            "facing" t "up"
            "pieces" l 1
              p 2
  "project" r 1
    "origin" l 2
      n 680000.0
      n 4160000.0
```

Son 722 bytes, y su huella es `980a10157ae3c7cf5b9c153da1823b0781115c46e81414739b329fb8905ed354`.

El núcleo y el motor la sacan cada uno por su cuenta, y las pruebas comprueban que dan la misma.

## Si se cambia el formato

- Un dato nuevo dice en `since` desde qué versión está, y en `start`, qué vale si falta. Con eso, los dos lectores abren los proyectos anteriores.
- **El valor de partida de un dato que cuenta para la huella no se cambia nunca, ni su nombre, ni su sitio.** Cambiaría la huella de modelos que no han cambiado, o daría la misma a dos distintos. Si hace falta otro, es un dato nuevo.
- Lo mismo vale para los datos de un programa y los de un grupo.

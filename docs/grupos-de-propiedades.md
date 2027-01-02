# Los nombres de los grupos de propiedades

Un grupo son las propiedades de un material sobre un mismo asunto, como la resistencia. Cada material lo guarda una sola vez, y el mismo valor vale para todos los programas que lo usan. El proyecto no dice de qué programa es un grupo.

Por eso **dos programas no pueden usar el mismo nombre para cosas distintas**. Aquí se apuntan los que ya están cogidos. El que necesite uno:

1. Mira si ya está. Si está y es lo mismo, usa ese, con la misma descripción.
2. Si no está, lo apunta aquí antes de usarlo, con sus propiedades, sus unidades y sus límites.
3. Si cambia lo que lleva, sube su versión y dice cómo se pasa de la anterior.

El nombre va en inglés, en minúsculas, y dice de qué trata, no de qué programa es: `strength`, y no el nombre del programa. No puede ser `add`, `copy`, `set` ni `remove`, que son órdenes de un material. Una propiedad empieza siempre vacía, y no nombra piezas ni materiales.

Cómo se describe un grupo está en [el archivo de un proyecto](formato-del-proyecto.md#las-clases-de-datos).

## Los de los programas

Todavía ninguno. Los primeros llegan con las propiedades de resistencia, en la especificación 005.

## Los de los ejemplos

Son inventados, y solo sirven para probar. Empiezan por `example_`, y un programa de verdad no usa ese principio.

### `example_strength`

Lo usan los ejemplos de estabilidad y de tensión y deformación.

| Propiedad | Unidad | Límites |
|---|---|---|
| `cohesion` | kPa | 0 o más |
| `friction_angle` | ° | 0 o más, y menos de 90 |

### `example_bounce`

Lo usa el ejemplo de caída de rocas.

| Propiedad | Unidad | Límites |
|---|---|---|
| `normal_restitution` | Ninguna | De 0 a 1 |
| `tangential_restitution` | Ninguna | De 0 a 1 |

### `example_flow`

Lo usa el ejemplo del alcance de una masa.

| Propiedad | Unidad | Límites |
|---|---|---|
| `basal_friction_angle` | ° | 0 o más, y menos de 90 |
| `pore_pressure_ratio` | Ninguna | De 0 a 1 |

### `example_stiffness`

Lo usa el ejemplo de tensión y deformación.

| Propiedad | Unidad | Límites |
|---|---|---|
| `young_modulus` | kPa | Más de 0 |
| `poisson_ratio` | Ninguna | Más de −1, y menos de 0,5 |

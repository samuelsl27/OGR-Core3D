# ADR-0001. Cinco repositorios, y un lenguaje por capa

**Estado**: aprobado por la propietaria el 2026-12-30.

## Qué había que decidir

Hacen falta cuatro programas 3D que comparten mucho al principio: en la primera fase, las funciones que usa más de un programa son 58 de 72 en Slip3D, 36 de 47 en MoveBlock, 33 de 38 en Move y 61 de 84 en FEM3D. En 2D es al revés: el programa manda y lo común acompaña.

Había que decidir dónde vive lo común, y en qué lenguaje va cada capa.

## Lo que se decide

1. **Un repositorio con lo común y uno por programa: cinco.** Nacen en privado. Un programa se abre cuando sirva, y el común, con el primero. **Cambiado el mismo día**: el común y Slip3D se abren con el esqueleto, para poder probarlos en las máquinas de GitHub. Los demás siguen la regla.
2. **Cuatro programas que se instalan por separado**, con la misma ventana y el mismo tipo de archivo por dentro.
3. **Todo el cálculo en Rust**, desde el primer día.
4. **La ventana y los archivos en Python**, con Qt 6.
5. **Se empieza por OGR Slip3D**, porque OGR Slip2D es el más avanzado de los programas 2D y le sirve de guía. El orden de los demás es una propuesta.
6. **Las pruebas en GitHub, con una sola versión de Python**: Windows y Linux en cada cambio, y Mac solo al sacar una versión.

## Por qué cinco

**Quien quiera cambiar algo de un programa no tiene por qué bajarse los cuatro.** Es la razón de la propietaria. Además, cada programa tiene su página, sus incidencias, sus versiones y su momento de hacerse público, y es como trabaja ya el resto de la suite.

## Lo que se descartó

### Otros repartos

| Reparto | A favor | Por qué no |
|---|---|---|
| **Uno solo, con los cuatro dentro** | Cada cambio común se hace una vez y en un sitio. Es lo que recomendaba el estudio previo | Obliga a bajarse los cuatro para tocar uno, y a publicarlos a la vez |
| Siete: motor, núcleo e interfaz por separado, y uno por programa | El más ordenado sobre el papel | Cada cambio común pide hasta tres etiquetas y cuatro subidas |
| Ampliar OGR-Core y OGR-GUI con lo 3D | Nada nuevo que mantener | Cada cambio 3D esperaría a las pruebas de los programas 2D: unos 6800 s sumados. El 2D cargaría con bibliotecas que no usa |
| Una sola aplicación con cuatro módulos | Una ventana menos | Quien quiere caída de rocas instalaría un mallador. Los cuatro tendrían que estar terminados a la vez |

### Otros lenguajes

| Opción | Por qué no |
|---|---|
| Todo en Python, con NumPy | En FEM2D, una ley de resistencia en Rust va 9,6 veces más rápida, y la llamada completa, 16 ([ADR-0001 de OGR FEM2D](https://github.com/samuelsl27/OGR-FEM2D/blob/fea2c017b58e08c104125bb1ca296a0c92ef2082/docs/decisiones/ADR-0001-lenguaje-motor.md)) |
| Todo en Rust, también la ventana | Una ventana como la de QGIS se hace con Qt Widgets. Las dos uniones mantenidas entre Rust y Qt, `cxx-qt` 0.10.0 y Qt Bridge 0.4.1, solo cubren QML. Habría que perder el aspecto de la suite, o mantener una unión propia |
| C++ para el motor | Nada que no dé Rust, y sin su control de memoria. Lo que haga falta en C++ es de otros y va detrás de una puerta |

Pasar la ventana a Rust se notaría poco. Lo que hace lenta una ventana es que Python recorra muchos datos, y aquí no los recorre. Girar un modelo de 10 millones de triángulos cuesta 4 ms por imagen, y lo hace la tarjeta gráfica.

## Lo que esta decisión hace peor

Separar lo común cuesta, y en 2D está medido (2026-12-30):

| Medida | Valor |
|---|---|
| Subidas de versión de lo común en los programas, desde octubre | 93 |
| De la etiqueta a que un programa la use, mediana según la pareja | De 5 a 29 horas |
| Versiones que siguió OGR Slip2D con una copia del núcleo aceptada «de momento» | 101 |
| Versiones que va hoy OGR FEM2D por detrás de OGR-GUI | 11 |

Empezar por un solo programa abarata justo eso: mientras solo exista Slip3D, cada cambio del común se sube una vez y no cuatro.

| Inconveniente | Qué se hace |
|---|---|
| Una etiqueta y una subida por cada cambio del común | Se trabaja en los dos a la vez, con el común enlazado desde su carpeta. Solo se etiqueta al terminar una mejora |
| El común podría esperar a las pruebas de los demás | No espera: se etiqueta con las suyas. Cada programa sube cuando le conviene |
| Un programa se queda atrás | Un aviso en sus pruebas a partir de tres versiones |
| Una copia «de momento» | No se copia. Lo que usa un solo programa nace en el suyo, y sube cuando otro lo pide |
| Quien cambie un programa necesita el común compilado | Cada versión publica sus paquetes compilados |
| El primer programa público necesita que el común también lo sea | Se abren los dos a la vez |
| En privado, las máquinas de GitHub de un programa no pueden leer el común | Se abre el común antes que los programas |
| Dos lenguajes, y dos motores compilados que juntar en cada programa | Entre ellos pasan tablas de números y el modelo escrito. **Comprobado**: [funciona](#lo-que-ha-salido-de-la-especificación-001) |

## Lo que ha salido de la especificación 001

Este documento daba por buenas tres cosas que nadie había probado. Se probaron con OGR Slip3D y la etiqueta v0.1.0, el 2026-12-31, en Windows 11, en Ubuntu 22.04 y en Mac. **Las tres salen bien, y la decisión no cambia.**

| Pregunta | Qué ha salido |
|---|---|
| ¿Puede el motor de un programa compilarse aparte, con piezas de aquí, y convivir con el motor común? | **Sí.** Los dos dan lo mismo, dígito a dígito, también usados a la vez |
| ¿Basta una etiqueta para la parte de Rust y la de Python? | **Sí.** Cada una la pide por su lado, y las dos reciben el mismo commit |
| ¿Pueden las máquinas de GitHub de un programa leer este repositorio? | **Sí, porque es público.** En privado haría falta una llave |

**Lo que cuesta llevar piezas repetidas.** El motor común ocupa 262 kB en Windows y 422 kB en Linux. El de Slip3D, 250 kB en Windows. Todavía no lleva nada suyo, así que esos 250 kB son lo que se repite. Crecerá con cada pieza de aquí que use un programa: se vuelve a medir cuando Slip3D tenga su primer método.

## Cómo se deshace

Mientras las capas se respeten, una pieza se puede cambiar de repositorio con su historial. Juntar repositorios que ya han divergido es lo que en 2D costó: por eso no se copia nada.

## Cuándo se vuelve a mirar

- **La ventana en Rust**: en el primer trimestre de 2027, y después una vez al año. Se cambia si aparece una unión con Qt Widgets **que alguien mantenga**. Se podría pasar por partes, porque la ventana no lleva cálculo.
- **Cómo se junta lo compilado**: mirado al terminar la especificación 001, y [no cambia](#lo-que-ha-salido-de-la-especificación-001). Otra vez, si lo que se repite llega a notarse en el instalador.
- **El orden de MoveBlock, Move y FEM3D**: cuando Slip3D tenga su primera entrega.

# Misión

> Aprobado por la propietaria el 2026-12-30.

Lo que comparten los programas 3D de OpenGeoRock: el terreno, los archivos, los resultados y la ventana. **No es un programa.** Se usa desde cuatro que sí lo son, cada uno en su repositorio:

| Programa | Qué contesta | Orden |
|---|---|:-:|
| **OGR Slip3D** | ¿Cuánta seguridad tiene un talud, y por dónde rompe? | 1 |
| **OGR MoveBlock** | ¿Hasta dónde llega una roca que cae, con cuánta energía y a qué altura? | 2, propuesto |
| **OGR Move** | Si se mueve, ¿hasta dónde llega y con qué fuerza? | 3, propuesto |
| **OGR FEM3D** | ¿Cuánto se mueve el terreno, y aguanta? | 4, propuesto |

Son para quien proyecta y revisa taludes, excavaciones y cimentaciones: libres, rápidos, comprobables y con una ventana que se aprende una vez y sirve para los cuatro. Cada uno sirve por sí solo y no necesita que los otros estén instalados. Se pasan archivos.

## Qué va aquí y qué no

| Aquí | En cada programa |
|---|---|
| La lista de piezas del terreno, y qué hay en cada punto | Su método de cálculo |
| Leyes de resistencia, malla, sistemas de ecuaciones y filtración, que usan dos o más | Las leyes que solo usa él |
| El archivo del modelo, las órdenes, deshacer, importar y exportar, el informe | Lo que añade a ese archivo y las órdenes propias |
| La ventana, la vista 3D y las tablas comunes | Sus diálogos y sus vistas de resultados |
| Los convenios y la guía de interfaz | Su instalador |

**Lo que usa un solo programa nace en el suyo**, y sube aquí cuando otro lo pide.

## Lo que se busca en los cuatro

1. **Construir el modelo sin pelearse con él.** El terreno es una lista de piezas con prioridad que el programa monta y rehace solo. Cambiar un sondeo no obliga a empezar de nuevo.
2. **Rapidez y fluidez desde el primer día**, no como mejora posterior. Cada cálculo tiene un tiempo máximo escrito.
3. **Resultados que se pueden comprobar**: contra soluciones publicadas, y entre métodos distintos.
4. **Decir lo que hay detrás de cada número**: con qué hipótesis se calculó, qué avisos dio y si el modelo ha cambiado después.
5. **La misma ventana**, con la estética de la suite.
6. **Que se pueda automatizar.** Todo lo que se hace en la ventana se puede escribir en un guion, y el motor calcula también sin ventana.
7. **Que cambiar un programa no obligue a bajarse los demás.** Con el común ya compilado, para tocar una ventana basta con Python.

## Lo que no se busca

- **Rehacer lo que ya hay en 2D.** Se importa, se contrasta contra ello o se toma como punto de partida.
- **Un solo programa grande con cuatro módulos.** Quien quiere caída de rocas no tiene por qué instalar un mallador.
- **Hundimiento por bloques en minería.** Es otro problema y otro programa.
- **Transporte de aire, solutos o gases** en el terreno.
- **Mallas de hexaedros.** No hay un mallado automático fiable para un terreno cualquiera: solo tetraedros.
- **Leer archivos propios de programas comerciales**, o un lenguaje propio dentro del cálculo. Para automatizar está Python.
- **Realidad aumentada o servicios en la nube.**

**Aplazado, no descartado**: bloques deformables que se mueven y giran.

Estas exclusiones las aprobó la propietaria el 2026-12-27, salvo las dos primeras. La de los cuatro programas es del 2026-12-30 ([ADR-0001](../../docs/decisiones/ADR-0001-cinco-repositorios-y-un-lenguaje-por-capa.md)). La de no rehacer lo que hay en 2D es una propuesta.

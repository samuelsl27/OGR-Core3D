# Hoja de ruta del común

> Aprobado por la propietaria el 2026-12-30. El reparto en especificaciones se afina al escribir cada una.

Primero, lo que necesita la primera entrega de **OGR Slip3D**. Después se propone MoveBlock, Move y FEM3D, con los ensayos difíciles de FEM3D en marcha desde el principio. El orden de esos tres se vuelve a mirar cuando Slip3D tenga su primera entrega.

Los códigos (`GEO-09`, `RES-01`…) son los de las funciones que se quieren tener. Cada especificación los explica con palabras.

## En curso

Una fila por sesión, **antes de empezar**. Quien toque el formato del modelo, la lista de órdenes, la lista de lo prometido o una puerta entre piezas lo dice aquí, y hasta que termine nadie más lo toca.

| Qué | Pieza | ¿Toca algo de todos? | Desde |
|---|---|---|---|
| [002, formato del modelo y lista de órdenes](../features/002-formato-del-modelo/spec.md): especificación, plan y tareas aprobados. Hechos los diez bloques, menos pasar las pruebas en Linux (T54) y la validación final (T55) | `core`, `engine/model` | **Sí**: el formato del modelo y la lista de órdenes | 2027-01-01 |

**Queda una medida de la 001**, que no frena nada: cuánto tarda en abrirse la ventana la primera vez tras encender el equipo de referencia. Se mide antes de abrir OGR Slip3D ese día.

## 1. Para la primera entrega de OGR Slip3D

**Qué se podrá hacer con Slip3D.** Abrir un terreno y unos sondeos, montar los estratos con la lista de piezas, poner un nivel de agua, buscar la superficie más desfavorable con Bishop y Spencer, y ver las columnas y el factor de seguridad.

Esto es lo que pone el común. Lo que pone Slip3D está en su hoja de ruta.

| N.º | Especificación | Funciones | Necesita | Estado |
|---|---|---|---|---|
| **001** | **Esqueleto.** Motor, núcleo e interfaz vacíos, la lista de lo prometido y la línea de órdenes. Pruebas de las capas, de nombres prohibidos y de licencia. Lanzador y máquinas de GitHub. **Se hace a la vez que la 001 de Slip3D**, que arranca usándolo: ahí se comprueba cómo se junta lo compilado de los dos, en Windows y Linux | — | — | **Hecha** el 2026-12-31: [especificación](../completed/001-esqueleto/spec.md) y [validación](../completed/001-esqueleto/validacion.md) |
| **002** | **Formato del modelo y lista de órdenes**, con materiales, unidades y avisos, y un ejemplo de cada tipo de cálculo | INT-01, INT-02, INT-03, INT-06, INT-16, AUT-01, AUT-02, GEO-21, MAT-01, MAT-02 | 001 | [Especificación](../features/002-formato-del-modelo/spec.md) aprobada el 2027-01-01, con su clarificación. Aprobados también el [plan](../features/002-formato-del-modelo/plan.md) y las [tareas](../features/002-formato-del-modelo/tasks.md). En curso |
| **003** | **Superficies**: leer un terreno, triangular, simplificar, reparar y qué cota hay aquí | GEO-09, GEO-10, GEO-12, IOX-01, IOX-03 | 001 · *002* | Sin empezar |
| **004** | **Lista de piezas**: estratos desde sondeos, límite, prioridad, nivel de agua, y **qué hay en cada columna** | GEO-01, GEO-02, GEO-07, GEO-14, GEO-15, AGU-01 | 002, 003 | Sin empezar |
| **005** | **Resistencia de Mohr-Coulomb**, con su versión de comprobación en Python | MAT-05 | 001 | Sin empezar |
| **006** | **Vista 3D y corte**, partiendo de la de los programas de bloques, con el reloj previsto | INT-05, INT-08, INT-12, INT-14, RES-01, RES-02 | 001 · *003* | Sin empezar |
| **007** | **Ventana común**: pestañas, árbol, selección, buscador, temas y tablas que se copian | INT-04, INT-07, INT-10, INT-11, RES-24 | 002, 006 | Sin empezar |
| **008** | **Archivo de resultados** | IOX-09 | 001 · *002* | Sin empezar |

En «Necesita», lo normal es una dependencia dura: sin ella no se empieza. En *cursiva*, una blanda: se puede empezar, y hay que ajustarlo después.

**El prototipo de la lista de piezas ya está hecho** (2026-12-30), fuera de este repositorio, y no frena nada. Era una prueba sin cálculo, para saber si quien no ha diseñado la lista entiende que su orden decide el terreno. Lo probaron dos agentes de IA, que cumplieron lo que se pedía; **no lo ha probado ninguna persona**. Se recomienda que lo haga una, durante una hora, antes de aprobar la 004. Las cinco preguntas que la frenaban [están contestadas](#4-preguntas-abiertas-que-frenan-algo).

**Lo que hace el reloj aquí**: la vista enseña «el instante *t*» desde el principio. Slip3D casi no lo usa, pero MoveBlock y Move viven de él, y añadirlo después obliga a rehacer la escena.

### Después, para completar la primera fase de Slip3D

| Asunto | Funciones |
|---|---|
| Más leyes de resistencia: Hoek-Brown, sin drenaje, con la profundidad, no lineales y con succión | MAT-07, MAT-08, MAT-23, MAT-25, MAT-31 |
| Más agua: ru, presiones en puntos y agua embalsada | AGU-02, AGU-03, AGU-04 |
| Cargas y sismo | CAR-02, CAR-03, CAR-05 |
| Más geometría: asistente de taludes, dibujar en 3D, formas, extrusiones, limpieza, secciones hacia el 2D y zonas que cambian un material | GEO-03, GEO-04, GEO-05, GEO-06, GEO-13, GEO-16, GEO-23, INT-13 |
| Traer datos: modelos 2D de la suite, propiedades y ajustes de ensayos | IOX-05, IOX-06, MAT-38 |
| Lotes | AUT-04 |

En total, la primera fase de Slip3D son 72 funciones: 57 aquí (34 para la primera entrega y 23 después) y 15 en su repositorio.

## 2. En paralelo: los ensayos de FEM3D

Lo que no se sabe todavía está aquí, y por eso no se deja para el final. No son especificaciones. Cada uno termina en un documento con lo medido, y su código no entra en el motor. Esta lista pasa al repositorio de FEM3D cuando exista.

| Orden | Ensayo | Qué decide | Qué hay que instalar |
|---|---|---|---|
| 1 | **Qué tetraedro**, en zapata circular y cuadrada con solución conocida | El motor entero. El normal de 10 nudos se bloquea en rotura sin rozamiento | Nada |
| 2 | **Contacto de espesor nulo con seis parejas de nudos** | Cómo se une el suelo con la estructura | Nada |
| 3 | **Limpiar los triángulos finísimos** donde se cruzan dos superficies | Si se puede mallar un modelo real | geogram y Gmsh |
| 4 | **Cuánto gana el cálculo explícito con 16 hilos** | Si compensa la segunda manera de resolver | Paquetes de Rust |
| 5 | **Si el método iterativo converge** con lo nuestro | Pasar de 250 000 a un millón de elementos | PyAMG |

Los tres últimos esperan la pregunta D.

**Aparte, el mallador propio en Rust**, para la pieza `mesh`. No frena a nadie: mientras tanto se usa Gmsh ([tecnología, §6](tech-stack.md#6-licencias-de-lo-que-se-usa)), y la primera entrega de Slip3D no usa mallas. El estudio está hecho, y la propietaria decidió el orden el 2026-12-30: **primero por capas**, que sirve para el terreno en capas, y **al final el general**, el de los túneles y los cuerpos cerrados.

Estas son las especificaciones que pide, en orden. Su número se les da al empezarlas. Las cinco primeras hacen falta también con Gmsh, y ninguna va antes de la primera entrega de Slip3D.

| Orden | Especificación | Necesita |
|---|---|---|
| 1 | **La puerta del mallador**: qué entra, qué sale y qué errores da, con su sitio. Detrás, Gmsh | 001, 004 |
| 2 | **Medir una malla**: volumen, contactos, ángulos menor y mayor, vecinos y huella | La 1 |
| 3 | **Limpiar el contorno**: espesor y ángulo mínimos, y aviso de lo que se mueve o se quita | La 2. Para cuerpos y superficies que se cruzan, el ensayo 3 |
| 4 | **Nudos medios**, en mitad de la arista | La 2 y el ensayo 1 |
| 5 | **Juntas desdobladas** | La 2 y el ensayo 2 |
| 6 | **Triángulos en planta** con líneas obligadas, en Rust | La 1 |
| 7 | **Mallador por capas**: capas que se acuñan, y excavaciones y pilotes de pared vertical | La 3 y la 6 |
| 8 | **Mejora de la calidad**, también metiendo nudos nuevos. Vale también para las mallas de Gmsh | La 2 |
| 9 | **Saltos y cruces**: capas que acaban en seco, fallas y taludes de excavación | La 7 |
| 10 | **Mallador general** con contorno obligado, para túneles y cuerpos cerrados | La 3 y la 8 |

La filtración de Slip3D, en su segunda fase, necesita las tres primeras.

## 3. Los demás programas

Cada uno tendrá su repositorio y su hoja de ruta cuando le toque.

| | Primera entrega | Con qué se da por buena |
|---|---|---|
| **OGR MoveBlock** | Abrir un terreno, pintar zonas de material, soltar rocas desde un punto o una línea, calcularlas como masa puntual, ver trayectorias, energía y rebote en el mapa, poner una pantalla, guardar y sacar tablas | Caída libre, tiro, deslizamiento y rebote sobre un plano, contra su solución escrita |
| **OGR Move** | Tomar la masa rota de Slip3D, o dibujarla, dejarla correr y ver calado, velocidad y alcance | Rotura de presa y masa granular sobre un plano, con solución publicada |
| **OGR FEM3D** | El mismo modelo de Slip3D, con malla, fases, Mohr-Coulomb y reducción de resistencia | Cavidad circular, zapata y talud publicados. Un caso plano tiene que dar lo mismo que OGR FEM2D |

### Cuántas funciones pide cada uno

| | Fase 1 | Fase 2 | Fase 3 | Nuevas en la fase 1, en este orden |
|---|---:|---:|---:|---:|
| OGR Slip3D | 72 | 40 | 25 | 72 |
| OGR MoveBlock | 47 | 15 | 5 | 18 |
| OGR Move | 38 | 28 | 3 | 9 |
| OGR FEM3D | 84 | 52 | 44 | 30 |

Las tres primeras columnas no se suman: muchas funciones las comparten varios programas.

## 4. Preguntas abiertas que frenan algo

Contestadas el 2026-12-30: la **A**, sobre [tecnología](tech-stack.md#1-lo-decidido); la **G**, sobre la lista de piezas; y la **H**, sobre el mallador. El 2027-01-01, la **B** y la **C**, sobre lo que guarda el proyecto. Las letras no se reutilizan.

Lo que dicen la B y la C, para la 002:

- **Los apoyos, las cargas y el sostenimiento se guardan como una regla** («toda la cara de la excavación») y no como una lista de caras. Al mover un sondeo se vuelven a aplicar solos.
- **El proyecto guarda dentro una copia de cada terreno o plano que se importe.** Así se abre siempre, aunque falte el original. A cambio, pesa más.

Lo que dice la G, para la 004: un cuerpo puede asomar por encima del terreno si se le marca; las zonas y las fallas van por encima de los cuerpos; las capas se alargan solas hasta el límite, y las fallas solo si se pide; si la boca de un sondeo no coincide con el terreno, vale la cota de la tabla, y se avisa; y ocultar una pieza solo la oculta.

Lo que dice la H, para la pieza `mesh`:

- **Las piezas que también necesita Gmsh van antes**, en el orden de la [tabla del mallador](#2-en-paralelo-los-ensayos-de-fem3d).
- **Vale la prueba de paso** para decidir cuándo se deja Gmsh en cada clase de modelo. Son once casillas frente a él, con el mismo contorno. En los casos fijos se pasan todas. En cien al azar, las que no admiten excepción se pasan en todos, y las que comparan, en 95. Además, tres mil al azar del propio solo.
- **Una capa deja de seguirse donde es más fina que una décima parte del elemento de ese sitio**, y siempre se avisa. **Si es más débil que alguna de sus vecinas, no se quita sola**: el programa para y pregunta. En un talud con solución exacta, quitarla daba unas dos veces y media la resistencia real. En la filtración, igual con una capa mucho más o menos permeable que las de al lado.

| | Pregunta | Recomendación | Qué frena |
|---|---|---|---|
| **D** | ¿Se pueden instalar, en una carpeta aparte que luego se borra, los paquetes de los ensayos? | Sí | Los ensayos 3, 4 y 5 |
| **E** | ¿Sigue la malla el límite de cada estrato, de fábrica? | Sí: si no lo sigue y el terreno rompe por ahí, da un 20 % más de seguridad de la que hay | `mesh` y FEM3D |
| **F** | ¿Hay un Mac para probar la ventana? | Antes de publicar para Mac | La primera versión para Mac |

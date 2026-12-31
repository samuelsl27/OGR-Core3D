# Especificación 001. Esqueleto

> Estado: aprobada por la propietaria el 2026-12-30, con la clarificación y los tres cambios que pidió el [plan](plan.md#lo-que-hay-que-cambiar-en-la-especificación). **Hecha el 2026-12-31**: [validación](validacion.md)

## Dependencias

Se comprueban antes de empezar cada fase. Si una **dura** no está hecha, no se empieza y se avisa. Una **blanda** no bloquea.

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| Interfaz común de la suite | OGR-GUI | **dura** | Hay una etiqueta publicada que se puede fijar |
| Lanzador de pruebas de la suite | OGR-Core | **dura** | Hay una etiqueta publicada que se puede fijar |
| 001 Esqueleto de Slip3D | su repositorio | blanda para empezar, **dura para cerrar** | Slip3D fija la primera etiqueta de este repositorio y sus pruebas pasan con ella. No hace falta que esté cerrada |
| Las pruebas en las máquinas de GitHub | este repositorio, ya público | **dura para cerrar** | Un trabajo de `tests` llega a ejecutar un paso |

La necesitan: 002, 003, 005, 006 y 008 de este repositorio, y la 001 de Slip3D.

**Orden de cierre**: el común pone su primera etiqueta; Slip3D la fija y pasa sus pruebas con ella; se cierra la 001 del común, y después la de Slip3D.

Última reevaluación: 2026-12-30, contra OGR-GUI v0.2.11, OGR-Core v0.2.39, OGR-CoreBlock v0.1.33 y Qt 6.12.1. Las respuestas están en [Aclaraciones](#aclaraciones).

## Contexto y objetivo

La arquitectura reparte los programas 3D en cinco repositorios ([ADR-0001](../../../docs/decisiones/ADR-0001-cinco-repositorios-y-un-lenguaje-por-capa.md)) y da por buenas tres cosas que nadie ha probado:

1. que el motor de un programa se puede compilar aparte con piezas de aquí, y convivir con el motor común en el mismo programa;
2. que una sola etiqueta sirve para fijar la parte de Rust y la de Python;
3. que las máquinas de GitHub de un programa pueden leer este repositorio.

Esta especificación crea un motor, un núcleo y una ventana **vacíos**, que no calculan nada, para comprobarlo antes de escribir encima. Crea también las pruebas que vigilan el reparto desde el primer día. No cubre ninguna función de la hoja de ruta.

**Si alguna de las tres sale mal, se para y se cuenta.** Es motivo para volver a mirar el ADR-0001, y no para rodearlo.

## Historias

- H1: Como quien desarrolla un programa 3D, quiero una ventana y un motor comunes que se fijan con una etiqueta, para escribir solo lo que es mío.
- H2: Como quien cambia solo la ventana de un programa, quiero que me baste con Python, para no tener que compilar nada.
- H3: Como responsable de la suite, quiero que una prueba falle cuando alguien se salta una capa, nombra a un programa o deja algo que no puede ser público, para no descubrirlo meses después.
- H4: Como quien calcula por lotes, quiero llamar al motor sin Python, para usarlo desde cualquier sitio.
- H5: Como quien usa el programa, quiero verlo en mi idioma y con mi tema, y saber qué versión tengo.

## Requisitos funcionales

**La operación de prueba.** Para ver pasar datos hace falta una operación, y no puede ser un cálculo de geotecnia. Es esta: recibe una tabla de números y devuelve cuántas filas tiene y la suma de cada columna. Vive en una pieza del motor que también usa el motor de Slip3D.

### El motor

- **RF-1** (ubicuo): EL SISTEMA tendrá un motor compilado, hecho de piezas separadas: la base, una pieza que pueda usar el motor de un programa, la puerta a Python y la línea de órdenes.
- **RF-2** (evento): CUANDO se le pregunte la versión, EL SISTEMA dará la del motor, la lista de piezas que lleva dentro y una huella del código con el que se compilaron.
- **RF-3** (evento): CUANDO reciba una tabla de números, EL SISTEMA hará la operación de prueba.
- **RF-4** (ubicuo): EL SISTEMA dará lo mismo, dígito a dígito, por la puerta de Python y por la línea de órdenes.
- **RF-5** (ubicuo): EL SISTEMA hará RF-2 y RF-3 desde la línea de órdenes en un equipo que no tenga Python.
- **RF-6** (no deseado): SI la tabla está vacía, tiene filas de distinto largo o lleva un valor que no es un número finito, ENTONCES EL SISTEMA dará un error que diga qué pasa y en qué fila y columna, contando desde 1.
- **RF-7** (no deseado): SI el motor falla por dentro, ENTONCES EL SISTEMA lo entregará a Python como un error con su texto, sin cerrar el programa.

### La ventana

- **RF-8** (ubicuo): EL SISTEMA ofrecerá una ventana vacía que un programa abre dándole su nombre, su versión, los datos de su motor y sus textos en español.
- **RF-9** (ubicuo): EL SISTEMA tendrá en esa ventana solo órdenes que hacen algo: salir, cambiar de tema, cambiar de idioma, buscar una orden y «Acerca de».
- **RF-10** (evento): CUANDO se cambie el tema (claro u oscuro) o el idioma (inglés o español), EL SISTEMA lo aplicará al momento, sin reiniciar.
- **RF-11** (evento): CUANDO se vuelva a abrir el programa, EL SISTEMA usará el tema y el idioma de la última vez, guardados aparte para cada programa.
- **RF-12** (evento): CUANDO se abra por primera vez, EL SISTEMA usará el inglés y el tema claro, como OGR FEM2D.
- **RF-13** (ubicuo): EL SISTEMA enseñará en «Acerca de», y dejará copiar, el nombre y la versión del programa, la del común, la de cada motor cargado, la de OGR-GUI y la de Qt, la licencia y el autor.
- **RF-14** (no deseado): SI un motor no se puede cargar o es de otra versión que la esperada, ENTONCES EL SISTEMA abrirá la ventana igualmente y dirá cuál es, qué versión esperaba, cuál ha encontrado y qué hay que hacer.
- **RF-15** (ubicuo): EL SISTEMA pasará todo texto visible por la función de traducción, y tendrá cada acción en un menú y en el buscador.
- **RF-37** (ubicuo): EL SISTEMA dirá a Windows el nombre del programa y la orden que lo abre, para que la barra de tareas enseñe ese nombre, y no el de Python, y lo vuelva a abrir si alguien lo ancla.

### Lo que se promete a los programas

- **RF-16** (ubicuo): EL SISTEMA tendrá escrita la lista de todo lo que un programa puede usar, de Python y de Rust, con lo que recibe, lo que devuelve y los errores que da cada cosa, y la llevará dentro de sus paquetes.
- **RF-17** (no deseado): SI lo que ofrece el código y lo que dice la lista no coinciden, ENTONCES una prueba fallará y dirá qué sobra, qué falta o qué ha cambiado.
- **RF-18** (no deseado): SI la lista cambia respecto a la última etiqueta sin subir el número de versión o sin su línea en el registro de cambios, ENTONCES una prueba fallará.
- **RF-19** (ubicuo): EL SISTEMA llevará un solo número de versión, el mismo en Rust, en Python y en la etiqueta, y una prueba fallará si difieren. Entre dos etiquetas es el de la siguiente, marcado como «en desarrollo».
- **RF-20** (ubicuo): EL SISTEMA escribirá, en cada línea del registro de cambios que quite o cambie algo prometido, qué tiene que hacer cada programa.
- **RF-21** (evento): CUANDO se saque una versión, EL SISTEMA dará sus paquetes compilados para Windows y Linux, que se instalan sin tener Rust.

### Las pruebas del reparto

- **RF-22** (no deseado): SI una pieza del motor usa a otra que no tiene permitida en la lista de quién puede usar a quién, ENTONCES una prueba fallará y dirá cuál.
- **RF-23** (no deseado): SI una pieza del motor que no es la puerta, ni lo que las puertas comparten, depende de Python, ENTONCES una prueba fallará.
- **RF-24** (no deseado): SI el núcleo usa Qt o algo de la ventana, ENTONCES una prueba fallará, tanto si se ve en el código como si solo se nota al ejecutarlo.
- **RF-25** (no deseado): SI el motor, el núcleo o la ventana nombran a uno de los cuatro programas, ENTONCES una prueba fallará y dirá el archivo y la línea. La palabra inglesa *move*, suelta, no es un nombre.
- **RF-26** (no deseado): SI un archivo de código, de configuración o de las pruebas de GitHub no empieza por las dos líneas de la suite, licencia y autor, ENTONCES una prueba fallará y dirá cuál.
- **RF-27** (no deseado): SI hay algo que no puede ser público ([principio 18](../../constitution/principles.md#lo-que-se-publica)) en el texto, el nombre, la ruta o los datos ocultos de un archivo, dentro de los paquetes compilados, en un mensaje de commit, en una rama, en una etiqueta o en el historial, ENTONCES una prueba fallará y dirá dónde.
- **RF-28** (no deseado): SI un enlace interno de un documento está roto o sale del repositorio, ENTONCES una prueba fallará y dirá cuál.
- **RF-29** (ubicuo): EL SISTEMA hará la búsqueda de RF-27 sin que ningún archivo publicado lleve escrito lo que busca, ni entero ni a trozos: ni nombres comerciales, ni datos personales, ni carpetas del material de referencia.
- **RF-30** (ubicuo): EL SISTEMA ofrecerá a los programas las comprobaciones de RF-26 a RF-28 y de RF-36, para que las usen y no las copien.
- **RF-31** (ubicuo): EL SISTEMA llevará, para cada prueba de RF-17 a RF-28 y para la de RF-36, un caso que la hace fallar.
- **RF-32** (ubicuo): EL SISTEMA dejará idioma, tema, preferencias y archivos como estaban después de cada prueba.
- **RF-36** (no deseado): SI el código usa una parte de Qt que no está en su paquete básico, ENTONCES una prueba fallará y dirá cuál.

### Las pruebas en GitHub y los tiempos

- **RF-33** (evento): CUANDO se suba un cambio, EL SISTEMA lanzará todas las pruebas, menos las de tiempo, en Windows y en Linux, con la única versión de Python y con el historial completo.
- **RF-34** (evento): CUANDO se saque una versión o se pida a mano, EL SISTEMA las lanzará además en Mac.
- **RF-35** (ubicuo): EL SISTEMA tendrá un sitio propio para las pruebas de tiempo, que corren solas y no cuentan en GitHub, con la de la tabla siguiente como ejemplo.

## Tiempo máximo

| Qué | Tamaño | Hilos | Equipo | Como mucho |
|---|---|---|---|---|
| Abrir la ventana vacía, desde que se lanza hasta que se ve, si ya se abrió antes desde que se encendió el equipo | — | — | El de [referencia](../../constitution/tech-stack.md#7-sistemas-y-pruebas) | 2 s |
| La operación de prueba, por la puerta de Python | 1 000 000 de filas × 3 columnas | 1 | El mismo | 20 ms, de mediana |

Medido el 2026-12-30 en ese equipo: una ventana vacía con OGR-GUI y Qt 6.12.1 tarda de 0,7 a 0,8 s, en cinco pasadas. La primera apertura tras encender el equipo se mide y se escribe, sin límite. La operación de prueba tardó 3,8 ms de mediana en 30 pasadas, en un ensayo previo.

## Contra qué se comprueba

No hay ningún cálculo de geotecnia. La operación de prueba tiene solución exacta: la columna 1, 2, …, *n* suma *n*(*n*+1)/2. Se compara sin tolerancia, con números enteros que caben exactos.

## Lo prometido a los programas

Es la primera lista, así que todo entra y nada cambia.

| Qué se promete | Nombre |
|---|---|
| El motor: versión, piezas y operación de prueba | `ogr3d_engine` |
| El núcleo: versión del común y comprobar que un motor es el esperado | `ogr3d_core` |
| La ventana vacía, con sus datos de entrada | `ogr3d_gui` |
| Las comprobaciones de RF-26 a RF-28 y de RF-36, para las pruebas de cada programa | `ogr3d_core` |
| La propia lista de lo prometido, para que cada programa compruebe que no usa otra cosa | `ogr3d_core` |
| Las piezas de Rust que puede usar el motor de un programa: la base, la de la operación de prueba y la que comparten las puertas a Python | Los de [tecnología](../../constitution/tech-stack.md#las-piezas-del-motor) |

**Con esta especificación quedan cerrados los tres nombres de Python.** `ogr_gui` y `ogr_ui` ya existen en la suite, y estos no chocan con ellos.

**Números de versión.** La primera es la 0.1.0. Hasta la 1.0, quitar o cambiar algo prometido sube el segundo número, y lo demás, el tercero. Para «más de tres versiones por detrás» cuentan todas las etiquetas. Una mejora empieza subiendo el número al que le toca, marcado «en desarrollo», y con su línea en el registro de cambios. Así RF-18 se cumple también a medio camino. En la primera etiqueta no hay anterior con la que comparar: toda la lista entra como nueva.

## Interfaz

De la [guía de interfaz](../../constitution/guia-de-interfaz.md) aplica el §1 y, del §3, lo que hay en una ventana vacía. Las cinco pestañas no aparecen: son de la 007.

- [x] Cada acción está en un menú y en el buscador.
- [x] Nada sale apagado. No hay ningún menú vacío.
- [x] El aviso de RF-14 dice qué pasa, dónde y qué hacer, y no depende solo del color.
- [x] Cada texto está en inglés y en español, y cabe en los dos.
- [x] Se ve bien en claro y en oscuro.
- [x] «Acerca de» se lee entero en una pantalla de 1366 × 768 y con la escala de Windows al 150 %.
- [x] Todo se puede hacer con el teclado.

**Vista en Windows el 2026-12-30**, con `/ux-review`: a 1366 × 768, con la escala al 100 % y al 150 %, en los dos idiomas y los dos temas, y recorrida entera con el teclado. Un solo hallazgo, de detalle, que es de OGR-GUI y está en las [peticiones](peticiones.md#a-ogr-gui). **En Ubuntu 22.04, el 2026-12-31**, en las capturas de GitHub: bien, en los dos idiomas y los dos temas.

## Casos límite

- Una tabla con una sola fila, y una con una sola columna.
- Un valor infinito, o uno que no es un número: los dos son un error.
- Una tabla de la línea de órdenes con coma decimal: error que dice que se espera punto. El archivo es texto, con punto y coma entre columnas, punto decimal y sin cabecera.
- La línea de órdenes con un archivo que no existe, y con uno cuya ruta lleva espacios, tildes y eñes.
- Un tema o un idioma guardado que ya no existe: se usa el de partida.
- Dos programas abiertos a la vez, cada uno con su tema y su idioma.
- Un programa en una carpeta tan larga que su orden pasa de 255 letras, las que admite la barra de tareas de Windows: se abre igual, y allí se sigue llamando «Python».
- Un nombre prohibido en mayúsculas, partido con un guion, pegado a un número, en el nombre de una rama o en los datos de una imagen. Los casos de prueba usan nombres inventados.
- Un nombre prohibido borrado hoy, que sigue en el historial: la prueba falla. No hay lista de excepciones. Si ya se había subido, se para y se avisa a la propietaria, porque reescribir el historial lo decide ella.
- Una copia descargada sin historial: la prueba cuenta como «no hecha», y esa pasada no vale para publicar.
- Un PDF o una imagen cuyos datos no se pueden leer: se avisa.
- Alguien intenta instalar los paquetes con un Python que no es el 3.14: no se instalan, y se dice por qué.

## Fuera de alcance

- Cualquier cálculo de geotecnia.
- El formato del modelo, las órdenes y deshacer (002); la vista 3D (006); las pestañas, el árbol y la selección (007).
- OGR-Core dentro del programa: entra con la 002. Aquí solo se usa su lanzador de pruebas.
- Los instaladores.
- Publicar los paquetes fuera de este repositorio.
- **Mac.** Las pruebas se lanzan allí una vez antes de la primera etiqueta, y el registro de cambios dice qué ha salido. Lo que falle no la frena.
- Ocultar los nombres prohibidos a quien los adivine. La búsqueda evita que se lean, y no que alguien los adivine: los cortos salen en segundos, probando combinaciones. Por eso la lista no lleva ningún dato personal. Esos los busca la propietaria con la suya antes de cada subida; aquí se buscan, por su forma, los correos y las rutas de un ordenador.
- Cambiar OGR-GUI para que pida solo el paquete básico de Qt. Se le pide, y hace falta antes del primer instalador.

## Criterios de finalización

- Todos los requisitos con su prueba, y todas las pruebas en verde en **Windows** y en **Linux**. Linux se prueba en las máquinas de GitHub, y allí se confirman también RF-33 y RF-34.
- Los tiempos máximos, medidos.
- La ventana, vista en los dos idiomas y los dos temas, en Windows y en Linux. La de Linux, en las capturas que hacen las máquinas de GitHub.
- Las pruebas del reparto, rotas a propósito una a una, con lo que dijo cada una.
- La primera etiqueta, puesta, y Slip3D la usa.
- El ADR-0001 y [tecnología](../../constitution/tech-stack.md) dicen qué ha salido de las tres preguntas, y ya no «sin probar».
- `AGENTS.md` explica cómo se compila y cómo se pasan las pruebas.
- Escrito lo que hay que pedir a OGR-Core: la fila de este repositorio en su lista de quién lo usa, y que sus versiones no esperen a las pruebas de 3D. Lo hace una sesión suya, no esta.
- Escrito lo que hay que pedir a OGR-GUI: que pida solo el paquete básico de Qt.

## Dudas abiertas

Ninguna. Las respuestas de la propietaria del 2026-12-30:

- Linux se prueba en las máquinas de GitHub, y no en el ordenador de desarrollo.
- Este repositorio y el de Slip3D se hacen públicos con el esqueleto. Así los programas leen este en GitHub sin necesidad de una llave.

## Aclaraciones

Dudas de la revisión del 2026-12-30. La propietaria pidió que se contestaran con una propuesta.

| # | Duda | Respuesta | Dónde |
|---|---|---|---|
| 1 | *Move* es una palabra corriente en inglés, y también un programa. ¿Qué es nombrarlo? | El nombre con «OGR» delante o «3D» detrás, junto o separado. *Slip3D*, *FEM3D* y *MoveBlock*, siempre | RF-25 |
| 2 | ¿En qué archivo recibe la tabla la línea de órdenes? | Texto, con punto y coma entre columnas, punto decimal y sin cabecera. Con comas, «1,5» se leería como dos columnas sin poder avisar. Los números se escriben de forma que al leerlos salga el mismo | Casos límite |
| 3 | ¿Un infinito es un error? ¿Se cuenta desde 0 o desde 1? | Es un error. Desde 1 | RF-6 |
| 4 | ¿Qué archivos llevan licencia, y con una línea o con dos? | Los de código, configuración y pruebas de GitHub. Dos líneas, como en el resto de la suite | RF-26 |
| 5 | ¿Qué versión lleva el código entre dos etiquetas? | La siguiente, marcada «en desarrollo». Rust y Python lo escriben distinto, y la prueba sabe que son la misma | RF-19 |
| 6 | Si solo se etiqueta al terminar, ¿no falla RF-18 todo el camino? ¿Y en la primera etiqueta? | No, porque el número y la línea se ponen al empezar. En la primera, todo entra como nuevo | Lo prometido |
| 7 | Los 2 s, ¿con el equipo recién encendido? | No: a partir de la segunda apertura. La primera se mide y se escribe | Tiempo máximo |
| 8 | ¿Qué Linux, como mínimo? | El que pide Qt 6.12.1: x86-64 con glibc 2.34 o posterior, como Ubuntu 22.04 y Debian 12. Al cerrar pasa a [tecnología](../../constitution/tech-stack.md#7-sistemas-y-pruebas) | RF-21 |
| 9 | [Tecnología](../../constitution/tech-stack.md#5-con-qué-se-hace) pide el paquete básico de Qt, y OGR-GUI trae Qt entero. Dentro van partes que solo son GPL, como las gráficas ([lista de Qt](https://doc.qt.io/qt-6/licensing.html)), y §6 las deja fuera | OGR-GUI solo **usa** el básico. En el equipo de desarrollo se instala entero, y una prueba impide usar lo demás. Se le pide a OGR-GUI que lo cambie antes del primer instalador, que es cuando se reparte | RF-36 |
| 10 | RF-33 dice «todas» y RF-35 deja fuera las de tiempo | Todas menos las de tiempo, que en GitHub se saltan solas y lo dicen. El lanzador ya sabe correrlas aparte | RF-33 |
| 11 | La constitución pide probar en Mac antes de publicar | La primera etiqueta es una excepción, aceptada por la propietaria, y el registro de cambios lo dice. La regla sigue valiendo para las demás | Fuera de alcance |
| 12 | Si algo prohibido llega al historial, ¿qué se hace? | Se para y decide la propietaria. Sin excepciones | Casos límite |
| 13 | Sin historial, «no da el visto bueno», ¿es que falla? | Cuenta como no hecha, y la pasada no vale para publicar. En GitHub se descarga entero | RF-33, casos límite |
| 14 | ¿Solo se ocultan los nombres comerciales? ¿Quién guarda la lista que se puede leer? | Se oculta todo lo que se busca, y los datos personales no van ni en huella. La lista la guarda la propietaria fuera del repositorio, y quien colabora no la necesita. La prueba de los programas de bloques, de la que se parte, no mira correos, rutas de un ordenador, enlaces ni historial: eso es nuevo | RF-29 |
| 15 | ¿Cómo sabe un programa qué está prometido si solo tiene los paquetes instalados? | La lista viaja dentro de ellos | RF-16 |
| 16 | Al hacer Slip3D: su puerta tiene que leer tablas de Python y decir fila y columna, como la del común. ¿Las copia? | No. Se saca a una pieza, `door`, que solo usan las puertas. Decidido por la propietaria el 2026-12-30 | RF-23 |
| 17 | Al validar Slip3D: en la barra de tareas de Windows el programa se llama «Python». ¿Se deja para el instalador? | No. Se arregla en la ventana, y así vale también sin instalar. Decidido por la propietaria el 2026-12-31 | RF-37 |

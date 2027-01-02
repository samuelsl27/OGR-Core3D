# Tareas 002. Formato del modelo y lista de órdenes

> Estado: aprobadas por la propietaria el 2027-01-01. Se le enseña el resultado **al acabar cada bloque**, como en la 001, y se le pide entonces permiso para guardarlo en git.

En orden de dependencia. Media hora como mucho cada una, la prueba primero, y se marca `[x]` al terminarla con todas las pruebas en verde. Una cada vez.

Vale para todas:

- Lo que se promete a los programas se apunta en `promised.toml` y en el registro de cambios **en la misma tarea que lo añade**.
- Un texto que se ve lleva su español en la misma tarea.
- Una prueba que vigila algo lleva **su caso que falla**.

## 1. Preparar

- [x] **T1** OGR-Core pasa de las pruebas del núcleo a lo que instala, con la misma etiqueta. El lanzador la lee de ahí, y `THIRD_PARTY.md` y [tecnología §6](../../constitution/tech-stack.md#6-licencias-de-lo-que-se-usa) dicen las licencias de lo que trae. RF-19
  - Hecho cuando: la orden de preparar el repositorio es la misma; el lanzador se niega con otra versión; los paquetes arrancan en un Python vacío; y pedir las unidades no carga SciPy ni ninguna otra de sus bibliotecas.
- [x] **T2** La pieza `model`, vacía, y las tres bibliotecas de Rust, apuntadas en `pieces.toml`, en `THIRD_PARTY.md` y en tecnología. RF-2, RF-53
  - Hecho cuando: 300 000 números al azar, los más grandes y los más pequeños que caben se leen en Rust con los mismos ocho bytes que en Python. **Si no salen iguales, se para y se cuenta**: el plan depende de eso.
- [x] **T3** La huella del código de una pieza cuenta también sus `.json`, en Rust y en Python. RF-53
  - Hecho cuando: cambiar una letra de un `.json` cambia las dos cuentas, y siguen siendo iguales.

## 2. Qué puede llevar un proyecto

- [x] **T4** El aviso: nombre fijo, nivel, qué pasa, dónde y cómo seguir, en inglés y en español. La ventana añade la lista en español a las suyas. RF-45
  - Hecho cuando: se lee en los dos idiomas sin ventana, y una prueba falla con un texto sin su español.
- [x] **T5** `format.json`, con la parte común del [ejemplo del plan](plan.md#el-archivo-del-proyecto). El motor se lo da a Python. Las dos adiciones a los [convenios](../../constitution/convenios.md). RF-5, RF-24, RF-25, RF-32
  - Hecho cuando: cada dato dice qué es, sus límites, su valor de partida, si cuenta para la huella y desde qué versión está; y una prueba falla si a uno le falta algo.
- [x] **T6** Las clases de datos sencillas: número con su magnitud, entero, sí o no, texto, opciones, color y día. RF-33, RF-63
  - Hecho cuando: cada una se prueba en su límite y pasado; «1,5» como texto, infinito y `NaN` no entran; y el aviso dice por qué y entre qué límites valdría.
- [x] **T7** Las clases que señalan algo: punto, pieza, material, copia, sitio de unas caras, lista y ficha. RF-29, RF-30, RF-63
  - Hecho cuando: una regla admite una pieza o dos, una dirección de 350° a 10° y hacia dónde miran; una cara suelta es una pieza y un punto; y de cualquier dato se saca qué piezas, materiales y copias nombra.
- [x] **T8** El modelo, que no se modifica, con sus piezas, materiales y copias, y las identidades. RF-24, RF-32, RF-60
  - Hecho cuando: cambiar una pieza da otro modelo que comparte las demás con el primero, y una identidad quitada no se vuelve a dar.
- [x] **T9** Escribir el modelo como texto. RF-2, RF-3, RF-5, RF-33
  - Hecho cuando: el mismo modelo da el mismo texto por dos caminos distintos, y un dato vacío no se escribe.
- [x] **T10** Leerlo. RF-2, RF-4, RF-7
  - Hecho cuando: un modelo vacío y uno a medias vuelven iguales; un error de escritura dice su línea; no entran `1e999`, `NaN`, un dato repetido ni uno que no se conoce; `-0` y `-0.0` se leen igual en los dos lados (visto en la T2: Python lee `-0` como cero, y Rust, como menos cero); y si es de una versión posterior, dice cuál hace falta.
- [x] **T11** Un dato que una orden no habría admitido: se abre, se dice cuál es y no deja calcular. RF-57
  - Hecho cuando: pasa con un peso negativo, con dos nombres iguales y con una pieza que no existe.
- [x] **T12** Los datos de un programa que no está y los grupos que no se conocen. RF-8, RF-34, RF-58
  - Hecho cuando: salen iguales después de cambiar el modelo y volver a guardarlo, se dice que están, y se sabe qué piezas y materiales usan.
- [x] **T13** Abrir una versión anterior, con un formato 2 inventado. RF-6, RF-33
  - Hecho cuando: lee entero uno de la versión 1, dice qué ha puesto, lo deja escrito, y no rellena ninguna propiedad de un material.

Lo que se vio al hacer el bloque, para las que siguen:

- Entre nombres iguales no cuentan las mayúsculas ni cómo se escribe un acento, y eso en Rust pide otra biblioteca. En la T45 el motor mira los límites y lo que no existe, y los nombres los mira Python, salvo que se diga otra cosa.
- Un peso fuera de sus límites se abre y se dice. Lo que es de otra clase, como un texto donde va un número, no se abre.
- La T48 parte de un ensayo ya hecho: unos 450 000 proyectos estropeados al azar, y en todos se abre o se dice por qué no.

## 3. Las órdenes

- [x] **T14** El proyecto: dar una orden, deshacer y rehacer. La primera, `project.set`, con el título, el autor, la empresa y los comentarios. RF-17, RF-36, RF-37, RF-39, RF-41
  - Hecho cuando: 1000 órdenes se deshacen y se rehacen y cada modelo es el que era; una que falla o que no cambia nada no deja paso; y el autor nunca sale del ordenador.
- [x] **T15** Los datos de una orden: nombres, coordenadas reales y unidades del archivo. RF-26, RF-38, RF-61
  - Hecho cuando: un nombre vacío o repetido no entra, sin contar mayúsculas, espacios a los lados ni la ñ de un Mac; uno que no existe dice los que hay; y la misma orden hace lo mismo con el proyecto visto en libras.
- [x] **T16** Varias órdenes en un solo paso. RF-40
  - Hecho cuando: si falla la tercera de cinco, el modelo es el de antes de la primera; y si van bien, se deshacen de una vez.
- [x] **T17** Las unidades: `units.py`, `project.units` y las del proyecto nuevo. RF-18, RF-19, RF-20
  - Hecho cuando: los seis sistemas salen de las definiciones con error relativo menor que 10⁻¹²; cambiar de sistema no toca ningún número guardado; y un proyecto nuevo dice en qué unidades está.
- [x] **T18** Los materiales: añadir, copiar, cambiar y quitar, y qué peso vale encima y debajo del agua. RF-27, RF-28, RF-32, RF-34, RF-35
  - Hecho cuando: copiar lleva también los grupos que no se conocen; cambiar el nombre no suelta ninguna pieza; y los cuatro casos de peso (ninguno, uno, dos y solo el saturado) dan lo que dice la especificación.
- [x] **T19** Las piezas: añadir, cambiar, mover y quitar. RF-24, RF-25, RF-27, RF-28, RF-60
  - Hecho cuando: entran los ocho papeles y ninguno más; moverla o cambiarle el nombre no suelta nada; y al quitar una que se usa, se dice en ese momento quién se ha quedado sin ella, con su último nombre.
- [x] **T20** Traer un archivo a la carpeta de trabajo, y compararlo con su copia. RF-13, RF-14
  - Hecho cuando: guarda lo que pide RF-13 y no la carpeta; uno vacío no entra; el mismo traído dos veces es una copia; y dos distintos con el mismo nombre se guardan los dos, y se dice cómo se llama el segundo.
- [x] **T21** Cambiar una copia por otro archivo, y quitarla. RF-15, RF-16, RF-28
  - Hecho cuando: lo que venía de la antigua viene de la nueva; deshacerlo devuelve la antigua, byte a byte; y una copia que nadie usa sigue ahí hasta que se quita.
- [x] **T22** El origen. RF-21, RF-22, RF-23
  - Hecho cuando: sale (680 000; 4 160 000) del ejemplo; con 10 000 m justos no se pone; con coordenadas negativas baja al kilómetro; si lo primero estaba cerca del cero, se pone con lo que entre después; se deshace con la orden que lo puso; y cambiarlo no mueve nada.

Lo que se vio al hacer el bloque, para las que siguen:

- En la carpeta de trabajo, cada copia se llama como su huella. Así el mismo archivo está una sola vez, y deshacer un cambio devuelve la copia de antes sin hacer nada. En el proyecto guardado (T23) lleva el nombre de `inside`.
- Una orden guarda de un archivo su nombre y no su carpeta, también para el guion (T35). Al repetirlo (T36), `file.bring` y `file.change` tendrán que admitir además el tamaño y la huella.
- Lo que queda a más de 10 000 m del origen se dice ya al dar la orden. La T30 usa la misma cuenta, `review.far`.
- Los avisos que juntan varios sitios los hace `review.gather`. También vale para la T30.

## 4. Guardar y abrir

- [x] **T23** El archivo: guardar, guardar con otro nombre y abrir, con las copias comprobadas y en su carpeta de trabajo. RF-1, RF-2, RF-4, RF-5, RF-12
  - Hecho cuando: el modelo y las copias vuelven iguales; dos guardados del mismo modelo son el mismo archivo, byte a byte; otro descompresor lo abre; se puede deshacer después de guardar; y al cerrar no queda la carpeta de trabajo.
- [x] **T24** Un fallo a mitad de guardar. RF-9
  - Hecho cuando: con el disco lleno, con un corte a medias, sin permiso y con el archivo cogido por otro, el anterior queda igual byte a byte, no queda basura al lado y se dice qué ha pasado.
- [x] **T25** No pisar lo que no es suyo, y avisar al pasar de una versión del formato a otra. RF-10, RF-56
  - Hecho cuando: pide confirmación con un archivo ajeno y con el suyo cambiado por otro programa, y no la pide con el suyo sin tocar.
- [x] **T26** Un archivo preparado para hacer daño, o que no es un proyecto. RF-7, RF-11
  - Hecho cuando: no se abre el que quiere escribir fuera de su carpeta, el que dice llevar menos de lo que lleva, el cortado ni el que no es un proyecto; fuera de la carpeta de trabajo no aparece nada; y se dice qué pasa.
- [x] **T27** Una copia dañada. RF-57
  - Hecho cuando: el proyecto se abre, dice cuál es, no deja calcular, y cambiarla por una buena lo arregla.
- [x] **T28** Nombres y rutas difíciles. RF-1, RF-13
  - Hecho cuando: van y vuelven tildes, eñes, signos que Windows no admite y una carpeta de más de 260 letras, también pidiéndola como en un Windows que no las tiene activadas.

Lo que se vio al hacer el bloque, para las que siguen:

- Un proyecto lleva `model.json`, las copias que nombra y nada más. Si hay otra cosa dentro, no se abre y se dice cuál es. El lector del motor (T47, T48) tiene que mirar lo mismo: que el archivo empiece y acabe como un ZIP, que nada esté dos veces, que cada copia esté donde puede estar, que el modelo no lleve ni más ni menos de lo que dice, y que su texto no pase de 256 MB.
- De una copia dañada que trae más de lo que dice, se sabe si es un fallo o está hecho a propósito por la suma que lleva el ZIP. Si cuadra con el trozo que dice, está hecho a propósito y no se abre.
- La T29 tiene que juntar `review.impossible` y `review.damaged`. Hoy las dos salen al abrir.
- La T33 dice qué grupos usa un programa. Mientras tanto, al abrir se toman los que dejó escritos en el proyecto.
- Guardar tarda entre 0,9 y 1,7 s con 114 MB y otras sesiones trabajando en el equipo, y el máximo son 2 s. Casi todo es comprimir y esperar al disco. En la T49 se mide sin nada más corriendo.

## 5. Comprobar el modelo

- [x] **T29** Lo que impide calcular, de la [tabla](spec.md#los-avisos). RF-31, RF-46, RF-47
  - Hecho cuando: cada fila tiene su caso que salta y su caso que no, y una propiedad vacía en un material sin usar no impide nada.
- [x] **T30** Lo que solo avisa, juntando los de la misma clase. RF-16, RF-46
  - Hecho cuando: cada fila tiene sus dos casos, tres materiales sin usar son un aviso con su cuenta, y de una copia que sobra se dice cuánto ocupa.
- [x] **T31** Dar por visto un aviso, y volver atrás. RF-48
  - Hecho cuando: sobrevive a guardar y abrir, se deshace, no se puede con uno que impide calcular, y vuelve a salir si entra otro material o cambia un valor.

Lo que se vio al hacer el bloque, para las que siguen:

- **Decidido el 2027-01-01, y se hace en la T34.** Si una regla que nombra una pieza que ya no está, o un dato imposible, es de un programa que no está abierto, avisa y deja calcular: no llega al cálculo del que sí lo está. Es la aclaración 21 de la especificación.
- Los avisos de un programa (T33) entran en `Project._look`. Con eso se juntan y se dan por vistos como los comunes.
- Necesitar un grupo es necesitar todos sus datos. Para pedir solo uno se escribe el grupo, un punto y el dato, como `example_strength.cohesion` (T33).
- Si no hay origen, lo lejos que está una coordenada se mide desde el cero, porque es lo que recibiría el cálculo.
- Una pieza que nombra un material que ya no está impide calcular, tenga el papel que tenga. Si solo no tiene material, impide en una capa y en un cuerpo; en los demás papeles lo dirá la 004.
- Comprobar el modelo de referencia tarda 10 ms, y el máximo son 100. Se mide en serio en la T49.

## 6. Lo que añade un programa

- [x] **T32** `Addon`, con los datos y las órdenes de un programa. RF-12, RF-21, RF-49, RF-50, RF-63
  - Hecho cuando: los de un programa inventado se guardan, se deshacen y siguen a una pieza que cambia de nombre, igual que los comunes; y un punto suyo con coordenadas grandes pone el origen.
- [x] **T33** Sus grupos, sus avisos, qué propiedades necesita y su propia versión. RF-34, RF-46, RF-49, RF-58
  - Hecho cuando: falta una propiedad que necesita y no se puede calcular; sus avisos salen con los demás; un dato suyo de una versión anterior se convierte; y de una posterior, no se abre y se dice.
- [x] **T34** Dos programas inventados sobre el mismo proyecto. RF-8, RF-12, RF-31, RF-57, RF-58, RF-59
  - Hecho cuando: cada uno abre y guarda el del otro en el mismo archivo sin perder nada, se ve si dos grupos tienen el mismo nombre y distinto contenido, y lo que está mal en los datos del otro avisa y deja calcular.

Lo que se vio al hacer el bloque, para las que siguen:

- Las propiedades de un grupo se escriben con una orden por grupo, `material.` y su nombre, que hace el común. Solo cambia lo que se le da. Si se quedan todas vacías, el material deja de llevar el grupo.
- Una orden de un programa solo cambia los datos de ese programa. Si tiene que hacer algo más, se dan varias en un solo paso. El origen se pone si entre lo que se le da hay un punto, y no si el programa lo calcula con números sueltos.
- Una propiedad de un grupo no puede empezar con un valor, ni nombrar una pieza, un material, una copia o un punto. Si un programa lo necesita, se añade entonces.
- En `needs` puede ir un grupo entero o un solo dato suyo. La huella (T43) y el motor (T45) tienen que entender las dos cosas.
- Al abrir, lo que dice el programa de sí mismo sustituye a lo que dejó escrito: su versión, qué necesita y qué es cada dato.
- Los datos de un programa, o un grupo, que dicen la misma versión y no son iguales no se abren. Basta con que cambie un límite, así que quien cambie algo tiene que subir la versión.
- Para repetir un guion (T36) hay que darle el mismo programa: sin él, sus órdenes no existen.

## 7. El guion

- [x] **T35** Escribirlo. RF-42, RF-62
  - Hecho cuando: es Python que se entiende al leerlo, lleva las órdenes que siguen en pie aunque pasen de 200, también las de un programa, y dice las unidades, el autor, la empresa, el día, la huella de cada archivo y de qué proyecto partía.
- [x] **T36** Repetirlo. RF-43, RF-62
  - Hecho cuando: da el mismo modelo otro día y en otra carpeta; encuentra un archivo al que se le ha cambiado el nombre; y dice si un archivo o el proyecto de partida no son los mismos.
- [x] **T37** 500 modelos hechos con órdenes al azar, siempre los mismos, desde Python y con Qt prohibido. RF-2, RF-39, RF-42, RF-44
  - Hecho cuando: guardar y abrir, deshacer hasta el principio y rehacer, y repetir el guion dan el mismo modelo en todos.

Lo que se vio al hacer el bloque, para las que siguen:

- El guion se ejecuta como cualquier programa de Python. Busca los archivos en su misma carpeta, o en las carpetas y proyectos que se pongan en `LOOK_IN`, sin entrar en las subcarpetas.
- Cada programa dice en `Addon.python` dónde lo encuentra Python. Sin eso no hay guion, y los de los ejemplos (T39 a T42) lo necesitan.
- Al repetirlo se guarda con otro nombre, y nunca encima de un archivo que ya esté. Si falta un archivo o no se puede seguir, para y dice por qué.
- Si un archivo no es el que se trajo pero se llama igual, lo dice y sigue con él: así se repite lo mismo con otros datos.
- El proyecto de partida se reconoce por la huella de su `model.json`, que ya lleva la de cada copia. Guardarlo otra vez con otra versión del programa la cambia, aunque el modelo sea el mismo.
- Arreglar una copia dañada no cambia el modelo. Por eso no deja paso ni sale en el guion.
- Si una orden de un programa toma algo de fuera, como el día, tiene que llevarlo entre sus datos. El común no puede saberlo.
- Los avisos propios de un programa salen en inglés al repetir el guion, porque `Addon` no lleva su lista en español. Se mira con la ventana, en la 007.
- Los 500 modelos están en `tests/_by_chance.py`: `made(número, carpeta)` los da uno a uno, también para comparar las huellas (T45).

## 8. Los ejemplos

- [x] **T38** La búsqueda de lo que no puede ser público mira dentro de un proyecto. RF-55
  - Hecho cuando: encuentra una ruta inventada en el modelo, en una copia y en el nombre de una copia, y dice dónde. **Va antes que los ejemplos**, para que entren ya mirados.
- [x] **T39** Ejemplo de estabilidad de un talud. RF-54
  - Hecho cuando: su guion lo rehace igual, y lleva lo que dice la [tabla](spec.md#los-ejemplos): un archivo, tres capas, límite, agua, los dos tipos de peso y coordenadas grandes.
- [x] **T40** Ejemplo de caída de rocas. RF-54
  - Hecho cuando: lo mismo, con dos zonas, materiales sin peso y desde dónde salen las rocas.
- [x] **T41** Ejemplo de alcance de una masa. RF-54
  - Hecho cuando: lo mismo, con un cuerpo y un grupo que no usa nadie más.
- [x] **T42** Ejemplo de tensión y deformación. RF-54
  - Hecho cuando: lo mismo, con apoyos puestos con una regla, una carga en una cara suelta y la misma resistencia que el primero. Si algún ejemplo no cabe en el formato, **se para y se cuenta**.

Lo que se vio al hacer el bloque, para las que siguen:

- Los cuatro caben en el formato, sin cambiarle nada. Están en `core/ogr3d_core/examples/made/`, y los da `ogr3d_core.examples.ALL`. Sus programas son inventados y están en `examples/programs.py`.
- Entre los cuatro llevan coordenadas grandes, pequeñas y negativas, un proyecto sin archivos y otro que se ve en MPa. No llevan avisos dados por vistos, piezas quitadas ni datos de dos programas: para eso están los 500 modelos de la T37.
- Para rehacer uno, se ejecuta su guion en una carpeta donde solo estén el guion y el terreno. Las fórmulas de los terrenos están en `tests/_terrains.py`, hechas solo con sumas y productos para que den las mismas cifras en cualquier equipo.
- **Lo que le puede faltar a OGR Move.** La lista de magnitudes de `format.json` no tiene aceleración (m/s²) ni viscosidad (kPa·s), y algunas resistencias de una masa en movimiento se dan así. El ejemplo no las necesita. Se añaden cuando una especificación las pida.
- **Un programa que describe sus datos necesita el motor solo con cargarse**, porque es el motor quien dice qué magnitudes hay. Su ventana tiene que comprobar el motor antes de cargar el módulo donde está su `Addon`, o no podrá avisar de que falta. Afecta a Slip3D y a la 007.
- De un proyecto, la búsqueda de lo publicable dice el dato del modelo, o la copia y su línea. Si el archivo lleva algo que ningún dato explica, no lo da por mirado.

## 9. La huella y el motor

- [x] **T43** La huella del modelo, en Python. RF-51
  - Hecho cuando: cambiando uno a uno todos los datos de los cuatro ejemplos, cambia solo con los que cuentan; y no cambia por un nombre, un color, las unidades en que se ve, los datos de otro programa ni un formato posterior.
- [x] **T44** El motor lee el modelo. RF-52, RF-53
  - Hecho cuando: lee los cuatro ejemplos, y una prueba compara con Python dato a dato y dice en qué se diferencian.
- [x] **T45** El motor aplica los límites, y lee los datos de los programas y las versiones anteriores. RF-6, RF-53, RF-57, RF-58
  - Hecho cuando: con los casos de T11, T12 y T13 dice lo mismo que Python.
- [x] **T46** La huella, en el motor. RF-51, RF-53
  - Hecho cuando: es la misma que la de Python en los cuatro ejemplos y en los 500 modelos de T37, y SHA-256 da los ejemplos publicados con su norma.
- [x] **T47** `ogr3d model`. RF-11, RF-52
  - Hecho cuando: sin Python a la vista, abre los cuatro ejemplos, dice qué llevan y la huella de cada programa, y avisa de que no ha mirado si las copias están dañadas.
- [x] **T48** Unos treinta archivos malos, iguales para los dos lectores. RF-7, RF-11, RF-53
  - Hecho cuando: los dos aceptan y rechazan los mismos, y ninguno se cuelga ni acaba sin decir por qué.

Lo que se vio al hacer el bloque, para las que siguen:

- **Un cambio en el archivo.** De cada programa se guardaba qué propiedades *necesita* para calcular (`needs`). Ahora se guarda qué grupos *usa* (`groups`). Una propiedad puede llegar al cálculo sin ser obligatoria, como la resistencia del ejemplo de tensión y deformación, y con `needs` la huella no notaba que cambiaba. Lo que dice la nota de la T33 sobre `needs` queda superado. `Addon.needs` sigue igual.
- **El valor de partida de un dato que cuenta no se puede cambiar nunca**, ni su nombre, ni su sitio: cambiaría la huella de modelos que no han cambiado, o daría la misma a dos distintos. Si hace falta, es un dato nuevo. Va en el documento del formato (T50).
- El nombre de un apoyo, de una fuente o de un anclaje no cuenta para la huella. El programa lo dice con `counts=False` al describir el dato.
- Cómo se saca la huella, letra a letra, está al principio de `engine/model/src/fingerprint.rs`. De ahí sale lo que pide la T50.
- El motor pide ahora `serde_core` directamente. Ya venía dentro con `serde_json` y está en `THIRD_PARTY.md`: no entra nada nuevo.
- **Preparar el lector del motor sacó fallos del de Python**, ya corregidos. Con algunos proyectos escritos a mano acababa con un error suyo, sin decir qué pasaba: una clase de dato que un programa no puede usar, los ejes de un punto con decimales, media letra en una opción, una identidad de miles de cifras, cientos de listas una dentro de otra, o una copia que dice estar en un sitio imposible.
- Los dos lectores se han comparado, además, con unos 28 000 modelos y 31 000 archivos estropeados al azar. Quedan tres diferencias, a propósito. Python no abre un proyecto si una copia trae más de lo que dice, ni si no cabe en el disco; el motor no saca las copias, y lo dice. Y que dos cosas se llamen igual solo lo mira Python, que es donde está la regla de las mayúsculas y los acentos.
- Los archivos malos están en `tests/test_engine_opens_v012.py`, hechos byte a byte: 45 que no se abren y 11 que sí.

## 10. Cerrar

- [x] **T49** Los seis [tiempos máximos](spec.md#tiempo-máximo), con el modelo de referencia hecho en el momento
  - Hecho cuando: están medidos en el equipo de referencia sin nada más corriendo, cumplen, y en GitHub se saltan y lo dicen.
- [x] **T50** El documento del formato y la lista de nombres de grupos, en `docs/`. RF-34
  - Hecho cuando: explica cada parte del archivo y cómo se saca la huella, y una prueba falla si falta en él un dato de `format.json` o un grupo de los ejemplos.
- [x] **T51** [Tecnología §8](../../constitution/tech-stack.md#8-los-demás-contratos), sin «propuesta» en el modelo ni en las órdenes. Escrito, fuera de este repositorio, lo que hay que pedir a OGR-Core y a Slip3D
  - Hecho cuando: dice lo que hay hecho, y los dos pedidos están listos para pegar en una sesión de cada uno.
- [x] **T52** Un archivo de más de 4 GB, una vez. RF-1, RF-2
  - Hecho cuando: va y vuelve igual, y está escrito cuánto ha tardado. Se mira antes que haya sitio en el disco, y después se borra.
- [x] **T53** Slip3D con este común, enlazado y sin cambiar nada allí
  - Hecho cuando: pasan sus pruebas, y al soltarlo su repositorio queda como estaba.
- [x] **T54** Todas las pruebas en Linux, en las máquinas de GitHub. **Pide permiso aparte** para guardar en git y subir
  - Hecho cuando: pasan todas menos las de tiempo, y la huella de los ejemplos es la misma que en Windows.
- [x] **T55** Validación final. Todos los requisitos
  - Hecho cuando: cada requisito tiene su prueba en verde, los tiempos están medidos, la lista de interfaz está marcada, pasan todas las pruebas y la especificación está en `spec/completed/`.

Lo que se vio al hacer el bloque:

Los tiempos de la T49, el 2027-01-02. Cumplen, pero **el equipo no estaba libre del todo**: había un cálculo largo de otra sesión, que no se podía parar. En la T55 se repiten si lo está:

| Qué | Ha tardado | Como mucho |
|---|---|---|
| Abrirlo | 0,31 s | 1 s |
| Guardarlo | 0,54 s | 2 s |
| Traer un archivo de 64 MB | 0,11 s | 0,5 s |
| Dar una orden | 0,04 s, la peor de 200 | 0,05 s |
| Deshacer o rehacer un paso | Menos de 0,1 ms | 0,05 s |
| Comprobarlo entero | 0,02 s | 0,1 s |
| Leerlo desde la línea de órdenes | 0,04 s | 0,5 s |

- **Dar una orden es lo que va más justo.** Casi todas tardan menos de 1 ms, y la que cambia un anclaje entre 200, 12 ms. La peor coincide con Python buscando memoria que ya no se usa, que son 33 ms y toca de vez en cuando. Con la ventana y muchos más datos en memoria esa pausa puede crecer: se mira en la 007.
- El documento del formato no se queda atrás: una prueba compara cada tabla con `format.json`, abre su ejemplo con los dos lectores y saca a mano la huella que explica.
- **El pedido a OGR-Core estaba escrito antes de la 002** y no habría funcionado al subirla: buscaba la etiqueta de OGR-Core donde la pedían las pruebas. Está corregido y vale antes y después. Los tres pedidos, a OGR-Core, a Slip3D y a la carpeta de la suite, esperan fuera de este repositorio.
- **Un archivo de 4,6 GB va y vuelve igual**, `ogr3d model` abre el proyecto, y Python no pasa de 33 MB de memoria. Se ha probado con uno que no se puede comprimir y con otro que se queda en la mitad, y después se ha borrado todo:

| Qué | Sin comprimir | Comprimido |
|---|---|---|
| Traerlo | 6,4 s | 6,4 s |
| Guardarlo | 8,6 s | 32 s |
| Abrirlo, con la copia comprobada | 6,4 s | 12 s |

- Slip3D, enlazado con este común, pasa sus 65 pruebas. Al soltarlo quedó igual que estaba, con las mismas versiones instaladas, y las volvió a pasar. Su lanzador tiene que aprender a leer la etiqueta de OGR-Core del común, también cuando está enlazado: va en su pedido.
- **En Linux pasó todo a la primera**, en las máquinas de GitHub: 709 de 712 pruebas, y las otras tres son las de tiempo. La huella de cada ejemplo está ahora escrita en una prueba, para que sea la misma en cualquier sistema y no cambie nunca sin querer.

La etiqueta v0.1.2 y sus paquetes no están en esta lista. Se hacen cuando la propietaria lo pida.

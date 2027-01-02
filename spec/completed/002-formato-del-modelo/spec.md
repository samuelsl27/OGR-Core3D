# Especificación 002. Formato del modelo y lista de órdenes

> Estado: aprobada por la propietaria el 2027-01-01, con la [clarificación](#aclaraciones). Un sí a las ocho dudas de la especificación, a las cinco de la revisión y a sus veinte aclaraciones. El mismo día aprobó tres cambios que pedía el [plan](plan.md#lo-que-hay-que-cambiar-en-la-especificación), y ya están escritos aquí. También la aclaración 21, que salió al programar. **Hecha el 2027-01-02**: [validación](validacion.md)

## Dependencias

Se comprueban antes de empezar cada fase. Si una **dura** no está hecha, no se empieza y se avisa. Una **blanda** no bloquea.

| Dependencia | Dónde | Tipo | Hecha cuando |
|---|---|---|---|
| [001 Esqueleto](../../completed/001-esqueleto/spec.md) | este repositorio | **dura** | Está en `spec/completed/`. **Hecha** el 2026-12-31 |
| Unidades de la suite | OGR-Core | **dura** | Hay una etiqueta publicada que las lleva. La última es la v0.2.42, y se usa la v0.2.39, que tiene las mismas. Hasta ahora OGR-Core solo servía para las pruebas; desde aquí va dentro del programa, con las bibliotecas que trae |

La necesitan: 004 y 007 de este repositorio, y la 002 de Slip3D. De forma blanda, 003 y 008.

Última reevaluación: 2027-01-01, en la clarificación, contra OGR-Core v0.2.42 y el código de la 0.1.2 en desarrollo.

## Contexto y objetivo

Hoy no se puede guardar nada. Esta especificación decide **qué guarda un proyecto, cómo se cambia y cómo dice lo que le falta**. Todo lo que viene después escribe encima, y un cambio tardío se paga en cuatro programas. Por eso se hace con un ejemplo de cada tipo de cálculo, aunque tres de los programas no existan todavía: así se ve a tiempo si el mismo archivo sirve a todos.

Aquí no se calcula ni se monta el terreno, y la ventana no cambia.

La propietaria ya decidió dos cosas el [2027-01-01](../../constitution/roadmap.md#4-preguntas-abiertas-que-frenan-algo): los apoyos, las cargas y el sostenimiento se guardan **como una regla**, y el proyecto lleva dentro **una copia de cada archivo que se traiga**.

| Función | Qué es | Qué se hace aquí | Qué queda |
|---|---|---|---|
| INT-01 | Archivo del proyecto | Entera | — |
| INT-02 | Unidades | Guardar y convertir | Las casillas, en la 007 |
| INT-03 | Datos del proyecto y valores de partida | Guardarlos, y recibir los de partida | Su diálogo y dónde se eligen los de partida, en la 007 |
| INT-06 | Deshacer y rehacer | El mecanismo | Los botones, en la 007 |
| INT-16 | Avisos antes de calcular | El mecanismo y los avisos de lo que se guarda aquí | El panel, en la 007. Los del terreno, en la 004 |
| AUT-01 | Usarlo desde Python | Crear, cambiar, comprobar y guardar | Calcular, en cada programa |
| AUT-02 | Cada acción deja escrita su orden | El mecanismo y el guion | Que la ventana lo enseñe, en la 007 |
| GEO-21 | Coordenadas grandes | Entera | — |
| MAT-01 | Materiales | Definirlos y darlos a las piezas | Cambiarlos por etapas. La resistencia, en la 005 |
| MAT-02 | Peso específico, uno o dos | Guardarlo y decir cuál vale | Dónde hay agua, en la 004 |

## Historias

- H1: Como quien calcula, quiero guardar el trabajo a medias en un solo archivo, para seguir mañana o mandárselo a alguien y que se abra igual.
- H2: Como quien cambia un sondeo, quiero que los apoyos y las cargas sigan en su sitio, para no volver a ponerlos.
- H3: Como quien prueba cosas, quiero deshacer cualquier cambio, para no tener miedo a hacerlos.
- H4: Como quien calcula muchos casos parecidos, quiero lo que he hecho escrito como un guion, para repetirlo con otros datos.
- H5: Como quien va a calcular, quiero saber antes qué falta, dónde y cómo seguir, para no descubrirlo horas después.
- H6: Como quien usa dos programas de la suite, quiero abrir en uno el proyecto del otro sin que se pierda nada, para no montar el modelo dos veces.
- H7: Como quien desarrolla un programa 3D, quiero añadir mis datos, mis órdenes y mis avisos, para que se guarden y se deshagan como los comunes.

## Requisitos funcionales

**Cómo se llama cada cosa.** *Proyecto* es el archivo. *Modelo*, lo que describe: piezas, materiales y lo demás. *Pieza*, una fila de la lista con la que se monta el terreno. *Cara*, un trozo de la superficie de una pieza. *Copia*, el archivo traído que va dentro. *Grupo*, las propiedades de un material sobre un mismo asunto, como la resistencia. *Guion*, las órdenes dadas, escritas para poder repetirlas.

Los números del 56 en adelante salen de la clarificación.

### El proyecto

- **RF-1** (ubicuo): EL SISTEMA guardará el proyecto en un solo archivo, con el modelo en texto legible y una copia exacta de cada archivo que se haya traído.
- **RF-2** (evento): CUANDO un proyecto se guarde y se vuelva a abrir, EL SISTEMA dará el mismo modelo, con los mismos números dígito a dígito.
- **RF-3** (ubicuo): EL SISTEMA escribirá un mismo modelo siempre con el mismo texto, salvo donde dice qué programa lo guardó, para que se puedan comparar dos versiones.
- **RF-4** (ubicuo): EL SISTEMA guardará y abrirá también un modelo a medias, aunque todavía no se pueda calcular.
- **RF-5** (ubicuo): EL SISTEMA escribirá en el archivo la versión del formato, el programa que lo guardó con su versión, y las unidades y los signos en que está, que son siempre los mismos: m, kN, kPa, s, t y kJ, los ángulos en grados y la compresión positiva.
- **RF-6** (evento): CUANDO abra un proyecto de una versión anterior del formato, EL SISTEMA lo leerá entero, dirá qué ha puesto donde el archivo no decía nada y lo dejará escrito en el proyecto.
- **RF-56** (evento): CUANDO se vaya a guardar un proyecto que venía de una versión anterior, EL SISTEMA dirá que pasa a la nueva y que los programas más antiguos ya no lo abrirán.
- **RF-7** (no deseado): SI el archivo no es un proyecto, no se puede leer, es de una versión posterior o lleva en la parte común algo que no se conoce, ENTONCES EL SISTEMA no lo abrirá y dirá qué pasa, dónde y qué se puede hacer.
- **RF-57** (no deseado): SI el proyecto se puede leer pero una copia está dañada, o lleva un dato que una orden no habría admitido, ENTONCES EL SISTEMA lo abrirá, dirá cuál es y no dejará calcular. Si es un dato de otro programa, o de un grupo que el que está abierto no conoce, solo avisará.
- **RF-8** (ubicuo): EL SISTEMA conservará sin tocarlos los datos de un programa que no está presente y los grupos que no conozca, también después de cambiar el modelo y volver a guardarlo, y dirá que los lleva.
- **RF-58** (ubicuo): EL SISTEMA guardará, con los datos de cada programa y con cada grupo, su versión y qué es cada dato. De ahí sabrá qué piezas, materiales, copias y grupos usan, también cuando ese programa no está.
- **RF-9** (no deseado): SI guardar falla a medias, ENTONCES EL SISTEMA dejará el archivo anterior como estaba.
- **RF-10** (no deseado): SI donde se va a guardar hay un archivo que no es el que se abrió, o que ha cambiado desde entonces, ENTONCES EL SISTEMA no lo pisará hasta que se le confirme.
- **RF-11** (ubicuo): EL SISTEMA no ejecutará nada de lo que lleve dentro un proyecto al abrirlo, ni escribirá fuera de su carpeta de trabajo.
- **RF-12** (ubicuo): EL SISTEMA dará a los proyectos nuevos la extensión que le diga cada programa, y abrirá los de todos.
- **RF-59** (evento): CUANDO un programa guarde un proyecto que hizo otro, EL SISTEMA lo guardará en el mismo archivo, con el nombre y la extensión que tenía.

RF-7 manda sobre RF-12: un programa que lleva un común más antiguo no abre un proyecto de un formato posterior, y dice qué versión hace falta. Lo mismo vale para los datos propios de un programa y para un grupo.

### Los archivos que se traen

- **RF-13** (evento): CUANDO se traiga un archivo, EL SISTEMA guardará con la copia su nombre, su tamaño, su huella, el día en que se trajo, la unidad de longitud en que está y, si se sabe, entre qué coordenadas; y no la carpeta donde estaba.
- **RF-14** (evento): CUANDO se le dé un archivo para compararlo con su copia, EL SISTEMA dirá si es el mismo.
- **RF-15** (evento): CUANDO se cambie una copia por un archivo más nuevo, EL SISTEMA hará que todo lo que venía de la antigua venga de la nueva, leída de la misma manera.
- **RF-16** (ubicuo): EL SISTEMA conservará cada copia hasta que una orden la quite, y dirá cuáles no usa nadie y cuánto ocupan.

Lo que haga falta además para volver a leer un archivo igual, como la capa que se eligió, lo añade su lector, desde la 003.

### Datos, unidades y coordenadas

- **RF-17** (ubicuo): EL SISTEMA guardará el título, el autor, la empresa y los comentarios del proyecto, y nunca los tomará del ordenador.
- **RF-18** (evento): CUANDO se cree un proyecto, EL SISTEMA le pondrá las unidades, el autor y la empresa que le diga quien lo crea, o m, kN y kPa y los otros dos vacíos, y nunca los del último que se abrió, y dirá qué unidades son.
- **RF-19** (ubicuo): EL SISTEMA ofrecerá los seis sistemas de unidades de OGR-Core: tres métricos y tres de pies y libras.
- **RF-20** (evento): CUANDO se cambie de sistema de unidades, EL SISTEMA convertirá todos los números que se ven y no cambiará ninguno de los guardados.
- **RF-21** (evento): CUANDO entre una coordenada de más de 10 000 m en planta y el proyecto no tenga origen, EL SISTEMA le pondrá uno, dentro del mismo paso, y lo dirá.
- **RF-22** (ubicuo): EL SISTEMA guardará y enseñará las coordenadas reales, y dará al motor las reales menos el origen.
- **RF-23** (ubicuo): EL SISTEMA no cambiará el origen por su cuenta; una orden puede cambiarlo, y no mueve ninguna pieza.

El origen es la esquina suroeste de lo que entra con esa orden, bajada al kilómetro entero: (680 123,456; 4 160 789,012) da (680 000; 4 160 000). La cota no lleva origen.

Aquí todavía no se lee ningún terreno. Entre qué coordenadas está un archivo lo dice quien lo trae; desde la 003, el lector.

### Las piezas

- **RF-24** (ubicuo): EL SISTEMA guardará una lista ordenada de piezas, cada una con su nombre, su papel y, si los tiene, su material y el archivo del que viene.
- **RF-25** (ubicuo): EL SISTEMA admitirá ocho papeles: terreno, límite, excavación, zona, superficie que corta, cuerpo, capa y agua.
- **RF-26** (no deseado): SI se da a una pieza o a un material un nombre vacío, o el de otra de su clase sin contar mayúsculas ni espacios a los lados, ENTONCES EL SISTEMA no lo admitirá.
- **RF-60** (ubicuo): EL SISTEMA dará a cada pieza, a cada material y a cada copia una identidad que no cambia ni se reutiliza, y la usará en todo lo que los nombra dentro del proyecto.
- **RF-27** (evento): CUANDO una pieza o un material cambie de nombre o de sitio en la lista, EL SISTEMA mantendrá todo lo que lo usaba.
- **RF-28** (evento): CUANDO se quite una pieza, un material o una copia que algo usa, EL SISTEMA lo quitará sin preguntar y señalará lo que se ha quedado sin él.

Una pieza nueva con el nombre de otra que se quitó es otra pieza, y no recupera lo que usaba a la primera. Al copiar un material se copian todos sus grupos, y al quitarlo se van con él, también los que no se conocen.

El orden y los papeles **se guardan** aquí. Qué terreno sale de ellos, y lo que cada papel necesite además, es de la 004.

### Dónde va un apoyo, una carga o un sostenimiento

- **RF-29** (ubicuo): EL SISTEMA guardará el sitio como una regla, que dice de qué pieza son las caras, o entre qué dos piezas, y, si hace falta, entre qué valores están su buzamiento, su dirección de buzamiento y su cota, y si miran hacia arriba o hacia abajo.
- **RF-30** (ubicuo): EL SISTEMA admitirá también una cara suelta, guardada como la pieza y un punto de esa cara, y nunca como un número de cara.
- **RF-31** (no deseado): SI una regla o una cara suelta nombra una pieza que ya no está, ENTONCES EL SISTEMA lo dirá, con el último nombre que tuvo, y el modelo no se podrá calcular. Si es un dato de otro programa, solo avisará.

Cómo se lee una regla:

- **Con una pieza** valen todas sus caras. **Con dos**, solo las que comparten. Una cara tiene que cumplir todo lo que pide la regla; para decir «esto o lo otro» se ponen dos.
- **Los valores de los extremos entran.** La dirección va en sentido horario, del primero al segundo: de 350° a 10° pasa por el Norte.
- **Una cara mira hacia el aire o hacia el hueco.** Si no los hay, hacia fuera de su pieza, y entre dos piezas, de la primera a la segunda. Así el techo de una excavación mira hacia abajo y su suelo hacia arriba, aunque los dos tengan un buzamiento de 0°.
- **Una cara vertical** tiene la dirección hacia la que mira. **Una horizontal** no tiene ninguna: si la regla pide dirección, no entra.

La regla va dentro del apoyo, la carga o el sostenimiento, que son de cada programa. No tiene nombre ni órdenes propias.

### Los materiales

- **RF-32** (ubicuo): EL SISTEMA guardará de cada material su nombre, su color, su peso específico y los grupos de propiedades que le añadan los programas.
- **RF-33** (ubicuo): EL SISTEMA dejará vacía toda propiedad que nadie haya escrito, también al abrir un proyecto antiguo, y nunca pondrá en su lugar un cero ni otro valor.
- **RF-34** (ubicuo): EL SISTEMA guardará cada grupo una sola vez en cada material, con su nombre y su versión, y el mismo valor valdrá para todos los programas que lo usen.
- **RF-35** (opcional): DONDE un material lleve dos pesos específicos, EL SISTEMA dará el primero por encima del agua y el saturado por debajo; con solo el primero, ese en los dos sitios.

Si solo está el saturado, falta el primero. El color se pone solo, porque no es una propiedad del terreno.

Un grupo no dice de qué programa es. Así, el día que otro programa lo necesite y pase a ser común, los proyectos guardados no cambian. Los nombres se apuntan en una lista de este repositorio, para que dos programas no usen el mismo con distinto contenido. Que la cohesión se escriba una vez no obliga a todos a usar la misma ley: eso es de la 005.

### Las órdenes

- **RF-36** (ubicuo): EL SISTEMA cambiará el modelo solo con órdenes, cada una con un nombre y unos datos.
- **RF-61** (ubicuo): EL SISTEMA entenderá los números de una orden y de un guion siempre en las unidades y los signos del archivo, se vea el proyecto en las unidades que se vea.
- **RF-37** (no deseado): SI una orden no se puede cumplir, ENTONCES EL SISTEMA dirá por qué y dejará el modelo como estaba.
- **RF-38** (ubicuo): EL SISTEMA nombrará en las órdenes las piezas, los materiales y las copias por su nombre, y los puntos por sus coordenadas reales, y nunca por un puesto en la lista, un número de cara ni un sitio de la pantalla.
- **RF-39** (evento): CUANDO se deshaga o se rehaga un paso, EL SISTEMA dejará el modelo exactamente como estaba, al menos en los últimos 200 pasos.
- **RF-40** (ubicuo): EL SISTEMA admitirá varias órdenes como un solo paso, que se cumple entero o no se cumple.
- **RF-41** (no deseado): SI una orden no cambia nada, ENTONCES EL SISTEMA no dejará ningún paso que deshacer.
- **RF-42** (evento): CUANDO se pida el guion, EL SISTEMA dará en Python todas las órdenes que siguen en pie desde que se creó o se abrió el proyecto, aunque pasen de 200, y repetirlas desde el mismo punto dejará el mismo modelo.
- **RF-62** (ubicuo): EL SISTEMA escribirá en el guion lo que una orden tomó de fuera: las unidades, el autor, la empresa, el día, la huella de cada archivo y de qué proyecto se partía.
- **RF-43** (evento): CUANDO se repita un guion, EL SISTEMA buscará cada archivo en la carpeta o en el proyecto que se le diga, primero por su huella y después por su nombre, y dirá si no es el mismo o si se parte de otro proyecto.
- **RF-44** (ubicuo): EL SISTEMA permitirá crear, abrir, cambiar, comprobar y guardar un proyecto desde Python, sin ventana y con las mismas órdenes.

| Sobre | Órdenes del común |
|---|---|
| El proyecto | Crear, abrir, guardar y guardar con otro nombre, que no se deshacen. Cambiar sus datos, sus unidades y su origen |
| Los archivos | Traer, cambiar por otro, quitar |
| Las piezas | Añadir, cambiar lo que dice su fila, ponerla delante de otra o al final, quitarla |
| Los materiales | Añadir, copiar, cambiar, quitar |
| Los avisos | Darlo por visto, y volver atrás |

### Los avisos

- **RF-45** (ubicuo): EL SISTEMA dará cada aviso con un nombre fijo, su nivel, qué pasa, dónde y cómo seguir, en inglés y en español, también sin ventana.
- **RF-46** (evento): CUANDO se le pida comprobar el modelo, EL SISTEMA hará las comprobaciones de la tabla que impiden o avisan y las que añada el programa, y juntará en uno los avisos de la misma clase, con su cuenta.
- **RF-47** (estado): MIENTRAS haya un aviso que impide calcular, EL SISTEMA dirá que el modelo no se puede calcular.
- **RF-48** (evento): CUANDO se dé por visto un aviso que no impide calcular, EL SISTEMA guardará en el proyecto a qué piezas, materiales o copias se refería y con qué valores, y volverá a avisar si entra otro o cambia alguno.

| Qué se comprueba | Nivel | Cuándo |
|---|---|---|
| Un dato que no es un número entero o decimal completo, o que es infinito. Nunca se recorta | No entra | Al dar la orden |
| Un peso específico negativo | No entra | Al dar la orden |
| Un nombre que no existe. Se dicen los que hay | No entra | Al dar la orden |
| Un archivo vacío | No entra | Al dar la orden |
| Una capa o un cuerpo sin material, o que se ha quedado sin él. En los demás papeles lo dice la 004 o el programa | **Impide** | Al comprobar |
| Una propiedad vacía que el programa necesita, en un material que usa alguna pieza | **Impide** | Al comprobar |
| Una regla o una cara suelta que nombra una pieza que ya no está | **Impide** | Al comprobar |
| Una pieza que venía de una copia que ya no está | **Impide** | Al comprobar |
| Una copia dañada, o un dato que una orden no habría admitido | **Impide** | Al abrir y al comprobar |
| Un dato de otro programa, o de un grupo que no se conoce, que nombra algo que ya no está o que una orden no habría admitido. No llega al cálculo del que está abierto, y desde él no se puede arreglar | Avisa | Al abrir y al comprobar |
| Un peso específico que es cero | Avisa | Al comprobar |
| Un peso saturado menor que el otro: llenar de agua los huecos no puede aligerar el terreno | Avisa | Al comprobar |
| Un material que no usa ninguna pieza | Avisa | Al comprobar |
| Una copia que no usa nadie, y cuánto ocupa | Avisa | Al comprobar |
| Una coordenada a más de 10 000 m del origen en planta: allí se pierde precisión | Avisa | Al comprobar |
| Se ha puesto un origen | Informa | Al dar la orden |
| Lo que se ha puesto al abrir un proyecto antiguo | Informa | Al abrir |
| El proyecto lleva datos de otro programa, o grupos que no se conocen | Informa | Al abrir |

### Lo que se ofrece a los programas

- **RF-49** (ubicuo): EL SISTEMA dejará que un programa añada sus datos, sus órdenes, sus grupos de propiedades y sus avisos, y que diga qué propiedades necesita, sin que el común lo nombre.
- **RF-63** (ubicuo): EL SISTEMA pedirá a cada programa que diga qué es cada dato suyo: un número con su unidad, una coordenada, una pieza, un material, una copia o una regla, para convertirlo, seguirlo y comprobarlo igual que los comunes.
- **RF-50** (ubicuo): EL SISTEMA guardará, deshará y pondrá en el guion lo que añade un programa igual que lo común.
- **RF-51** (ubicuo): EL SISTEMA dará a cada programa una huella del modelo que cambia si cambia algo que llega a su cálculo, también el origen y el orden de las piezas, y que no cambia por un nombre, un color, un comentario, las unidades en que se ve, los datos de otro programa ni por pasar a una versión posterior del formato.
- **RF-52** (ubicuo): EL SISTEMA leerá un proyecto desde la línea de órdenes, en un equipo sin Python, y dirá qué lleva y, de cada programa que tenga datos en él, la misma huella que da Python.
- **RF-53** (no deseado): SI el motor y Python no leen lo mismo de un proyecto, ENTONCES una prueba fallará y dirá en qué se diferencian.

### Los ejemplos

- **RF-54** (ubicuo): EL SISTEMA llevará un proyecto de ejemplo de cada tipo de cálculo, hecho con su guion, y una prueba que lo rehaga, lo guarde, lo abra y compare.
- **RF-55** (no deseado): SI dentro de un proyecto hay algo que no puede ser público, ENTONCES la prueba que busca en el repositorio fallará y dirá dónde.

| Tipo de cálculo | Qué prueba del formato |
|---|---|
| **Estabilidad de un talud** | Terreno traído de un archivo, tres capas, límite y agua. Materiales con un peso y con dos. Coordenadas grandes, con origen |
| **Caída de rocas** | Terreno y dos zonas. Materiales sin peso específico. Datos propios: desde dónde salen las rocas y cuántas |
| **Alcance de una masa** | Terreno y un cuerpo, que es la masa que se mueve. Un grupo de propiedades que no usa nadie más |
| **Tensión y deformación** | Dos capas y un cuerpo. Apoyos puestos con una regla y una carga en una cara suelta. La misma resistencia que el primero |

Los números son inventados y los terrenos salen de una fórmula: sirven para probar el archivo, no un cálculo. Los datos propios de cada tipo son provisionales, y los fija la especificación del programa que los use.

## Tiempo máximo

El modelo: 200 piezas, 50 materiales y 200 reglas, con un terreno de 1 000 000 de triángulos (50 MB) y una nube de 2 000 000 de puntos (64 MB) dentro. Un hilo, en el equipo de [referencia](../../constitution/tech-stack.md#7-sistemas-y-pruebas).

| Qué | Como mucho |
|---|---|
| Abrirlo desde Python, hasta tener el modelo y comprobar que ninguna copia está dañada | 1 s |
| Guardarlo | 2 s |
| Traer un archivo de 64 MB | 0,5 s |
| Dar una orden, deshacer o rehacer un paso | 50 ms |
| Comprobarlo entero | 100 ms |
| Leerlo desde la línea de órdenes | 0,5 s |

Medido en ese equipo el 2027-01-01, con un ensayo de usar y tirar: el texto del modelo se escribe y se lee en 1 ms, y guardar los 114 MB cuesta 0,12 s sin comprimir, 0,56 s comprimiendo poco (quedan 51 MB) y 2,6 s comprimiendo más (34 MB). Abrirlo, con sus copias comprobadas, cuesta 0,43 s.

## Contra qué se comprueba

No hay ningún cálculo de geotecnia. Todo tiene respuesta exacta:

| Qué | Contra qué | Tolerancia |
|---|---|---|
| Guardar y abrir, deshacer, repetir el guion | El modelo de partida | Ninguna |
| Unidades | Las definiciones: 1 ft = 0,3048 m y 1 lbf = 4,4482216152605 N | 10⁻¹² relativo |
| Quitar y poner el origen | La coordenada de partida | 10⁻⁶ m |
| Motor y Python | El uno contra el otro, y los dos contra lo que dice el guion | Ninguna |

El peso específico es siempre el total, con el agua que lleva el terreno. Es el que se usa junto con las presiones de agua (Duncan, Wright y Brandon, 2014, *Soil Strength and Slope Stability*, 2.ª ed., apartado 3.4, p. 27).

### De dónde salen los números

| Número | Por qué |
|---|---|
| 10 000 m para poner un origen | La vista 3D trabaja en precisión simple. A 10 000 m distingue puntos separados 1 mm; a 4 500 000 m, como en unas coordenadas UTM, solo medio metro |
| Kilómetros enteros | Se reconoce a simple vista y se escribe a mano sin error |
| 200 pasos para deshacer | Los mismos que OGR FEM2D |

## Lo prometido a los programas

Casi todo entra como nuevo y nada se quita, así que basta con subir el tercer número: la **0.1.2**, que ya está en desarrollo. Dos cosas sí le llegan a Slip3D cuando suba a ella:

- **Deja de pedir OGR-Core por su cuenta**, porque le llega con el común, también para sus pruebas. Así la etiqueta está escrita en un solo sitio. Mientras no lo cambie, tiene que pedir la misma que el común, como hoy: la v0.2.39.
- **La prueba de lo que no puede ser público**, que ya usa, mira además dentro de los proyectos (RF-55). Hoy, de un archivo así solo avisa de que no puede mirarlo.

| Qué se promete | Dónde |
|---|---|
| El proyecto: crear, abrir, comprobar y guardar | El núcleo |
| El modelo, para leerlo | El núcleo |
| Las órdenes, los pasos y el guion | El núcleo |
| Los avisos y la huella | El núcleo |
| El sitio donde un programa añade lo suyo | El núcleo |
| Los ejemplos | El núcleo |
| Leer un proyecto | El motor. Qué pieza lo hace se decide en el plan: [tecnología](../../constitution/tech-stack.md#las-piezas-del-motor) no la tiene todavía |

**El formato lleva su propio número de versión**, que empieza en 1 y no es el del programa. Sube cada vez que una especificación añade algo al archivo. Con cada subida se guarda un proyecto de la versión anterior, y una prueba lo abre.

## Interfaz

No toca la ventana. Del §3 de la [guía de interfaz](../../constitution/guia-de-interfaz.md) aplica lo que no se ve en pantalla:

- [x] Toda acción se deshace y deja escrita su orden.
- [x] Un campo sin valor está vacío.
- [x] Un aviso dice qué pasa, dónde y qué se puede hacer.
- [x] Un valor que no vale dice por qué, y entre qué límites valdría.
- [x] Cada texto está en inglés y en español.

## Casos límite

- Un proyecto vacío: se guarda y se abre.
- Nombres con tildes, eñes, espacios y signos que Windows no admite en un archivo. Una ñ escrita como lo hace un Mac es la misma ñ. Una carpeta con más de 260 letras.
- Dos archivos distintos que se llaman igual: se guardan los dos, y el segundo recibe otro nombre, que se dice. Dos nombres que solo cambian en las mayúsculas cuentan como iguales. El mismo archivo traído dos veces: se guarda una copia.
- Un archivo de más de 4 GB.
- Una carpeta donde no se puede escribir, y un disco que se llena a mitad.
- El mismo proyecto abierto en dos programas a la vez: el segundo que guarda recibe el aviso de RF-10.
- Deshacer justo después de guardar, deshacer traer un archivo, y deshacer un cambio de unidades.
- Una orden que falla en mitad de un grupo: se deshace el grupo.
- Infinito, «no es un número», «1,5» como texto, y los números más grande y más pequeño que caben.
- Coordenadas negativas: también se bajan al kilómetro entero. Justo 10 000 m: no se pone origen. Una primera pieza cerca del cero y otra en coordenadas UTM: se pone el origen de la segunda y se avisa de la primera.
- Deshacer la orden que puso el origen: se va con ella.
- Un proyecto retocado a mano: con una errata no se abre, y dice en qué línea; con un peso negativo o dos nombres iguales se abre, y no deja calcular.
- Un proyecto preparado para escribir fuera de su carpeta, o que dice llevar menos de lo que lleva: no se abre.
- Quitar una pieza que usan los datos de un programa ausente: se puede, se dice en ese momento, y los datos se conservan.
- Guardar encima del proyecto del que se partió: el guion dice de cuál partía, y al repetirlo se ve que ya no es el mismo.
- Un proyecto guardado por dos programas, uno detrás de otro: la huella de cada uno no cambia si nadie ha tocado lo suyo ni lo común.

## Fuera de alcance

- **Montar el terreno** con la lista, y saber qué caras coge una regla o si se ha quedado sin ninguna (004).
- **Hasta dónde llega una cara suelta**, y a qué distancia del punto guardado deja de ser esa cara (004). Ningún programa la usa antes.
- **Leer lo que llevan dentro los archivos** que se traen: aquí solo se guardan. Terrenos, en la 003; sondeos, en la 004.
- La resistencia (005), el agua y su peso (004), los resultados (008), y la ventana, el panel de avisos y la lista de lo ejecutado (007).
- **La tabla de etapas**: excavar, rellenar, cargar en tal momento. Llega con el programa que la use primero.
- **Enlazar un archivo** en vez de guardarlo dentro. Se puede añadir después.
- Recuperar lo que no se guardó antes de un cierre inesperado: con la ventana (007).
- Avisar de un valor posible pero raro. Hace falta un margen con su fuente, y no lo hay todavía.
- Ver la masa, la velocidad y la energía en otras unidades. En el archivo van en t, m/s y kJ. OGR-Core no las convierte; se le pide cuando un programa las use.
- Abrir modelos 2D, traer materiales de otro proyecto, la biblioteca de materiales, los lotes y el servidor para agentes.
- Dos personas cambiando el mismo proyecto a la vez.

## Criterios de finalización

- Todos los requisitos con su prueba, y todas las pruebas en verde en Windows y en Linux.
- Los tiempos máximos, medidos.
- Los cuatro ejemplos, hechos, y abiertos con el motor sin Python.
- Un documento en `docs/` que explica el formato parte por parte, para quien quiera leer un proyecto sin estos programas.
- [Tecnología](../../constitution/tech-stack.md#8-los-demás-contratos) ya no dice «propuesta» en el archivo del modelo ni en las órdenes, y dice cómo van los materiales: por grupos, y no un bloque por programa. Recoge además las licencias de lo que trae OGR-Core, que van también en `THIRD_PARTY.md`.
- [Convenios](../../constitution/convenios.md) dice las unidades del archivo del modelo y hacia dónde mira una cara.
- Escrito lo que hay que pedir a OGR-Core: que en su lista de quién lo usa conste que ya no es solo para las pruebas. Lo hace una sesión suya.

## Dudas abiertas

Ninguna. Las respuestas de la propietaria del 2027-01-01, sí a todas:

- **El proyecto**: va en un solo archivo. Cada programa tiene su extensión y abre también los de los otros. Si guarda el proyecto de otro, lo hace en el mismo archivo.
- **Los archivos que se traen**: se guarda su nombre y no su carpeta. Se quedan en el proyecto hasta que alguien los quite, y se avisa de los que sobran. Enlazarlos en vez de guardarlos dentro, más adelante.
- **Un proyecto con una copia dañada o un dato imposible** se abre, lo dice y no deja calcular.
- **Dónde va una carga o un apoyo**: con una regla, que puede pedir que las caras miren hacia arriba o hacia abajo, o en una cara suelta.
- **Los materiales**: una propiedad que usan varios programas se escribe una sola vez.
- **Deshacer** vale mientras el programa está abierto, y no se guarda en el proyecto.
- **La tabla de etapas** llega con el programa que la use primero.
- **OGR-Core entra en el programa**, con las bibliotecas que trae: unos 220 MB, 136 de ellos de SciPy, que aquí no hace falta. Al hacer el instalador se mira cómo dejarla fuera. De ahí salen las unidades y, más adelante, los planos y el informe.

## Aclaraciones

Lo que encontró la revisión del 2027-01-01. Se propuso una respuesta a cada punto, y la propietaria las aceptó ese día.

| # | Duda | Respuesta | Dónde |
|---|---|---|---|
| 1 | Si se cambia el nombre de una pieza, ¿cómo la encuentran los datos de un programa que no está? | Cada pieza, material y copia tiene una identidad que no cambia. El nombre es solo para leerlo | RF-60 |
| 2 | ¿Cómo se sabe qué usa un programa ausente, si sus datos no se entienden? | Al lado va escrito qué es cada uno | RF-58 |
| 3 | ¿Con qué versión se escribieron los datos de cada programa? El formato solo decía la suya | Cada programa y cada grupo lleva la suya | RF-58, RF-34 |
| 4 | Un grupo que nace en un programa y después usan dos, ¿cambia de sitio en el archivo? | No, porque el archivo no dice de quién es | RF-34 |
| 5 | ¿En qué unidad va la masa? Es t en el motor y kg en la ventana | En t, como en el motor, para que los dos lean lo mismo | RF-5 |
| 6 | Quien trabaja en libras, ¿escribe los guiones en libras? | No: siempre en las del archivo. Si no, el mismo guion daría otro modelo en otro equipo | RF-61 |
| 7 | ¿Cómo sabe el común qué dato de un programa es una coordenada o una pieza? | Lo dice el programa | RF-63 |
| 8 | Repetido otro día o en otro equipo, el guion daba otro modelo: cambiaban la fecha, el autor y las unidades | Se escriben en el guion | RF-62 |
| 9 | Una regla con dos piezas, ¿coge las caras de las dos o solo las del contacto? | Las del contacto | RF-29 |
| 10 | De 350° a 10°, ¿pasa por el Norte? ¿Qué dirección tiene una cara horizontal? | Sí, pasa. Ninguna | RF-29 |
| 11 | Si se da por visto «3 materiales sin usar» y aparece un cuarto, ¿vuelve a avisar? | Sí | RF-48 |
| 12 | ¿De qué punto sale el origen? ¿Y si lo primero que entra está cerca del cero? | De la esquina suroeste de lo que entra. Se pone la primera vez que haga falta | RF-21 |
| 13 | ¿Qué piezas necesitan material? | Las capas y los cuerpos. De las demás lo dice la 004 o el programa | Los avisos |
| 14 | Una propiedad vacía en un material que no se usa, ¿impide calcular? | No | Los avisos |
| 15 | Un material que solo lleva el peso saturado, ¿lo usa también por encima del agua? | No: falta el otro | RF-35 |
| 16 | Al abrir un proyecto antiguo, ¿se rellenan las propiedades que no tenía? | Nunca. Lo demás que se ponga queda escrito en el proyecto | RF-6, RF-33 |
| 17 | Si sube la versión del formato, ¿se dan por desfasados los resultados guardados? | No: la huella no cambia por eso | RF-51 |
| 18 | ¿Dónde se eligen las unidades y el autor de los proyectos nuevos, si el núcleo no tiene ventana ni preferencias? | En la ventana, con la 007. El núcleo usa los que le den | RF-18 |
| 19 | El mismo texto siempre, ¿también si lo guarda otra versión del programa? | Sí, menos donde dice quién lo guardó | RF-3 |
| 20 | Si solo se deshacen 200 pasos, ¿el guion se corta ahí? | No, los lleva todos | RF-42 |
| 21 | Si lo que está mal es un dato de un programa que no está abierto, ¿impide calcular al que sí lo está? Salió al programar la comprobación, y la propietaria lo decidió el 2027-01-01 | No: avisa y deja calcular. El programa al que pertenece no calcula hasta que se arregle | RF-31, RF-57 |

# Principios

> Aprobado por la propietaria el 2026-12-30.

Valen para el común y para los cuatro programas, que los enlazan y no los copian. Toda especificación, todo plan y toda tarea los cumple. Si una tarea no puede cumplir alguno, se para y se pregunta.

## El trabajo

1. **La especificación manda.** No se escribe código que no esté en una especificación aprobada. Un cambio empieza por ella. Lo que no se sabe se marca `[NECESITA ACLARACIÓN: …]` y se pregunta.

2. **Nada se inventa.** Cada método lleva su referencia publicada. Cada resultado se valida contra algo externo: una solución analítica, un ensayo o un caso publicado. Nunca contra lo que imprime el propio código, porque eso consagra el error. Lo que da un programa comercial es una comparación, no un valor esperado. Si no hay referencia, se dice en la especificación y en la prueba.

3. **Las pruebas son la puerta.** Una tarea termina con todas las pruebas en verde. Cada ley de resistencia y cada elemento tiene además una versión de referencia en Python, escrita aparte, contra la que se comprueba la de Rust punto a punto.

## El común y los programas

4. **El común no nombra a ningún programa.** Ni el motor, ni el núcleo, ni la interfaz saben cuáles existen. Ofrecen sitios donde engancharse: qué órdenes añade un programa, qué vistas pone, qué bloque guarda en el archivo.

5. **Lo que el común promete, lo cumple o lo avisa.** Lo que un programa puede usar está en una lista. Quitar o cambiar algo de ella pide número de versión nuevo y una línea en el registro de cambios. Lo que no está en la lista puede cambiar sin avisar, y un programa no lo usa.

6. **No se copia código del común en un programa**, ni «de momento». Si falta algo, se pide aquí. Que dos cosas se llamen igual no las hace comunes: el material se llama igual en los cuatro programas, y sus propiedades son otras.

7. **Las capas no se saltan.** El motor no sabe que existe Python fuera de su puerta. El núcleo no importa Qt. Ningún programa usa otro. **Una prueba lo vigila desde el primer día**, aquí y en cada programa. El detalle, en [tecnología](tech-stack.md#3-las-capas).

## El cálculo

8. **Todo el cálculo va en Rust.** Lo que se recorre elemento a elemento, columna a columna, triángulo a triángulo o roca a roca, va en el motor. Python no lleva ningún bucle de ese tamaño: llama al motor una vez por operación grande.

9. **Cada cálculo tiene un tiempo máximo.** Toda especificación de motor o de vista dice cuánto puede tardar con un modelo de tamaño dado, y **otra prueba lo vigila**. Un cálculo que da el resultado correcto y se pasa de tiempo no está terminado.

10. **Un solo convenio** de signos, componentes, unidades y ejes, escrito en [convenios](convenios.md). La conversión a lo que ve quien usa el programa se hace en un único sitio.

11. **El modelo no dice con qué método se resuelve.** El método es una opción de cálculo de cada fase, y no una propiedad del material ni de la malla. El mismo modelo se puede resolver de dos maneras y comparar. Los resultados sí dicen siempre con cuál se calcularon.

12. **En 3D los métodos explícitos sí se hacen.** En los programas 2D se decidió no abrirlos ([regla TRA-01 de OGR FEM2D](https://github.com/samuelsl27/OGR-FEM2D/blob/fea2c017b58e08c104125bb1ca296a0c92ef2082/spec/pendientes.md?plain=1#L1555), 2026-12-17), por estar fuera del alcance de un programa implícito. **Esa decisión no vale aquí**: el cálculo explícito es parte de OGR FEM3D, y las partículas y los bloques que se mueven, de OGR Move.

## Quien usa el programa

13. **Lo que decide un resultado se ve junto al resultado**: las hipótesis, los avisos y si convergió. Las propiedades del terreno nacen vacías, y sin ellas no se calcula. Si el modelo cambia, los resultados anteriores se quedan a la vista y se marcan como desfasados. Un aviso que se da por visto queda escrito en lo que se exporta.

14. **Ninguna opción puede no hacer nada.** Toda opción lleva una prueba que demuestra que cambia el resultado.

15. **La ventana manda órdenes.** Toda acción que cambia el modelo es una orden con nombre y parámetros. De ahí salen deshacer, el historial, el guion que se puede copiar y la API. La orden guarda lo que se quiso hacer y no dónde estaba el ratón.

16. **La interfaz respeta a quien la usa** ([guía de interfaz](guia-de-interfaz.md)): deshacer antes que preguntar, nada apagado sin decir por qué, nada engañoso.

17. **Los datos son de quien los hace.** Formatos abiertos y legibles. Sin telemetría. El programa no llama a la red por su cuenta: solo cuando se le pide algo que está fuera, como el terreno de un mapa de internet, y dice a dónde va.

## Lo que se publica

18. **Nada que no pueda ser público**, desde el primer commit. Los repositorios nacen en privado, y el día que se abran se verá todo su historial, también lo borrado. No aparecen, ni en los archivos ni en los mensajes ni en las ramas:

    - nombres de empresas o de programas comerciales de geotecnia. Se escribe «el programa de referencia», y las fórmulas se citan por su fuente científica;
    - rutas de un ordenador, correos o datos personales. El nombre del autor va solo donde se dice quién es el autor;
    - texto, figuras o rutas del material de referencia, que está fuera.

    Se busca antes de cada subida. La especificación 001 convierte esa búsqueda en una prueba.

19. **Idioma.** Código y API, en inglés. Interfaz, en inglés y español. Especificaciones y documentos de trabajo, en español. El `README`, en los dos.

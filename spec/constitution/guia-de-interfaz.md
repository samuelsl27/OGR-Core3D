# Guía de interfaz

> Aprobado por la propietaria el 2026-12-30. Es la única: sustituye a las cuatro que había, una por programa, que solo cambiaban en el título.

La consulta quien especifica, dibuja o revisa una pantalla, un diálogo, un menú o un mensaje. Vale para el común y para los cuatro programas, que la enlazan y no la copian.

## 1. La estética es la de la suite

Qt 6 y el aspecto de QGIS, como en los programas 2D y de bloques. Quien sabe usar un programa de la suite sabe moverse por este. Se mantiene aunque algún día la ventana se reescriba en otro lenguaje.

Las piezas comunes salen de [OGR-GUI](https://github.com/samuelsl27/OGR-GUI): temas, buscador, tablas, números, leyenda y gráficas. No se rehacen aquí.

## 2. Lo aprobado

La propietaria aceptó esto el 2026-12-30. Una especificación lo desarrolla, y no lo cambia sin preguntar.

### Construir el modelo

1. **El modelo es una lista de piezas** que el programa monta y rehace solo. No se corta ni se funde a mano.
2. **La misma lista en los cuatro programas.** Move y MoveBlock usan menos piezas.
3. **Si dos cuerpos se pisan, manda el que está más arriba** en la lista.
4. **El límite del modelo se calcula solo**, con una regla a la vista que se puede cambiar.
5. **La reparación llega ya calculada, y solo entra cuando se acepta.** Reparar cambia los triángulos, y puede cambiar el resultado.
6. **Los trozos pequeños de otro material los decide una persona.** El programa los enseña y no los borra.
7. **Una superficie se simplifica diciendo cuántos centímetros puede cambiar**, y no cuántos triángulos quedan.

### La ventana

8. **La misma ventana en los cuatro**, con cinco pestañas en el orden del trabajo.
9. **Una sola tabla de etapas** para excavar, rellenar, sostener, cargar y bajar el agua.
10. **Los resultados salen en la misma ventana**, sobre el modelo.
11. **Al elegir con un rectángulo se coge, de partida, solo lo que se ve.**
12. **F9 calcula.**

### Los resultados

13. **Si el modelo cambia, los resultados anteriores se quedan a la vista, marcados como desfasados.**
14. **Un aviso que se da por visto queda escrito en lo que se exporta.**
15. **Las propiedades del terreno nacen vacías**, y sin ellas no se calcula.

El reparto de la ventana, los nombres de las pestañas y lo que hace cada fila de la lista son todavía una propuesta. El prototipo de la lista ya está hecho, y se cierran con lo que ha enseñado, en las especificaciones 004 y 007 de la [hoja de ruta](roadmap.md).

## 3. Lo que se comprueba en cada pieza

Es el punto de partida. Se completa con la especificación de la ventana.

| Pieza | Se comprueba |
|---|---|
| **Una acción** | Está en un menú y en el buscador. Se deshace. Deja escrita su orden |
| **Algo apagado** | Dice por qué y qué falta para encenderlo |
| **Un campo** | Enseña la unidad. Admite coma y punto. Si el valor no vale, lo dice al lado del campo, con el intervalo que vale |
| **Un campo sin valor** | Vacío, y no un cero ni un valor de fábrica que parezca elegido |
| **Una tabla** | Se pega desde una hoja de cálculo y se copia hacia ella |
| **Un aviso** | Dice qué pasa, dónde y qué se puede hacer. Lleva al sitio al pulsarlo |
| **Algo que borra** | Se puede deshacer. Se pregunta solo si no se puede |
| **Un cálculo largo** | Enseña por dónde va, se puede parar y deja seguir usando la ventana |
| **La vista 3D** | Se ve el eje vertical, la escala y qué está oculto. Elegir algo tapado no pasa sin avisar |
| **Un resultado** | Lleva unidad, convenio de signos, método y si convergió |
| **Un color** | No es lo único que distingue dos cosas |
| **Un texto** | Está en inglés y en español, y cabe en los dos |

## 4. Fuentes

Se miran antes de diseñar o revisar. Se enlazan y se aplican; su texto no se copia.

| Fuente | Enlace |
|---|---|
| Laws of UX | https://lawsofux.com/articles/ |
| Fluent 2 | https://fluent2.microsoft.design/ |
| Checklist Design | https://www.checklist.design/ |
| Autodesk HIG | https://github.com/Autodesk/hig |
| Humane by Design | https://humanebydesign.com/ |
| Growth.Design, psicología | https://growth.design/psychology |
| GoodUI | https://goodui.org/ |
| Deceptive Patterns | https://deceptive.design/ |

La última es un catálogo de engaños: lo que **nunca** se hace.

Las guías de los programas de bloques y la lista de comprobación de OGR-GUI ya aplican estas fuentes. Se parte de ellas.

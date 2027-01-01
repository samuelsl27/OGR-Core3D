# Convenios

> Aprobado por la propietaria el 2026-12-30. El 2027-01-01 aprobó dos adiciones, con el plan de la 002: hacia dónde mira una cara (§2) y las unidades del archivo del modelo (§5).

Los signos, las componentes, las unidades y los ejes del común y de los cuatro programas. Se escriben una vez, aquí; cada programa enlaza a este documento y no lo copia. Un cálculo con el signo cambiado no falla: da un número razonable y equivocado.

Donde OGR FEM2D ya tiene un convenio, se copia, y la columna «De dónde» enlaza la línea exacta. **Nuevo** quiere decir que en FEM2D no existe porque es 2D. **Extendido**, que se ha llevado a 3D algo que allí está en 2D.

## 1. Dos convenios, y un solo sitio donde se cambia de uno a otro

- **Dentro**, en el motor y en el archivo de resultados: tracción positiva, como en mecánica de medios continuos.
- **Fuera**, en la ventana, el archivo del modelo, las tablas y el informe: compresión positiva, como en geotecnia.

La conversión se hace en **un único módulo del común**, y en ningún otro sitio, como en [FEM2D][conv]. En el archivo de resultados va escrito qué signo lleva.

## 2. Ejes y orientaciones

| Qué | Convenio | De dónde |
|---|---|---|
| Ejes | x hacia el Este, y hacia el Norte, **z hacia arriba**; dextrógiros | [Programas de bloques][blk-ejes] |
| Gravedad | Según −z | Extendido: en [FEM2D][grav], según −y |
| Plano | Buzamiento, de 0° a 90°, y dirección de buzamiento, de 0° a 360° desde el Norte y en sentido horario | [Programas de bloques][blk-or] |
| Normal de un plano | Unitaria y hacia arriba: (sen β·sen α, sen β·cos α, cos β), con β el buzamiento y α su dirección | [Programas de bloques][blk-or] |
| Línea | *Trend*, de 0° a 360° desde el Norte y en sentido horario, y *plunge*, positivo hacia abajo | [Programas de bloques][blk-or] |
| Normal del terreno | Hacia el aire. Los vértices de cada triángulo van en sentido antihorario vistos desde el aire | Nuevo |
| Hacia dónde mira una cara de una pieza | Hacia el aire o hacia el hueco. Si no los hay, hacia fuera de su pieza, y entre dos piezas, de la primera a la segunda. El techo de una excavación mira hacia abajo, y su suelo, hacia arriba | Nuevo |
| Coordenadas grandes | El proyecto guarda un origen. El motor trabaja con *coordenada real − origen*. En pantalla y en lo que se exporta se ven las reales | Nuevo |

## 3. Tensión, deformación y agua, dentro del motor

| Qué | Convenio | De dónde |
|---|---|---|
| Signo de la tensión | **Tracción positiva** | [FEM2D][signo] |
| Orden de las componentes | **xx, yy, zz, xy, yz, zx** | Extendido: en FEM2D, [xx, yy, zz, xy][signo]. Las cuatro primeras coinciden |
| Deformación | Alargamiento positivo. Las tres últimas son angulares: γ = 2ε | Extendido, de [FEM2D][gamma] |
| Presión de agua, p | **Positiva en compresión**. Negativa es succión | [FEM2D][agua] |
| Tensión efectiva | σ = σ′ − p·m, con m = (1, 1, 1, 0, 0, 0) | Extendido, de [FEM2D][agua] |
| Qué tensión se guarda y se pasa | **La efectiva**, y la presión al lado | [FEM2D][agua] |
| Presión total o de exceso | La que se guarda y se pasa a otro programa es **la total**. El exceso, si lo hay, va además en un campo propio con su nombre | FEM2D la calcula como [fase + exceso][exceso]. Lo de pasar la total es nuevo |
| Cargas y desplazamientos impuestos | En totales: el estado al final de la fase, y no lo que la fase añade | [FEM2D][grav] |

En un contacto, una junta o la base de una columna:

| Qué | Dentro | De dónde |
|---|---|---|
| Tensión normal | Tracción positiva | [FEM2D][juntas], en juntas. En la base de una columna es nuevo |
| Salto normal | Positivo al abrirse | [FEM2D][juntas] |

## 4. Lo que ve quien usa el programa

| Qué | Fuera |
|---|---|
| Tensión, y tensión normal en un contacto | **Compresión positiva**. Cambian de signo todas las componentes, también las tangenciales, para que las direcciones principales no se muevan |
| Deformación | Acortamiento positivo |
| Presión de agua | Igual que dentro |
| Desplazamiento y velocidad | Igual que dentro: según +x, +y, +z |
| Carga normal a una cara | Positiva si empuja contra el terreno |
| Axil de un revestimiento, una losa o un pilote | Compresión positiva |
| Axil de un bulón o un anclaje | Tracción positiva |

Es lo que hace [FEM2D][conv]. Losas, pilotes y anclajes son extensión: allí hay revestimientos y bulones.

## 5. Unidades

| Qué | Dentro del motor | De dónde |
|---|---|---|
| Longitud, fuerza, tensión, tiempo | m, kN, kPa, s | [FEM2D][din] |
| Masa | **t**, para que kN = t·m/s² | [FEM2D][din] |
| Energía | kJ, que es kN·m | Nuevo; se deduce de lo anterior |
| Ángulos | Radianes en el motor; grados en el modelo y en la ventana | [FEM2D][gamma] |
| Gravedad | 9,81 m/s² | [FEM2D][g] |
| Peso específico del agua | 9,81 kN/m³ de partida; se puede cambiar | [FEM2D][gw] |
| Una aceleración escrita en «g» | 1 g = 9,80665 m/s² | [FEM2D][g665] |

Las dos últimas filas no se contradicen: 9,81 es la gravedad con la que se calcula, y 9,80665 lo que vale la unidad «g» de un registro sísmico.

**En el archivo del modelo, las mismas que dentro del motor, salvo los ángulos, que van en grados.** Van escritas en él, y son siempre esas, se vea el proyecto en las unidades que se vea.

Una roca de 500 kg entra en el motor como 0,5 t. Quien usa el programa la ve en kg.

## 6. De una sección 2D al 3D

La trampa es que **la y de un programa 2D es la z de aquí**. Para una sección que corre según +x:

| En 2D | En 3D |
|---|---|
| (x, y) | (x, z) |
| z, fuera del plano | −y |
| σxx | σxx |
| σyy, la vertical | σzz |
| σzz, fuera del plano | σyy |
| τxy | σzx |

Las tres primeras tensiones cambian de sitio, y ninguna cambia de signo.

**Ejemplo.** En 2D, dentro del motor: (xx, yy, zz, xy) = (−10, −20, −12, 3) kPa. En 3D: (xx, yy, zz, xy, yz, zx) = **(−10, −12, −20, 0, 0, 3)** kPa. Quien usa el programa ve una tensión vertical de 20 kPa, en compresión.

Con una sección en otra dirección, primero esto y después el giro alrededor de z.

## 7. Al dibujar

El visor que se propone, VTK, guarda los tensores simétricos en este mismo orden: xx, yy, zz, xy, yz, zx (comprobado con la versión 9.7.2). La tensión se le pasa sin reordenar. **La deformación no**: el visor espera ε, no γ, en las tres últimas. Si se le pasa γ, las direcciones principales salen mal. Lo resuelve la especificación de resultados.

## 8. Lo que falta por fijar

| Qué | Dónde |
|---|---|
| Numeración de los nudos del tetraedro de 10 nudos | Especificación de resultados, antes de que nadie escriba una malla |
| Un archivo de ejemplo de cada cosa que pasa de un programa a otro, que sirva de prueba en los dos lados | La especificación de cada paso |
| Signo de momentos y cortantes en estructuras | Especificación de las estructuras de FEM3D |

[conv]: https://github.com/samuelsl27/OGR-FEM2D/blob/fea2c017b58e08c104125bb1ca296a0c92ef2082/ogr_fem2d/model/conventions.py#L3-L33
[signo]: https://github.com/samuelsl27/OGR-FEM2D/blob/fea2c017b58e08c104125bb1ca296a0c92ef2082/docs/motor/entrada.md?plain=1#L15-L16
[grav]: https://github.com/samuelsl27/OGR-FEM2D/blob/fea2c017b58e08c104125bb1ca296a0c92ef2082/docs/motor/entrada.md?plain=1#L18-L19
[gamma]: https://github.com/samuelsl27/OGR-FEM2D/blob/fea2c017b58e08c104125bb1ca296a0c92ef2082/docs/motor/leyes.md?plain=1#L18-L21
[agua]: https://github.com/samuelsl27/OGR-FEM2D/blob/fea2c017b58e08c104125bb1ca296a0c92ef2082/docs/motor/agua.md?plain=1#L11-L22
[exceso]: https://github.com/samuelsl27/OGR-FEM2D/blob/fea2c017b58e08c104125bb1ca296a0c92ef2082/docs/motor/consolidacion.md?plain=1#L15-L17
[juntas]: https://github.com/samuelsl27/OGR-FEM2D/blob/fea2c017b58e08c104125bb1ca296a0c92ef2082/docs/motor/juntas.md?plain=1#L17-L19
[din]: https://github.com/samuelsl27/OGR-FEM2D/blob/fea2c017b58e08c104125bb1ca296a0c92ef2082/docs/motor/dinamico.md?plain=1#L11-L13
[g]: https://github.com/samuelsl27/OGR-FEM2D/blob/fea2c017b58e08c104125bb1ca296a0c92ef2082/ogr_fem2d/engine/dynamic.py#L32
[gw]: https://github.com/samuelsl27/OGR-FEM2D/blob/fea2c017b58e08c104125bb1ca296a0c92ef2082/ogr_fem2d/model/model.py#L764
[g665]: https://github.com/samuelsl27/OGR-FEM2D/blob/fea2c017b58e08c104125bb1ca296a0c92ef2082/ogr_fem2d/model/dynamic.py#L50
[blk-ejes]: https://github.com/samuelsl27/OGR-CoreBlock/blob/468765f999aae115c5ca0993d35ce5a8b323351c/ogr_coreblock/orientation/conventions.py#L6-L7
[blk-or]: https://github.com/samuelsl27/OGR-CoreBlock/blob/468765f999aae115c5ca0993d35ce5a8b323351c/spec/completed/002-orientaciones-y-planos/spec.md?plain=1#L81-L95

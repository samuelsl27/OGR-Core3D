# Registro de cambios

Una parte por versión, la más nueva arriba. Mientras no sale, lleva «en desarrollo» en lugar de la fecha.

Lo que un programa puede usar de este repositorio está en [`promised.toml`](core/ogr3d_core/promised.toml). Hasta la 1.0, quitar o cambiar algo de esa lista sube el segundo número de la versión; lo demás, el tercero. Todo cambio de la lista se dice aquí con su nombre entero, y si se quita o se cambia algo, con «**Qué hay que hacer:**» y lo que le toca a cada programa. Una prueba lo comprueba contra la última etiqueta.

## 0.1.2 (en desarrollo)

- El núcleo pide OGR-Core, por su etiqueta, para las unidades. Hasta ahora solo lo usaban las pruebas. Llega con el núcleo a cada programa, también para sus pruebas, así que conviene que los programas **dejen de pedirlo por su cuenta**: si uno pide otra etiqueta, `pip` no lo instala. Para instalar los paquetes de una versión hace falta tener git.
- Una pieza nueva de Rust, `ogr3d-model`, para el modelo escrito: `ogr3d_model::PIECE`. Lleva la descripción de lo que puede haber en un proyecto, `ogr3d_model::FORMAT`, y Python la recibe de ella con `ogr3d_engine.model_format`.
- La huella del código de una pieza del motor cuenta también los `.json` de su `src`. La de una pieza que no los lleva no cambia.
- Los avisos, `ogr3d_core.notices`. Cada uno lleva un nombre que no cambia, su nivel, qué pasa, dónde y cómo seguir, en inglés y en español, y se lee sin ventana: `ogr3d_core.notices.Notice`, `ogr3d_core.notices.Notice.text`, `ogr3d_core.notices.Level` y `ogr3d_core.notices.Level.text`. Se escriben con `ogr3d_core.notices.Wording`, `ogr3d_core.notices.Wording.notice`, `ogr3d_core.notices.Words` y `ogr3d_core.notices.Amount`. Lo que no se admite sale como `ogr3d_core.notices.Refused`.
- Las clases de datos, `ogr3d_core.kinds`, con las que un programa dice qué es cada cosa que guarda: `ogr3d_core.kinds.Kind`, que se hace con `ogr3d_core.kinds.number`, `ogr3d_core.kinds.whole`, `ogr3d_core.kinds.yes_no`, `ogr3d_core.kinds.text`, `ogr3d_core.kinds.choice`, `ogr3d_core.kinds.color` y `ogr3d_core.kinds.day`. Las que señalan algo o llevan otras dentro son `ogr3d_core.kinds.point`, `ogr3d_core.kinds.piece`, `ogr3d_core.kinds.material`, `ogr3d_core.kinds.file`, `ogr3d_core.kinds.faces`, `ogr3d_core.kinds.many` y `ogr3d_core.kinds.record`. Lo que se lee de ellas: `ogr3d_core.kinds.Rule`, `ogr3d_core.kinds.Face` y `ogr3d_core.kinds.Record`.
- El modelo, para leerlo: `ogr3d_core.model.Model`, con `ogr3d_core.model.Project`, `ogr3d_core.model.Piece`, `ogr3d_core.model.Material`, `ogr3d_core.model.File`, `ogr3d_core.model.Last`, `ogr3d_core.model.Gone`, `ogr3d_core.model.Group`, `ogr3d_core.model.Program`, `ogr3d_core.model.Accepted`, `ogr3d_core.model.AcceptedAbout` y `ogr3d_core.model.Assumed`. No se modifica nunca. `ogr3d_core.model.find` da una pieza, un material o una copia por su identidad, y `ogr3d_core.model.weights`, qué peso específico vale encima y debajo del agua: `ogr3d_core.model.Weights`. `ogr3d_core.model.local` quita el origen a un punto, para dárselo al motor, y `ogr3d_core.model.real` se lo devuelve.
- El proyecto, `ogr3d_core.project.Project`, que se hace con `ogr3d_core.project.new` y con lo que el programa dice de sí mismo, `ogr3d_core.addon.Addon`. `ogr3d_core.project.Project.model` da el modelo. Solo cambia con órdenes, `ogr3d_core.project.Project.do`; varias en un solo paso, con `ogr3d_core.project.Project.step`. Cada paso se deshace y se rehace: `ogr3d_core.project.Project.undo` y `ogr3d_core.project.Project.redo`. `ogr3d_core.project.Project.copy_of` dice dónde está la copia de un archivo, para leerla, y `ogr3d_core.project.Project.is_same`, si otro archivo es el mismo. Al acabar, `ogr3d_core.project.Project.close`.
- Lo que un programa añade a un proyecto, que se dice en `ogr3d_core.addon.Addon`. Sus datos, con `ogr3d_core.addon.Shape`, que dice qué es cada uno, en qué versión están y cómo se pasan los de una anterior; `ogr3d_core.addon.Addon.kept` da los de un modelo, y `ogr3d_core.project.Project.data`, los del proyecto abierto. Sus órdenes, con `ogr3d_core.addon.Order`, que se dan, se deshacen y se guardan como las comunes y empiezan por el nombre del programa. Sus grupos de propiedades, que se escriben con la orden `material.` y el nombre del grupo. Qué propiedades necesita para calcular. Y sus avisos, que salen con los demás. Unos datos de una versión posterior, o un grupo que se llama igual y no es el mismo, no se abren. Lo que esté mal en los datos de otro programa avisa, y no impide calcular.
- Guardar un proyecto en un solo archivo, con `ogr3d_core.project.Project.save`, y abrirlo, con `ogr3d_core.project.open`, también el que hizo otro programa. Es un ZIP con el modelo en texto y una copia de cada archivo traído. `ogr3d_core.project.Project.path` dice dónde está. Guardar no pisa otro archivo, ni el suyo si algo lo ha cambiado desde entonces, hasta que se le confirma; y si falla, lo que había queda como estaba. Un proyecto con una copia dañada se abre y dice cuál es; uno cortado, con algo que no se conoce o preparado para hacer daño, no se abre.
- Comprobar un modelo, con `ogr3d_core.project.Project.check`. Da lo que hay que resolver antes de calcular y lo que conviene mirar, `ogr3d_core.project.Check`, y `ogr3d_core.project.Check.ready` dice si ya se puede. Los avisos de la misma clase van en uno, con su cuenta. Un aviso de un programa puede llevar su texto para cuando son varios, y lo que ocupa un archivo se dice con `ogr3d_core.notices.Size`. Un aviso que no impide calcular se puede dar por visto, y vuelve a salir si se refiere a algo más o si cambia un valor.
- Las órdenes comunes: `project.set`, `project.units`, `project.origin`, `file.bring`, `file.change`, `file.remove`, `material.add`, `material.copy`, `material.set`, `material.remove`, `piece.add`, `piece.set`, `piece.move`, `piece.remove`, `notice.accept` y `notice.restore`.
- Las unidades en que se ve un proyecto, que son las seis de OGR-Core: `ogr3d_core.units.SYSTEMS`. Un número se convierte con `ogr3d_core.units.seen` y vuelve con `ogr3d_core.units.kept`; su etiqueta la da `ogr3d_core.units.label`. La masa, la velocidad y la energía se ven siempre en t, m/s y kJ.

## 0.1.1 (2026-12-31)

- En Windows, el botón de la barra de tareas lleva el nombre del programa, y no «Python». Si se ancla, vuelve a abrir el programa. Los programas no tienen que cambiar nada.

**Probado.** En Windows 11, todas las pruebas, también las de tiempo, y el nombre leído en la barra con un programa abierto. En las máquinas de GitHub, todas menos las de tiempo, en Windows, en Linux (Ubuntu 22.04) y en Mac (macOS 15).

**Sin probar.** Anclarlo con el ratón. Si la orden que abre el programa pasa de 255 letras, Windows no la admite: se abre igual, y en la barra se sigue llamando «Python».

## 0.1.0 (2026-12-31)

La primera. Todo lo que promete es nuevo, así que ningún programa tiene que cambiar nada.

- El motor, `ogr3d_engine`: su versión, sus piezas y una operación de prueba, que se quitará cuando haya una de verdad.
- El núcleo, `ogr3d_core`: la versión, la lista de lo prometido, comprobar que un motor es el esperado, saber si este repositorio está enlazado, y lo que cada repositorio comprueba de sí mismo.
- La ventana, `ogr3d_gui`: los datos de un programa y abrirla, con sus menús, los dos idiomas, los dos temas, «Acerca de» y el aviso de un motor que falta o no es el esperado. También lo que necesita un programa para probar la suya.
- Las piezas de Rust que puede usar el motor de un programa: `ogr3d-base`, `ogr3d-terrain` y `ogr3d-door`, que es para su puerta a Python.

**Probado.** En Windows 11, todas las pruebas, también las de tiempo, y la ventana a la vista. En las máquinas de GitHub, todas menos las de tiempo, en Windows, en Linux (Ubuntu 22.04) y en Mac (macOS 15, con procesador de Apple); la ventana, en capturas hechas en Linux. En Mac pasan, aunque no se promete.

**Sin probar.** Un Linux con su escritorio, Debian 12 y la ventana en Mac.

# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""The texts of the core in Spanish. The window adds them to its own."""
from __future__ import annotations

__all__: list[str] = []  # for this repository only: not promised

ES = {
    "Not admitted": "No se admite",
    "It has to be solved before calculating": "Hay que resolverlo antes de calcular",
    "Warning": "Aviso",
    "Information": "Información",

    # a value that cannot go where it is given
    "{value} is not a number.": "{value} no es un número.",
    "Write it without quotes, and with a point for the decimals. It can be {limits}.":
        "Escríbelo sin comillas y con un punto para los decimales. Puede ser {limits}.",
    "{value} is not a number to calculate with.": "{value} no es un número con el que se pueda calcular.",
    "It can be {limits}.": "Puede ser {limits}.",
    "{value} is not a whole number.": "{value} no es un número entero.",
    "{value} is not valid.": "{value} no vale.",
    "{value} is not yes or no.": "{value} no es un sí ni un no.",
    "It can be True or False.": "Puede ser True o False.",
    "{value} is not a text.": "{value} no es un texto.",
    "Write it between quotes.": "Escríbelo entre comillas.",
    "It has a line break, or a sign that cannot be seen.": "Lleva un salto de línea o un signo que no se ve.",
    "Write it again without it.": "Escríbelo otra vez sin él.",
    "{value} is not one of the options.": "{value} no es una de las opciones.",
    "It can be: {options}.": "Puede ser: {options}.",
    "{value} is not a color.": "{value} no es un color.",
    "Write it like #b5835a.": "Escríbelo como #b5835a.",
    "{value} is not a day.": "{value} no es un día.",
    "Write the year, the month and the day, like 2027-01-01.": "Escribe el año, el mes y el día, como 2027-01-01.",
    "{value} is not a point.": "{value} no es un punto.",
    "Write its coordinates, in metres and in this order: {names}.":
        "Escribe sus coordenadas, en metros y en este orden: {names}.",
    "{value} is not a first value and a last one.": "{value} no es un primer valor y un último.",
    "Write two numbers, like (60, 90).": "Escribe dos números, como (60, 90).",
    "{low} is greater than {high}.": "{low} es mayor que {high}.",
    "Write the smaller one first.": "Escribe primero el menor.",
    "{value} is not a list.": "{value} no es una lista.",
    "Write it between square brackets, also if there is only one.": "Escríbela entre corchetes, también si solo hay uno.",
    "There are {count}.": "Hay {count}.",
    "There can be {limits}.": "Puede haber {limits}.",
    "{value} does not say what each datum is.": "{value} no dice qué es cada dato.",
    "Write each one with its name: {names}.": "Escribe cada uno con su nombre: {names}.",
    "There is no {name} here.": "Aquí no hay {name}.",
    "It can have: {names}.": "Puede llevar: {names}.",
    "It is missing.": "Falta.",
    "It has to be given.": "Hay que darlo.",
    "It is the same piece twice.": "Es la misma pieza dos veces.",
    "For all its faces, name it once. For a contact, name two that are different.":
        "Para todas sus caras, nómbrala una vez. Para un contacto, nombra dos distintas.",
    "{value} does not name anything of this kind.": "{value} no nombra nada de esta clase.",
    "It is not known what this is: {value}.": "No se sabe qué es esto: {value}.",
    "The project is damaged, or has been changed outside the program. Look for an earlier copy.":
        "El proyecto está dañado, o se ha cambiado fuera del programa. Busca una copia anterior.",

    "It has half a letter, and cannot be saved.": "Lleva media letra, y no se puede guardar.",
    "Write it again.": "Escríbelo otra vez.",

    # a text that is not a model
    "It is not a project of these programs.": "No es un proyecto de estos programas.",
    "Look for another file.": "Busca otro archivo.",
    "It is in version {found} of the format, and here they are read up to version {known}.":
        "Está en la versión {found} del formato, y aquí se leen hasta la {known}.",
    "It was saved with {who}: open it with that version or a later one.":
        "Se guardó con {who}: ábrelo con esa versión o con una posterior.",
    "a later version": "una versión posterior",
    "It is not well written.": "No está bien escrito.",
    "{value} is not a number that can be read.": "{value} no es un número que se pueda leer.",
    "{name} is written twice.": "{name} está escrito dos veces.",
    "{value} is not what it has to be: {right}.": "{value} no es lo que tiene que ser: {right}.",
    "{value} is not the stamp of a file.": "{value} no es la huella de un archivo.",
    "{value} does not say the name of each thing.": "{value} no dice el nombre de cada cosa.",
    "The project does not say what this group has.": "El proyecto no dice qué lleva este grupo.",
    "{identity} is also the identity of another one.": "{identity} es también la identidad de otro.",
    "It is {last}, and there is already {identity}.": "Es {last}, y ya hay {identity}.",

    "{value} is not where the copy of this file can be.": "{value} no es donde puede estar la copia de este archivo.",
    "It is not whole: its end is missing.": "No está entero: le falta el final.",
    "It was not copied or downloaded to the end. Copy it again, or look for an earlier copy.":
        "No se copió o no se descargó hasta el final. Vuelve a copiarlo, o busca una copia anterior.",
    "It is not packed as it has to be: {name}.": "No está empaquetado como debe: {name}.",
    "It has something inside that is not of a project: {name}.": "Lleva dentro algo que no es de un proyecto: {name}.",
    "If you have packed it yourself, take that out. If not, do not trust it.":
        "Si lo has empaquetado tú, quítalo. Si no, no te fíes de él.",
    "The text of its model is too long to be read.": "El texto de su modelo es demasiado largo para leerlo.",

    "The project was of an earlier version and did not say it.":
        "El proyecto era de una versión anterior y no lo decía.",
    "It has been put as {value}. Look whether it is right.": "Se ha puesto {value}. Mira si es correcto.",

    # an order that cannot be done
    "There is no order called {name}.": "No hay ninguna orden que se llame {name}.",
    "There are: {names}.": "Hay: {names}.",
    "There is none called {name}.": "No hay ninguno que se llame {name}.",
    "There are {count}. The first ones are: {names}.": "Hay {count}. Los primeros son: {names}.",
    "There are none yet.": "Todavía no hay ninguno.",
    "A name is missing.": "Falta el nombre.",
    "Write one.": "Escribe uno.",
    "There is already one called {name}.": "Ya hay uno que se llama {name}.",
    "Choose another name.": "Elige otro nombre.",
    "It is in version {found}, and this program reads up to version {known}.":
        "Está en la versión {found}, y este programa lee hasta la {known}.",
    "Open it with a later version of the program.": "Ábrelo con una versión posterior del programa.",
    "It is called like something of this program, in the same version, and it is not the same.":
        "Se llama igual que algo de este programa, en la misma versión, y no es lo mismo.",
    "It was saved with {who}: open it with that one.": "Se guardó con {who}: ábrelo con ese.",
    "It is in version {found}, and it could not be put in version {known}.":
        "Está en la versión {found}, y no se ha podido pasar a la {known}.",
    "It was saved with {who}: open it with that one, or look for an earlier copy.":
        "Se guardó con {who}: ábrelo con ese, o busca una copia anterior.",
    "It was in version {found}, and here it has been put in version {known}. When it is saved, what only reads earlier ones "
    "will not open it.": "Estaba en la versión {found}, y aquí se ha pasado a la {known}. Cuando se guarde, lo que solo lee las anteriores "
                         "no lo abrirá.",
    "{what}": "{what}",
    "It does not get to this calculation. It is put right with the program that it is of.":
        "No llega a este cálculo. Se arregla con el programa al que pertenece.",
    "{name} stops the calculation, and cannot be accepted.": "{name} impide calcular, y no se puede dar por visto.",
    "It has to be solved.": "Hay que resolverlo.",
    "order": "orden",

    # a file that is brought
    "There is no file {path}.": "No hay ningún archivo {path}.",
    "Look whether its name and its folder are right.": "Mira si el nombre y la carpeta son correctos.",
    "{path} cannot be read.": "{path} no se puede leer.",
    "Another program may have it open, or you may not have permission.":
        "Puede que lo tenga abierto otro programa, o que no tengas permiso.",
    "{path} is empty.": "{path} está vacío.",
    "Save it again where it was made, and bring it.": "Vuelve a guardarlo donde se hizo, y tráelo.",
    "There is no room in the disk to copy {path}.": "No queda sitio en el disco para copiar {path}.",
    "Make some room, and try again.": "Haz sitio y vuelve a intentarlo.",
    "It was already here.": "Ya estaba aquí.",
    "It has not been copied again.": "No se ha vuelto a copiar.",
    "Its copy was not right, and now it is.": "Su copia no estaba bien, y ahora sí.",
    "Save the project, so that it stays there.": "Guarda el proyecto, para que se quede en él.",
    "It is already here, called {name}, in another unit or between other coordinates.":
        "Ya está aquí, con el nombre {name}, en otra unidad o entre otras coordenadas.",
    "Use that one, or take it out first.": "Usa ese, o quítalo antes.",
    "There was already another one called {name}.": "Ya había otro que se llama {name}.",
    "This one is called {new} here.": "Este se llama aquí {new}.",
    "path": "ruta",

    # a file of a script, or the project that it starts from, when it is done again
    "There is no folder or project {path}.": "No hay ninguna carpeta ni proyecto {path}.",
    "Say where the files of the script are.": "Di dónde están los archivos del guion.",
    "{name} has not been found.": "No se ha encontrado {name}.",
    "It has been looked for in: {places}.": "Se ha buscado en: {places}.",
    "It has been found with another name: {name}.": "Se ha encontrado con otro nombre: {name}.",
    "It is the same file, and here it keeps its name.": "Es el mismo archivo, y aquí conserva su nombre.",
    "It is not the file that was brought then: it has the same name, and something else inside.":
        "No es el archivo que se trajo entonces: se llama igual y lleva otra cosa dentro.",
    "Look whether it is the one that you want.": "Mira si es el que quieres.",
    "It is not the project that it started from, or it has been changed since.":
        "No es el proyecto del que se partía, o se ha cambiado desde entonces.",

    # a project that is saved
    "It has not been said where to save it.": "No se ha dicho dónde guardarlo.",
    "Say in which folder, and with which name.": "Di en qué carpeta y con qué nombre.",
    "There is no folder {path}.": "No hay ninguna carpeta {path}.",
    "Make it first, or choose another one.": "Créala antes, o elige otra.",
    "{path} is a folder.": "{path} es una carpeta.",
    "Write also the name of the file.": "Escribe también el nombre del archivo.",
    "The system does not admit a file called {name}.": "El sistema no admite un archivo que se llame {name}.",
    "Use letters, figures, spaces, hyphens and points.": "Usa letras, cifras, espacios, guiones y puntos.",
    "There is already another file in {path}.": "Ya hay otro archivo en {path}.",
    "Confirm that it can be lost, or choose another name.": "Confirma que se puede perder, o elige otro nombre.",
    "{path} is not as it was left here: something else has changed it.":
        "{path} no está como se dejó aquí: otro programa lo ha cambiado.",
    "Save this one with another name, or confirm that what is there can be lost.":
        "Guarda este con otro nombre, o confirma que se puede perder lo que hay allí.",
    "There is no room in the disk to save {path}.": "No queda sitio en el disco para guardar {path}.",
    "What was there is as it was. Make some room, or save it in another disk.":
        "Lo que había está como estaba. Haz sitio, o guárdalo en otro disco.",
    "You do not have permission to write in {path}.": "No tienes permiso para escribir en {path}.",
    "Save it in another folder.": "Guárdalo en otra carpeta.",
    "{path} is protected, and can only be read.": "{path} está protegido, y solo se puede leer.",
    "Take its protection away, or save it with another name.": "Quítale la protección, o guárdalo con otro nombre.",
    "{path} is being used by another program.": "Otro programa está usando {path}.",
    "Close it there and try again, or save it with another name.":
        "Ciérralo allí y vuelve a intentarlo, o guárdalo con otro nombre.",
    "{path} could not be written. The system says: {why}.": "{path} no se ha podido escribir. El sistema dice: {why}.",
    "What was there is as it was. Try again, or save it in another folder.":
        "Lo que había está como estaba. Vuelve a intentarlo, o guárdalo en otra carpeta.",
    "Its copy is not in the temporary folder any more, or has been changed there.":
        "Su copia ya no está en la carpeta temporal, o allí la han cambiado.",
    "What was saved is as it was. Bring the file again in its place, or take it out, and save.":
        "Lo guardado está como estaba. Vuelve a traer el archivo en su lugar, o quítalo, y guarda.",

    "It is in version {found} of the format. When it is saved it goes to version {known}, and the programs that only read "
    "earlier ones will not open it.":
        "Está en la versión {found} del formato. Al guardarlo pasa a la {known}, y los programas que solo leen las "
        "anteriores no lo abrirán.",
    "To keep it also as it is, save it with another name.": "Para tenerlo también como está, guárdalo con otro nombre.",
    "It has gone from version {found} of the format to version {known}, and the programs that only read earlier ones will "
    "not open it.":
        "Ha pasado de la versión {found} del formato a la {known}, y los programas que solo leen las anteriores no lo abrirán.",
    "They need a later version of the program.": "Necesitan una versión posterior del programa.",

    # what an order leaves to be done
    "It was being used, and now it is missing in: {places}.": "Se estaba usando, y ahora falta en: {places}.",
    "and {count} more": "y {count} más",
    "Choose what goes in its place, or undo it.": "Elige qué va en su lugar, o deshazlo.",

    "The coordinates are large, so an origin has been put in x = {x}, y = {y}.":
        "Las coordenadas son grandes, y se ha puesto un origen en x = {x}, y = {y}.",
    "You go on seeing and writing the real ones.": "Sigues viendo y escribiendo las reales.",
    "It is more than {far} away from the origin, and precision is lost there.":
        "Está a más de {far} del origen, y allí se pierde precisión.",
    "{count} are more than {far} away from the origin, and precision is lost there: {places}.":
        "Hay {count} a más de {far} del origen, y allí se pierde precisión: {places}.",
    "Look whether the coordinates and the unit are right, or change the origin.":
        "Mira si las coordenadas y la unidad son correctas, o cambia el origen.",

    # a new project
    "It is seen in {length}, {force}, {stress} and {weight}.": "Se ve en {length}, {force}, {stress} y {weight}.",
    "You can change it: its numbers stay as they are.": "Puedes cambiarlo: sus números se quedan como están.",

    # a model with something that no order would have admitted
    "It has no name.": "No tiene nombre.",
    "Give it one.": "Ponle uno.",
    "There are {count} called {name}.": "Hay {count} que se llaman {name}.",
    "Give each one a different name.": "Ponle a cada uno un nombre distinto.",
    "Its copy is damaged, and is not the file that was brought.": "Su copia está dañada, y no es el archivo que se trajo.",
    "Bring the same file again in its place. If you do not have it, look for an earlier copy of the project.":
        "Vuelve a traer el mismo archivo en su lugar. Si no lo tienes, busca una copia anterior del proyecto.",
    "{count} copies are damaged, and are not the files that were brought: {places}.":
        "Hay {count} copias dañadas, que no son los archivos que se trajeron: {places}.",
    "{name} is not in the project.": "{name} no está en el proyecto.",
    "Choose another one, or take this out.": "Elige otro, o quita esto.",

    # a model that is not finished
    "It has no material.": "No tiene material.",
    "Choose one: every layer and every body needs it.": "Elige uno: toda capa y todo cuerpo lo necesita.",
    "{count} layers or bodies have no material: {places}.": "Hay {count} capas o cuerpos sin material: {places}.",
    "It has no value, and it is needed to calculate.": "No tiene valor, y hace falta para calcular.",
    "Nothing is put in its place: write it.": "No se pone nada en su lugar: escríbelo.",
    "{count} properties have no value, and are needed to calculate: {places}.":
        "Hay {count} propiedades sin valor que hacen falta para calcular: {places}.",

    # a model that can be calculated, and is worth a look
    "It is zero.": "Es cero.",
    "If it is not known yet, leave it empty: with a zero it is calculated as if it weighed nothing.":
        "Si todavía no se sabe, déjalo vacío: con un cero se calcula como si no pesara nada.",
    "{count} unit weights are zero: {places}.": "Hay {count} pesos específicos que son cero: {places}.",
    "Its saturated unit weight, {below}, is less than the other one, {above}.":
        "Su peso específico saturado, {below}, es menor que el otro, {above}.",
    "To fill its voids with water cannot make it lighter: look at both.":
        "Llenar de agua los huecos no puede aligerarlo: mira los dos.",
    "{count} materials have a saturated unit weight that is less than the other one: {places}.":
        "Hay {count} materiales con el peso específico saturado menor que el otro: {places}.",
    "Nothing uses it.": "No lo usa nada.",
    "If it is not needed, it can be taken out.": "Si no hace falta, se puede quitar.",
    "{count} materials are not used: {places}.": "No se usan {count} materiales: {places}.",
    "Nothing uses it, and it takes up {takes}.": "No lo usa nada, y ocupa {takes}.",
    "{count} files are not used, and take up {takes}: {places}.": "No se usan {count} archivos, que ocupan {takes}: {places}.",
    "It happens in {count} places: {places}.": "Pasa en {count} sitios: {places}.",
    "Put each one right.": "Corrige cada uno.",

    # what a model has of others
    "It has data of another program: {names}.": "Lleva datos de otro programa: {names}.",
    "They are kept as they are, and that program will find them.":
        "Se conservan como están, y ese programa los encontrará.",
    "It has properties of materials that are not used here: {names}.":
        "Lleva propiedades de los materiales que aquí no se usan: {names}.",
    "They are kept as they are, for the programs that use them.":
        "Se conservan como están, para los programas que las usan.",

    # between what a number can be
    "any number": "cualquier número",
    "any whole number": "cualquier número entero",
    "{low} or more": "{low} o más",
    "{high} or less": "{high} o menos",
    "more than {low}": "más de {low}",
    "less than {high}": "menos de {high}",
    "from {low} to {high}": "de {low} a {high}",
    "more than {low} and less than {high}": "más de {low} y menos de {high}",
    "more than {low}, and {high} or less": "más de {low}, y {high} o menos",
    "{low} or more, and less than {high}": "{low} o más, y menos de {high}",

    # what goes in a script, for who reads it
    "What was done in a project, order by order, to do it again. Written with {program} {version}.":
        "Lo que se hizo en un proyecto, orden por orden, para repetirlo. Escrito con {program} {version}.",
    "Its numbers are in m, kN, kPa, s, t, kJ and degrees, and compression is positive, whatever the units it is seen in.":
        "Los números van en m, kN, kPa, s, t, kJ y grados, y la compresión es positiva, se vea en las unidades que se vea.",
    "The project that it starts from.": "El proyecto del que se parte.",
    "Where its files are looked for: in folders, or in projects that have them. First by what they have inside, and then by "
    "their name. To bring another file, change its «path», and take out «bytes» and «sha256».":
        "Dónde se buscan sus archivos: en carpetas o en proyectos que los lleven. Primero por lo que tienen dentro, y después "
        "por su nombre. Para traer otro archivo, cambia su «path» y quita «bytes» y «sha256».",
    "Where it is saved. If there is a file there already, it is not lost.":
        "Dónde se guarda. Si ya hay un archivo ahí, no se pisa.",

    # what each datum of a project is called
    "about": "a qué se refiere",
    "accepted": "avisos dados por vistos",
    "angle": "ángulo",
    "assumed": "lo que se ha puesto",
    "author": "autor",
    "bytes": "tamaño",
    "color": "color",
    "comments": "comentarios",
    "company": "empresa",
    "data": "datos",
    "day": "día",
    "dip": "buzamiento",
    "dip direction": "dirección de buzamiento",
    "elevation": "cota",
    "energy": "energía",
    "facing": "hacia dónde mira",
    "file": "archivo",
    "files": "archivos",
    "force": "fuerza",
    "format": "formato",
    "from": "desde",
    "gone": "lo que se ha quitado",
    "groups": "grupos",
    "id": "identidad",
    "inside": "nombre dentro del proyecto",
    "is": "qué es cada dato",
    "item": "elemento",
    "last": "últimos números usados",
    "length": "longitud",
    "line": "línea",
    "mass": "masa",
    "material": "material",
    "materials": "materiales",
    "name": "nombre",
    "needs": "lo que necesita",
    "notice": "aviso",
    "origin": "origen",
    "piece": "pieza",
    "pieces": "piezas",
    "point": "punto",
    "positive": "signo positivo",
    "program": "programa",
    "programs": "programas",
    "project": "proyecto",
    "role": "papel",
    "saturated unit weight": "peso específico saturado",
    "saved by": "guardado por",
    "seen in": "unidades en que se ve",
    "sha256": "huella",
    "stress": "tensión",
    "time": "tiempo",
    "title": "título",
    "to": "hasta",
    "unit": "unidad de longitud",
    "unit weight": "peso específico",
    "units": "unidades",
    "value": "valor",
    "version": "versión",
    "what": "qué",
    "with": "con qué valores",
    "x": "x",
    "y": "y",
    "z": "z",
}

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
    "It is already here, called {name}, in another unit or between other coordinates.":
        "Ya está aquí, con el nombre {name}, en otra unidad o entre otras coordenadas.",
    "Use that one, or take it out first.": "Usa ese, o quítalo antes.",
    "There was already another one called {name}.": "Ya había otro que se llama {name}.",
    "This one is called {new} here.": "Este se llama aquí {new}.",
    "path": "ruta",

    # what an order leaves to be done
    "It was being used, and now it is missing in: {places}.": "Se estaba usando, y ahora falta en: {places}.",
    "It was being used, and now it is missing in {count} places. The first ones are: {places}.":
        "Se estaba usando, y ahora falta en {count} sitios. Los primeros son: {places}.",
    "Choose what goes in its place, or undo it.": "Elige qué va en su lugar, o deshazlo.",

    "The coordinates are large, so an origin has been put in x = {x}, y = {y}.":
        "Las coordenadas son grandes, y se ha puesto un origen en x = {x}, y = {y}.",
    "You go on seeing and writing the real ones.": "Sigues viendo y escribiendo las reales.",
    "It is more than {far} away from the origin, and precision is lost there: {places}.":
        "Está a más de {far} del origen, y allí se pierde precisión: {places}.",
    "There are {count} places more than {far} away from the origin, and precision is lost there. The first ones are: {places}.":
        "Hay {count} sitios a más de {far} del origen, y allí se pierde precisión. Los primeros son: {places}.",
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
    "{name} is not in the project.": "{name} no está en el proyecto.",
    "Choose another one, or take this out.": "Elige otro, o quita esto.",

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

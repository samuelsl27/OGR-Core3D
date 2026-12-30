# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""The texts of the window in Spanish. Those of the pieces of OGR GUI come with it."""
from __future__ import annotations

__all__: list[str] = []  # for this repository only: not promised

ES = {
    "&File": "&Archivo",
    "E&xit": "&Salir",
    "&View": "&Ver",
    "&Theme": "&Tema",
    "&Language": "&Idioma",
    "&Help": "A&yuda",
    "&About {program}...": "&Acerca de {program}...",
    "About {program}": "Acerca de {program}",
    "{version}, linked: it is used from {folder}": "{version}, enlazado: se usa desde {folder}",
    "Licence": "Licencia",
    "AGPL-3.0-or-later. It comes with no warranty.": "AGPL-3.0-or-later. Se ofrece sin ninguna garantía.",
    "Author": "Autor",
    "Copy": "Copiar",
    "Copied": "Copiado",
    "Warning": "Aviso",
    "Details...": "Detalles...",
    "Shared engine": "Motor común",
    "It cannot be loaded. Version expected: {expected}. Found: none.":
        "No se puede cargar. Versión esperada: {expected}. Encontrada: ninguna.",
    "It is of another version. Expected: {expected}. Found: {found}.":
        "Es de otra versión. Esperada: {expected}. Encontrada: {found}.",
    "It was compiled with another version of the shared code. Installed: {expected}. Compiled with: {found}.":
        "Se compiló con otra versión del código común. Instalada: {expected}. Compilado con: {found}.",
    "Version {found}. Its code has changed since it was compiled: {detail}.":
        "Versión {found}. Su código ha cambiado desde que se compiló: {detail}.",
    "Compile it: AGENTS.md says how.": "Compílalo: AGENTS.md dice cómo.",
    "Install the program again, with the versions it asks for.":
        "Vuelve a instalar el programa, con las versiones que pide.",
    "Python says: {error}": "Python dice: {error}",
}

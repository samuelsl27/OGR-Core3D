# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""Who may use whom in this repository. Each function takes a folder and returns
one line for each thing that is not as it has to be.

Programs do not need these: each one has its own layers. What they share is in
``ogr3d_core.checks``.
"""
from __future__ import annotations

import ast
import json
import re
import subprocess
import sys
import tomllib
from collections import deque
from pathlib import Path

from ogr3d_core.checks.files import repository_files

# ----------------------------------------------------------------- the engine

#: What every library that joins Rust and Python ends up asking for.
_PYTHON = {"pyo3-ffi", "python3-sys", "python27-sys"}


def pieces(root: Path) -> list[str]:
    """Each piece uses only those that ``engine/pieces.toml`` lets it, and only those
    that it names reach Python, also through the libraries it brings."""
    engine = root / "engine"
    asked = tomllib.loads((engine / "pieces.toml").read_text(encoding="utf-8"))
    shared = tomllib.loads((engine / "Cargo.toml").read_text(encoding="utf-8"))["workspace"].get("dependencies", {})
    uses = {}
    for path in sorted(engine.glob("*/Cargo.toml")):
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        uses[data["package"]["name"]] = (path.relative_to(root).as_posix(), _dependencies(data, shared))

    allowed = asked["uses"]
    found = [f"engine/pieces.toml: {name} is not there" for name in uses if name not in allowed]
    found += [f"engine/pieces.toml: there is no piece {name}" for name in allowed if name not in uses]
    for name, (path, used) in uses.items():
        found += [f"{path}: {name} uses {other}, and pieces.toml does not let it"
                  for other in sorted(used & uses.keys() - set(allowed.get(name, used)))]
    return found + _reach_python(engine / "Cargo.lock", [name for name in allowed if name in uses and name not in asked["python"]])


def _dependencies(data: dict, shared: dict) -> set[str]:
    """The names of the crates that a ``Cargo.toml`` asks for, in any of its tables."""
    names = set()
    for table in (data, *data.get("target", {}).values()):
        for kind in ("dependencies", "dev-dependencies", "build-dependencies"):
            for name, how in table.get(kind, {}).items():
                if isinstance(how, dict) and how.get("workspace"):
                    how = shared.get(name)
                names.add(how.get("package", name) if isinstance(how, dict) else name)
    return names


def _reach_python(lock: Path, pieces: list[str]) -> list[str]:
    needs: dict[str, list[str]] = {}
    for crate in tomllib.loads(lock.read_text(encoding="utf-8")).get("package", []):
        needs.setdefault(crate["name"], []).extend(need.split()[0] for need in crate.get("dependencies", []))
    found = []
    for piece in pieces:
        ways, seen = deque([[piece]]), {piece}
        while ways:
            way = ways.popleft()
            if way[-1] in _PYTHON:
                found.append(f"{piece} reaches Python: {' > '.join(way)}")
                break
            ways.extend([*way, need] for need in needs.get(way[-1], []) if need not in seen)
            seen.update(needs.get(way[-1], []))
    return found


# --------------------------------------------------------- the core without Qt

_WINDOW = ("PySide6", "PySide2", "PyQt6", "PyQt5", "shiboken6", "qtpy", "qtawesome", "ogr_ui", "ogr3d_gui")
#: What the Python of each folder cannot use, because it is above it.
_ABOVE = {"core": _WINDOW, "engine/python": (*_WINDOW, "ogr3d_core")}


def imports(root: Path) -> list[str]:
    """What is seen in the code: no layer uses one that is above it."""
    found = []
    for path in repository_files(root):
        name = path.relative_to(root).as_posix()
        above = next((above for folder, above in _ABOVE.items() if name.startswith(folder + "/")), ())
        if path.suffix != ".py" or not above:
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            asked = ([alias.name for alias in node.names] if isinstance(node, ast.Import)
                     else [node.module] if isinstance(node, ast.ImportFrom) and not node.level else [])
            found += [f"{name}:{node.lineno}: it uses {one}" for one in asked if one.split(".")[0] in above]
    return found


#: Loads each module in a Python where nothing of the window can be loaded, and
#: writes who tried. A ``try`` around the import does not hide it. What is in a folder
#: that is not a package is not a module: loading a script would run it.
_LOADER = """
import importlib, json, sys
from pathlib import Path
folder, package, window = Path(sys.argv[1]), sys.argv[2], json.loads(sys.argv[3])
now, tried = "", []
class Nothing:
    def find_spec(self, name, path=None, target=None):
        if name.split(".")[0] in window:
            tried.append(f"{now} loads {name.split('.')[0]}")
            raise ModuleNotFoundError(f"no {name} here", name=name)
sys.meta_path.insert(0, Nothing())
sys.path[:0] = [str(folder), *sys.argv[4:]]
for file in sorted((folder / package).rglob("*.py")):
    if not file.with_name("__init__.py").exists():
        continue
    now = ".".join(file.relative_to(folder).with_suffix("").parts).removesuffix(".__init__")
    try:
        importlib.import_module(now)
    except Exception as error:
        if getattr(error, "name", None) is None or error.name.split(".")[0] not in window:
            tried.append(f"{now} does not load: {error!r}")
print(json.dumps(list(dict.fromkeys(tried))))
"""


def loads(folder: Path, package: str, *besides: Path) -> list[str]:
    """What is only noted when it runs: ``package``, which is in ``folder``, does not
    load anything of the window, not even through another library. ``besides`` are other
    folders that it can load from."""
    done = subprocess.run([sys.executable, "-c", _LOADER, str(folder), package, json.dumps(_WINDOW), *map(str, besides)],
                          capture_output=True, encoding="utf-8", stdin=subprocess.DEVNULL)
    return json.loads(done.stdout) if done.returncode == 0 else [f"{package} could not be loaded: {done.stderr}"]


# ------------------------------------------------------- the names of programs

#: The four programs. "Move" is also an English word: it is a name with OGR
#: before it or 3D after it. The 2D programs are not of this family.
_PROGRAMS = re.compile(r"ogr[\W_]?(?:(?:slip|fem)(?![\W_]?2d)|move)|(?:slip|fem|(?<![a-z])move)[\W_]?3d|move[_-]?block",
                       re.IGNORECASE)


def programs(root: Path) -> list[str]:
    """The engine, the core and the window do not name the programs that use them."""
    found = []
    for path in repository_files(root):
        name = path.relative_to(root).as_posix()
        if not name.startswith(("engine/", "core/", "gui/")):
            continue
        lines = enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1)
        said = [(f"{name}:{number}", line) for number, line in lines] + [(f"{name}, its name", name)]
        found += [f"{where}: {match.group()}" for where, text in said for match in _PROGRAMS.finditer(text)]
    return found

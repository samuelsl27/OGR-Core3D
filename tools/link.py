# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""Work on this repository and on a program at the same time.

    python tools/link.py <the folder of the program>
    python tools/link.py <the folder of the program> --undo

Linked, the program uses the code of this folder in place of the tag it asks
for, in Python and in Rust, and no file that git keeps changes. All of it is in
``.linked/`` of the program, and in its ``.venv``. It is run with the Python of
this repository, and needs Rust.

A change in Python is noted the next time the program starts. After a change in
Rust, it is run again. Nothing is published, or given as finished, while linked.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
#: The packages of this repository, and the folder where each one is.
PACKAGES = {"ogr3d-engine": "engine/python", "ogr3d-core": "core", "ogr3d-gui": "gui"}

sys.path.insert(0, str(ROOT / "core"))

from ogr3d_core import __version__  # noqa: E402


class Stop(Exception):
    """Why it cannot go on."""


def link(program: Path) -> None:
    pieces = _asked(program)
    python = _python(program)
    linked = program / ".linked"
    linked.mkdir(exist_ok=True)
    (linked / ".gitignore").write_text("*\n", encoding="utf-8")  # so that git never sees it
    _write_config(linked, pieces)
    _write_lock(linked / "Cargo.lock", program, {name for names in pieces.values() for name in names})

    if not list((ROOT / "engine/python/ogr3d_engine").glob("_native.*")):
        _compile(ROOT / "engine/python/Cargo.toml", python)
    _compile(program / "engine/Cargo.toml", python,
             "--config", linked / "config.toml", "--target-dir", linked / "target")
    with tempfile.TemporaryDirectory(prefix="ogr3d_") as folder:
        _pip(python, "install", "--no-index", "--no-deps", "--force-reinstall",
             *(_pointer(Path(folder), name, ROOT / where) for name, where in PACKAGES.items()))
    print(f"{program.name} is linked with {ROOT}: it uses {', '.join(PACKAGES)}, and its engine is compiled with the "
          f"code of this folder.\nWhile it is, cargo is run in its engine/ with:\n"
          f"  --config ../.linked/config.toml --target-dir ../.linked/target")


def undo(program: Path) -> None:
    linked = program / ".linked"
    if not linked.is_dir():
        raise Stop(f"{program.name} is not linked")
    python = _python(program)
    _pip(python, "uninstall", "--yes", *PACKAGES)
    for compiled in _compiled(program):
        compiled.unlink()
    shutil.rmtree(linked)
    print(f"{program.name} is not linked any more. Its engine has to be compiled again.")
    if (program / "common.txt").is_file():
        _pip(python, "install", "--no-deps", "--requirement", program / "common.txt")
        print("The packages that common.txt asks for are in their place.")


# ------------------------------------------------------------------- in Rust


def _asked(program: Path) -> dict[str, dict[str, Path]]:
    """``{address: {piece: its folder here}}``, of the pieces that the engine of the
    program asks git for."""
    if not (program / "engine/Cargo.toml").is_file():
        raise Stop(f"there is no engine/Cargo.toml in {program}")
    here = {_read(path)["package"]["name"]: path.parent for path in (ROOT / "engine").glob("*/Cargo.toml")}
    found: dict[str, dict[str, Path]] = {}
    for path in _manifests(program):
        data = _read(path)
        for table in (data, data.get("workspace", {}), *data.get("target", {}).values()):
            for kind in ("dependencies", "dev-dependencies", "build-dependencies"):
                for name, how in table.get(kind, {}).items():
                    if isinstance(how, dict) and "git" in how and (name := how.get("package", name)) in here:
                        found.setdefault(how["git"], {})[name] = here[name]
    if not found:
        raise Stop(f"the engine of {program.name} asks for no piece of this repository by its tag")
    return found


def _manifests(program: Path) -> list[Path]:
    return [path for path in (program / "engine").rglob("Cargo.toml")
            if "target" not in path.relative_to(program).parts]


def _read(path: Path) -> dict:
    return tomllib.loads(path.read_text(encoding="utf-8"))


def _text(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def _write_config(linked: Path, pieces: dict[str, dict[str, Path]]) -> None:
    lines = []
    for address, names in pieces.items():
        lines += [f"[patch.{_text(address)}]"]
        lines += [f"{name} = {{ path = {_text(folder.as_posix())} }}" for name, folder in sorted(names.items())]
    lines += ["[resolver]", f"lockfile-path = {_text((linked / 'Cargo.lock').as_posix())}"]
    (linked / "config.toml").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def _write_lock(path: Path, program: Path, asked: set[str]) -> None:
    """The versions the program uses, with the pieces of this folder in the place
    of those of the tag. With them already there, Rust does not look for the tag,
    which may not exist yet."""
    ours = {crate["name"]: crate for crate in _read(ROOT / "engine/Cargo.lock")["package"]}
    pieces = {name for name, crate in ours.items() if "source" not in crate}
    own = program / "engine/Cargo.lock"
    if own.is_file():
        theirs = [crate for crate in _read(own)["package"] if crate["name"] not in pieces]
    else:
        theirs = [crate for name, crate in ours.items() if name not in pieces]
        for manifest in _manifests(program):
            package = _read(manifest).get("package")
            if package:
                version = package["version"] if isinstance(package.get("version"), str) else "0.0.0"
                theirs.append({"name": package["name"], "version": version, "dependencies": sorted(asked)})
    lines = ["version = 4"]
    for crate in sorted([*theirs, *(ours[name] for name in pieces)], key=lambda one: (one["name"], one["version"])):
        said = [key for key in ("name", "version", "source", "checksum") if key in crate]
        lines += ["", "[[package]]", *(f"{key} = {_text(crate[key])}" for key in said)]
        needs = [need.split()[0] if need.split()[0] in pieces else need for need in crate.get("dependencies", [])]
        lines += ["dependencies = [", *(f" {_text(need)}," for need in needs), "]"] if needs else []
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def _compile(manifest: Path, python: Path, *more) -> None:
    if shutil.which("cargo") is None:
        raise Stop("there is no Rust in this computer, or it is not in the path")
    _run([sys.executable, "-m", "maturin", "develop", "--release", "--skip-install",
          "--manifest-path", manifest, *more],
         {"VIRTUAL_ENV": str(python.parents[1]), "PYO3_PYTHON": str(python)})


def _compiled(program: Path) -> list[Path]:
    """What compiling leaves among the files of the program."""
    module = _read(program / "engine/pyproject.toml")["tool"]["maturin"]
    folder = program.joinpath("engine", module.get("python-source", "."), *module["module-name"].split(".")[:-1])
    return [path for path in folder.iterdir() if path.suffix in (".pyd", ".so", ".pdb")]


# ----------------------------------------------------------------- in Python


def _python(program: Path) -> Path:
    python = program / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.is_file():
        raise Stop(f"{program.name} has no Python of its own in .venv")
    return python


def _pointer(folder: Path, name: str, where: Path) -> Path:
    """A package with nothing but the way to ``where``. It is what an editable
    install leaves, without bringing setuptools or writing anything here."""
    module = name.replace("-", "_")
    info = f"{module}-{__version__}.dist-info"
    path = folder / f"{module}-{__version__}-py3-none-any.whl"
    with zipfile.ZipFile(path, "w") as wheel:
        wheel.writestr(f"{module}_linked.pth", f"{where}\n")
        wheel.writestr(f"{info}/METADATA", f"Metadata-Version: 2.1\nName: {name}\nVersion: {__version__}\n")
        wheel.writestr(f"{info}/WHEEL", "Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n")
        wheel.writestr(f"{info}/RECORD", "")
    return path


def _pip(python: Path, *order) -> None:
    _run([sys.executable, "-m", "pip", "--python", python, "--disable-pip-version-check", *order])


def _run(order: list, more: dict | None = None) -> None:
    done = subprocess.run([str(part) for part in order], env={**os.environ, **(more or {})}, capture_output=True,
                          encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    if done.returncode:
        raise Stop(f"{' '.join(str(part) for part in order[2:5])}:\n{done.stdout}{done.stderr}")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or sys.argv[1].startswith("-") or sys.argv[2:] not in ([], ["--undo"]):
        print(__doc__)
        sys.exit(2)
    try:
        (undo if sys.argv[2:] else link)(Path(sys.argv[1]).resolve())
    except Stop as why:
        print(f"STOPPED: {why}")
        sys.exit(1)

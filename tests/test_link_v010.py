# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T21; H1): this repository, linked with a program and released.

The program is made up. It asks for a tag that does not exist, in a place that
does not exist either: if anything looked for it, the test would fail."""
from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import _rust
import pytest
from _trees import repository, tree, write
from ogr3d_core import stamp

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import link  # noqa: E402

TAG = '{ git = "https://example.invalid/OGR-Core3D", tag = "v9.0.0" }'
PROGRAM = {
    ".gitignore": "*.pyd\n*.so\n*.pdb\n.venv/\ntarget/\n__pycache__/\n",
    "engine/Cargo.toml": f"""[package]
name = "prog-engine"
version = "9.0.0"
edition = "2021"
[lib]
crate-type = ["cdylib"]
[dependencies]
ogr3d-base = {TAG}
ogr3d-terrain = {TAG}
pyo3 = {{ version = "0.30.1", features = ["extension-module"] }}
""",
    "engine/src/lib.rs": """use pyo3::prelude::*;
#[pyfunction]
fn piece() -> (&'static str, &'static str, &'static str) {
    let piece = ogr3d_terrain::PIECE;
    (piece.name, piece.version, piece.stamp)
}
#[pymodule]
fn _native(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(piece, module)?)
}
""",
    "engine/pyproject.toml": """[build-system]
requires = ["maturin"]
build-backend = "maturin"
[project]
name = "prog-engine"
version = "9.0.0"
[tool.maturin]
module-name = "prog_engine._native"
python-source = "."
""",
    "engine/prog_engine/__init__.py": "from ._native import piece\n",
}
MADE_UP = "git+https://example.invalid/OGR-Core3D?tag=v9.0.0#0123456789012345678901234567890123456789"
ASK = ("import ogr3d_core, ogr3d_gui, ogr3d_engine; from importlib.metadata import version; "
       "print(*(m.__file__ for m in (ogr3d_core, ogr3d_gui, ogr3d_engine)), version('ogr3d-core'), sep='|')")


def _run(*order, **how) -> subprocess.CompletedProcess:
    environment = {name: value for name, value in os.environ.items() if not name.startswith("PYTHON")}
    return subprocess.run([str(part) for part in order], capture_output=True, encoding="utf-8", errors="replace",
                          stdin=subprocess.DEVNULL, env={**environment, "PYTHONUTF8": "1", **how.pop("env", {})}, **how)


def _link(program: Path, *more: str) -> subprocess.CompletedProcess:
    # less careful compiling, to finish sooner
    quick = {"CARGO_PROFILE_RELEASE_OPT_LEVEL": "0"}
    return _run(sys.executable, ROOT / "tools" / "link.py", program, *more, env=quick)


def _lock() -> str:
    """The versions of a program that has already been compiled with the tag."""
    lines = []
    for block in (ROOT / "engine" / "Cargo.lock").read_text(encoding="utf-8").split("\n\n"):
        if 'name = "ogr3d-' in block:
            block = block.replace('version = "0.1.0-dev.0"', f'version = "9.0.0"\nsource = "{MADE_UP}"')
        lines.append(block)
    return "\n\n".join([*lines, '[[package]]\nname = "prog-engine"\nversion = "9.0.0"\ndependencies = [\n'
                        ' "ogr3d-base",\n "ogr3d-terrain",\n "pyo3",\n]\n'])


def _tagged(folder: Path) -> str:
    """Packages like those of a tag, already made, and the common.txt that asks for them."""
    lines = []
    for name in ("ogr3d_core", "ogr3d_gui", "ogr3d_engine"):
        held, info = io.BytesIO(), f"{name}-9.0.0.dist-info"
        with zipfile.ZipFile(held, "w") as wheel:
            wheel.writestr(f"{name}/__init__.py", "")
            wheel.writestr(f"{info}/METADATA", f"Metadata-Version: 2.1\nName: {name.replace('_', '-')}\nVersion: 9.0.0\n")
            wheel.writestr(f"{info}/WHEEL", "Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n")
            wheel.writestr(f"{info}/RECORD", "")
        write(folder, {f"{name}-9.0.0-py3-none-any.whl": held.getvalue()})
        lines.append(f"{name.replace('_', '-')} @ {(folder / f'{name}-9.0.0-py3-none-any.whl').as_uri()}\n")
    return "".join(lines)


def _seen(root: Path) -> set:
    """Everything in the folder of the program, and the packages in its Python. What
    Python keeps of the code that has run is not of the link."""
    skipped = (root / ".git", root / ".venv")
    inside = {path for path in root.rglob("*") if not any(path.is_relative_to(one) for one in skipped)}
    inside |= set((root / ".venv").rglob("*ogr3d*"))
    return {path for path in inside if "__pycache__" not in path.parts}


class TestLink:
    def test_linked_and_released(self):
        _rust.engine()
        with tree({}) as tagged, repository({**PROGRAM, "common.txt": _tagged(tagged), "engine/Cargo.lock": _lock()}) as root:
            _run(sys.executable, "-m", "venv", "--without-pip", root / ".venv")
            python = root / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
            _run(sys.executable, "-m", "pip", "--python", python, "install", "--no-index", "-r", root / "common.txt")
            before, asked = _seen(root), _run(python, "-c", ASK).stdout
            assert asked.strip().endswith("|9.0.0"), asked

            done = _link(root)
            assert done.returncode == 0, done.stdout + done.stderr
            # git sees nothing
            assert _run("git", "-C", root, "status", "--porcelain").stdout == ""
            # its Python uses the packages of this folder
            *files, version = _run(python, "-c", ASK).stdout.strip().split("|")
            assert all(Path(file).is_relative_to(ROOT) for file in files), files
            assert version != "9.0.0"
            # and its engine, the code of this folder
            said = _run(python, "-c", "import prog_engine; print(*prog_engine.piece())", cwd=root / "engine")
            assert said.stdout.split()[::2] == ["ogr3d-terrain", stamp.of(ROOT / "engine" / "terrain")], said.stderr

            done = _link(root, "--undo")
            assert done.returncode == 0, done.stdout + done.stderr
            assert _seen(root) == before, _seen(root) ^ before
            assert _run(python, "-c", ASK).stdout == asked


    def test_the_versions_with_and_without_a_list_of_its_own(self):
        """What Rust understands, without compiling: the pieces of this folder, and
        the same libraries. The program that has no list yet takes those of here."""
        if shutil.which("cargo") is None:
            pytest.skip("there is no Rust in this computer, or it is not in the path")
        for files in (PROGRAM, {**PROGRAM, "engine/Cargo.lock": _lock()}):
            with tree(files) as root:
                linked = root / ".linked"
                linked.mkdir()
                pieces = link._asked(root)
                link._write_config(linked, pieces)
                link._write_lock(linked / "Cargo.lock", root, {"ogr3d-base", "ogr3d-terrain"})
                done = _run("cargo", "metadata", "--offline", "--format-version", "1", "--config",
                            linked / "config.toml", cwd=root / "engine")
                assert done.returncode == 0, done.stderr
                used = {one["name"]: one for one in json.loads(done.stdout)["packages"]}
            here = {one["name"]: one["version"] for one in link._read(ROOT / "engine" / "Cargo.lock")["package"]}
            assert Path(used["ogr3d-terrain"]["manifest_path"]) == ROOT / "engine" / "terrain" / "Cargo.toml"
            assert used["pyo3"]["version"] == here["pyo3"]


class TestRefused:
    def test_what_is_not_a_program_of_this_repository(self):
        other = {**PROGRAM, "engine/Cargo.toml": '[package]\nname = "p"\nversion = "1.0.0"\n[dependencies]\n'}
        for files, why in (({"a.txt": ""}, "there is no engine/Cargo.toml"), (other, "asks for no piece")):
            with tree(files) as root:
                done = _link(root)
                assert done.returncode == 1 and why in done.stdout, done.stdout + done.stderr
                assert not (root / ".linked").exists()

    def test_without_its_python(self):
        with tree(PROGRAM) as root:
            done = _link(root)
            assert done.returncode == 1 and ".venv" in done.stdout, done.stdout + done.stderr

    def test_releasing_what_is_not_linked(self):
        with tree(PROGRAM) as root:
            done = _link(root, "--undo")
            assert done.returncode == 1 and "is not linked" in done.stdout, done.stdout + done.stderr

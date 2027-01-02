# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T19 and T20; RF-21, RF-27): what is handed out says nothing of
the computer that made it, and is installed without Rust."""
from __future__ import annotations

import atexit
import io
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from functools import cache
from pathlib import Path

import _rust
import numpy
import ogr3d_core
import ogr_core
import pytest
from _trees import tree
from ogr3d_core import examples
from ogr3d_core.checks import names
from ogr3d_core.checks import packages as check

ROOT = Path(__file__).resolve().parents[1]
GOOD = {"p/__init__.py": "x = 1\n", "p-1.dist-info/METADATA": "Name: p\n", "p-1.dist-info/licenses/LICENSE": "AGPL"}


def _run(*order, **how) -> subprocess.CompletedProcess:
    """Run it as a person would: without the settings of Python of this run."""
    environment = {name: value for name, value in os.environ.items() if not name.startswith("PYTHON")}
    return subprocess.run([str(part) for part in order], capture_output=True, encoding="utf-8", errors="replace",
                          stdin=subprocess.DEVNULL, env={**environment, "PYTHONUTF8": "1", **how.pop("env", {})}, **how)


def _folder(name: str) -> Path:
    folder = Path(tempfile.mkdtemp(prefix="ogr3d_test_"))
    atexit.register(shutil.rmtree, folder, ignore_errors=True)
    return folder / name


@cache
def _made() -> tuple[Path, str]:
    folder = _folder("made")
    done = _run(sys.executable, ROOT / "tools" / "packages.py", folder)
    return folder, "" if done.returncode == 0 else done.stdout + done.stderr


def packages() -> Path:
    """The folder with the packages of this repository, made once."""
    if shutil.which("cargo") is None:
        pytest.skip("there is no Rust in this computer to make the packages, or it is not in the path")
    folder, wrong = _made()
    assert not wrong, wrong
    return folder


@cache
def _installed() -> tuple[Path, subprocess.CompletedProcess]:
    """An empty Python with the packages in it, and what pip said. NumPy and OGR Core,
    which come from the internet, are copied from the Python that is running."""
    folder = _folder("Programas de año ñ")
    _run(sys.executable, "-m", "venv", "--without-pip", folder)
    python = folder / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    site = Path(_run(python, "-c", "import sysconfig; print(sysconfig.get_path('purelib'))").stdout.strip())
    for brought in (numpy, ogr_core):
        for path in Path(brought.__file__).parents[1].glob(f"{brought.__name__}*"):
            shutil.copytree(path, site / path.name, ignore=shutil.ignore_patterns("tests", "__pycache__"))
    return python, _pip(python, "ogr3d-core", "ogr3d-engine", "ogr3d-gui")


def _pip(python: Path, *what: str) -> subprocess.CompletedProcess:
    """Install from the folder and from nowhere else, as a program tells to."""
    return _run(sys.executable, "-m", "pip", "--python", python, "--disable-pip-version-check", "install", "--no-index",
                "--no-deps", "--find-links", packages(), *what, env=_without_rust())


def _without_rust() -> dict:
    """Nothing in the path, and nothing of this repository."""
    return {"PATH": str(ROOT / "spec")}


def _wheel(files: dict) -> bytes:
    held = io.BytesIO()
    with zipfile.ZipFile(held, "w") as wheel:
        for name, content in files.items():
            wheel.writestr(name, content)
    return held.getvalue()


def _found(files: dict) -> list:
    with tree({"p-1-py3-none-any.whl": _wheel({**GOOD, **files})}) as root:
        return check.problems(root)


class TestClean:
    def test_the_three_packages_and_the_program(self):
        made = sorted(path.name.split("-")[0].removesuffix(".exe") for path in packages().iterdir())
        assert made == ["LICENSE", "THIRD_PARTY.md", "ogr3d", "ogr3d_core", "ogr3d_engine", "ogr3d_gui"]
        found = check.problems(packages())
        assert not found, found

    def test_they_say_the_version_of_the_repository(self):
        said = {path.name.split("-")[1] for path in packages().glob("*.whl")}
        assert said == {ogr3d_core.__version__}

    def test_the_core_carries_what_it_reads(self):
        wheel = next(packages().glob("ogr3d_core-*.whl"))
        carried = zipfile.ZipFile(wheel)
        assert {"ogr3d_core/promised.toml", "ogr3d_core/checks/forbidden.txt"} <= set(carried.namelist())
        made = Path(examples.__file__).with_name("made")
        files = {f"ogr3d_core/examples/made/{one.name}": one.read_bytes() for one in made.iterdir() if one.is_file()}
        assert files == {name: carried.read(name) for name in carried.namelist() if "/made/" in name} and len(files) > 4

    def test_the_engine_carries_the_notices_of_what_is_inside(self):
        wheel = zipfile.ZipFile(next(packages().glob("ogr3d_engine-*.whl")))
        carried = [name for name in wheel.namelist() if name.endswith(".dist-info/licenses/LICENSE-THIRD_PARTY.md")]
        assert len(carried) == 1 and wheel.read(carried[0]) == (ROOT / "THIRD_PARTY.md").read_bytes(), wheel.namelist()

    def test_the_engine_is_only_for_this_python(self):
        assert next(packages().glob("ogr3d_engine-*.whl")).name.split("-")[2:4] == ["cp314", "cp314"]


class TestWhatIsNot:
    def test_the_engine_made_without_the_recipe(self):
        _rust.engine()
        module = next((_rust.ENGINE / "python" / "ogr3d_engine").glob("_native.*[do]"))
        found = _found({f"p/{module.name}": module.read_bytes()})
        assert found and all(f"p/{module.name} (compiled)" in line for line in found), found
        assert any("path of a computer" in line for line in found), found

    def test_a_path_in_the_program(self):
        """Put there: whether the compiler leaves one depends on how Rust was installed."""
        program = _rust.program().read_bytes()
        for path, said in (("q:" + "\\work", "q:" + "\\"), ("/ho" + "me/quim", "/ho" + "me/q")):
            with tree({"ogr3d.exe": program + b"\0" + path.encode("ascii") + b"\0"}) as root:
                found = check.problems(root)
            assert f"ogr3d.exe (compiled): path of a computer: {said}" in found, found

    def test_a_linux_newer_than_the_oldest_that_is_promised(self):
        for asked, answer in (("2.2.5", []), ("2.34", []), ("2.35", ["2.35"]), ("2.100", ["2.100"]), ("3.0", ["3.0"])):
            found = _found({"p/a.so": b"\x7fELF\0GLIBC_2.17\0GLIBC_" + asked.encode("ascii") + b"\0"})
            assert found == [f"p-1-py3-none-any.whl: p/a.so (compiled): it needs glibc {newer}, and 2.34 is promised"
                             for newer in answer], (asked, found)

    def test_a_good_one(self):
        assert _found({}) == []

    def test_a_forbidden_name_in_a_compiled_file_in_letters_of_one_byte_and_of_two(self):
        for written in (names.sample().encode("ascii"), names.sample().encode("utf-16-le")):
            found = _found({"p/a.pyd": b"\0\1\2" + written + b"\0\0"})
            assert len(found) == 1 and "p/a.pyd (compiled): forbidden name" in found[0], found

    def test_a_text_and_the_name_of_a_file(self):
        assert "p/a.py:1: address" in _found({"p/a.py": "someone" + "@example.org\n"})[0]
        assert "forbidden name in its name" in _found({f"p/{names.sample()}.py": ""})[0]

    def test_the_list_of_what_is_inside(self):
        found = _found({"p-1.dist-info/sboms/p.cyclonedx.json": "{}"})
        assert found == ["p-1-py3-none-any.whl: p-1.dist-info/sboms/p.cyclonedx.json: a list of what is inside, "
                         "that nobody has looked at"]

    def test_without_its_licence(self):
        with tree({"p-1-py3-none-any.whl": _wheel({"p/__init__.py": ""})}) as root:
            assert check.problems(root) == ["p-1-py3-none-any.whl: it does not carry its licence"]

    def test_an_empty_folder(self):
        with tree({}) as root:
            assert check.problems(root) == ["there are no packages"]


class TestInstalled:
    def test_without_rust_in_sight_and_in_a_folder_with_spaces_and_accents(self):
        assert shutil.which("cargo", path=_without_rust()["PATH"]) is None
        _, done = _installed()
        assert done.returncode == 0, done.stdout + done.stderr
        assert "Successfully installed" in done.stdout and "Building" not in done.stdout, done.stdout

    def test_they_start(self):
        python, _ = _installed()
        code = ("import ogr3d_core, ogr3d_gui, ogr3d_engine as e; print(ogr3d_core.__version__, ogr3d_gui.__version__, "
                "e.version(), e.probe_table([[1.0, 2.5], [3.0, -1.0]]), ogr3d_core.__file__); "
                "from ogr3d_core import promised; print(promised.load().python['ogr3d_core.__version__'])")
        done = _run(python, "-c", code, env=_without_rust(), cwd=python.parent)
        assert done.returncode == 0, done.stderr
        assert "(2, (4.0, 1.5))" in done.stdout and "Programas de año ñ" in done.stdout, done.stdout
        assert done.stdout.split()[-1] == "str", done.stdout

    def test_the_examples_open_and_their_script_makes_them(self):
        python, _ = _installed()
        code = ("import runpy, shutil, sys; from pathlib import Path; from ogr3d_core import examples, project\n"
                "for one in examples.ALL:\n"
                "    here = Path(sys.argv[1], one.name); shutil.copytree(one.script.parent, here); (here / one.project.name).unlink()\n"
                "    with project.open(one.program, one.project) as kept:\n"
                "        made = runpy.run_path(str(here / one.script.name))['one']\n"
                "        print(one.name, kept.check().ready, made.model == kept.model)")
        with tree({}) as folder:
            done = _run(python, "-c", code, folder, env=_without_rust(), cwd=python.parent)
        assert done.returncode == 0, done.stderr
        assert done.stdout.splitlines() == [f"{one.name} True True" for one in examples.ALL], done.stdout

    def test_the_core_brings_the_units_of_the_suite(self):
        """Without the libraries that OGR Core asks for, which are not in this Python."""
        python, _ = _installed()
        code = ("from importlib.metadata import requires; print(*requires('ogr3d-core'), sep='\\n'); "
                "from ogr_core.units import Quantity, get_system; "
                "print(get_system('metric_kpa').label_for(Quantity.PRESSURE)); import scipy")
        done = _run(python, "-c", code, env=_without_rust(), cwd=python.parent)
        said = done.stdout.splitlines()
        assert len(said) == 2 and said[0].startswith("ogr-core") and "@refs/tags/v" in said[0], done.stdout + done.stderr
        assert "extra" not in said[0], said
        assert said[1] == "kPa" and "No module named 'scipy'" in done.stderr, done.stdout + done.stderr

    def test_the_program_starts_with_nothing_else(self):
        program = next(path for path in packages().iterdir() if path.stem == "ogr3d")
        done = _run(program, "version", env=_without_rust())
        assert (done.returncode, done.stdout.split("\n")[0].strip()) == (0, f"ogr3d {_rust.engine().version()}"), done.stderr

    def test_another_version_of_python_is_told_why_not(self):
        """By the core and the window. Of the engine, which is compiled for one
        Python, pip only says that it finds none: the core is asked for first."""
        for other in ("3.13", "3.15"):
            for package, why in (("ogr3d-core", f"'ogr3d-core' requires a different Python: {other}"),
                                 ("ogr3d-gui", f"'ogr3d-gui' requires a different Python: {other}"),
                                 ("ogr3d-engine", "No matching distribution found for ogr3d-engine")):
                done = _run(sys.executable, "-m", "pip", "--disable-pip-version-check", "install", "--dry-run",
                            "--no-index", "--no-deps", "--find-links", packages(), "--python-version", other,
                            "--only-binary", ":all:", "--target", _folder("none"), package)
                assert done.returncode != 0 and why in done.stderr, (other, package, done.stderr)

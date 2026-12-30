# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""What this repository offers, read from its code, and the comparison with
``promised.toml``. Nothing here writes the list: whoever changes it knows it."""
from __future__ import annotations

import enum
import importlib
import inspect
import pkgutil
import re
import subprocess
import tomllib
import types
from pathlib import Path

import _rust
from ogr3d_core import promised
from ogr3d_core.checks.files import git
from ogr3d_core.versions import as_python

_RAISES = re.compile(r"\bRaises\s+``.*?\.(?=\s|$)", re.DOTALL)


def compare(listed: dict[str, str], offered: dict[str, str]) -> list[str]:
    """One line for each thing that is not the same in the list and in the code."""
    found = [f"{name} is in promised.toml and is not offered" for name in listed if name not in offered]
    for name, what in offered.items():
        if name not in listed:
            found.append(f"{name} is offered and is not in promised.toml. It is: {what}")
        elif listed[name] != what:
            found.append(f"{name} has changed. In promised.toml: {listed[name]}\nIn the code: {what}")
    return found


def python(*packages: str) -> tuple[dict[str, str], list[str]]:
    """What the ``__all__`` of each public module of ``packages`` offers, and what
    does not let it be known."""
    offered, wrong = {}, []
    for name in packages:
        package = importlib.import_module(name)
        inside = [one.name for one in pkgutil.walk_packages(package.__path__, name + ".")]
        for module in [name, *(one for one in inside if "._" not in one)]:
            loaded = importlib.import_module(module)
            if not hasattr(loaded, "__all__"):
                wrong.append(f"{module} does not say what it offers: it has no __all__")
            for item in getattr(loaded, "__all__", ()):
                for full, what in _items(f"{module}.{item}", getattr(loaded, item)):
                    wrong += [f"{full} does not say the type of {part}" for part in _untyped(what)]
                    offered[full] = _said(what)
    return offered, wrong


def _items(name: str, what: object) -> list[tuple[str, object]]:
    """It, and if it is a class, its methods and properties."""
    inside = vars(what).items() if isinstance(what, type) else ()
    kinds = (property, classmethod, staticmethod, types.FunctionType)
    return [(name, what), *((f"{name}.{one}", value) for one, value in inside
                            if isinstance(value, kinds) and not one.startswith("_"))]


def _said(what: object) -> str:
    if isinstance(what, type) and issubclass(what, enum.Enum):
        return f"enum({', '.join(what.__members__)})"
    if isinstance(what, type):
        bases = ", ".join(base.__name__ for base in what.__bases__ if base is not object)
        return f"class{_signature(what)}" + (f" of {bases}" if bases else "")
    what = _function(what)
    if not callable(what):
        return type(what).__name__
    raises = [" ".join(said.split()) for said in _RAISES.findall(what.__doc__ or "")]
    return "\n".join([_signature(what), *raises])


def _function(what: object) -> object:
    """What is inside a method of a class or a property."""
    return what.fget if isinstance(what, property) else getattr(what, "__func__", what)


def _signature(what) -> str:
    return inspect.signature(what).format(quote_annotation_strings=False)


def _untyped(what) -> list[str]:
    what = _function(what)
    if not callable(what) or (isinstance(what, type) and issubclass(what, enum.Enum)):
        return []
    said = inspect.signature(what)
    parts = [name for name, one in said.parameters.items() if one.annotation is one.empty and name not in ("self", "cls")]
    gives = isinstance(what, type) or said.return_annotation is not said.empty
    return parts + ([] if gives else ["what it gives"])


def pieces(engine: Path) -> list[Path]:
    """The folders of the pieces that another one can use: the programs and the
    door to Python are not."""
    found = []
    for path in sorted(engine.glob("*/Cargo.toml")):
        kinds = tomllib.loads(path.read_text(encoding="utf-8")).get("lib", {}).get("crate-type", ["lib"])
        if (path.parent / "src" / "lib.rs").is_file() and "cdylib" not in kinds:
            found.append(path.parent)
    return found


def rust(*folders: Path) -> tuple[dict[str, str], list[str]]:
    """What the pieces in ``folders`` offer, and what does not let it be known."""
    done = subprocess.run([_rust.program("ogr3d-promised"), *folders], capture_output=True, encoding="utf-8",
                          stdin=subprocess.DEVNULL)
    said = [one.split("\t", 1) for one in done.stdout.split("\n\n") if one.strip()]
    return {name: what for name, what in said}, done.stderr.splitlines()


# -------------------------------------------------------- since the last tag

_LIST = "core/ogr3d_core/promised.toml"
#: How CHANGELOG.md, which is in Spanish, says it.
_NOT_YET, _TO_DO = "en desarrollo", re.compile(r"Qué hay que hacer:\W*\w")


def last_tag(root: Path) -> str:
    """The highest version with a tag, of those that this commit comes from."""
    tags = (git(root, "tag", "--merged", "HEAD", "--list", "v*") or b"").decode("utf-8").split()
    return max((tag for tag in tags if re.fullmatch(r"v\d+\.\d+\.\d+", tag)), key=_numbers, default="")


def _numbers(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.removeprefix("v").split("."))


def changes(root: Path) -> list[str]:
    """What is missing to change what is promised, against the last tag: the number
    that it has to have until 1.0, and its lines in CHANGELOG.md."""
    written = tomllib.loads((root / "engine" / "Cargo.toml").read_text(encoding="utf-8"))["workspace"]["package"]["version"]
    version, _, not_yet = as_python(written).partition(".dev")
    heading, lines = _part((root / "CHANGELOG.md").read_text(encoding="utf-8"), version)
    if not lines:
        return [f"CHANGELOG.md has nothing about {version}"]
    found = []
    if not_yet and _NOT_YET not in heading:
        found.append(f'CHANGELOG.md does not say that {version} is "{_NOT_YET}", and the code says that it is')
    if not not_yet and _NOT_YET in heading:
        found.append(f'CHANGELOG.md says that {version} is "{_NOT_YET}", and the code says that it is not')

    tag = last_tag(root)
    if not tag:
        return found
    before = _whole(git(root, "show", f"{tag}:{_LIST}").decode("utf-8"))
    after = _whole((root / _LIST).read_text(encoding="utf-8"))
    major, minor, _ = _numbers(tag)
    for name in sorted(before.keys() | after.keys()):
        if before.get(name) == after.get(name):
            continue
        said = [line for line in lines if f"`{name}`" in line]
        if name not in before:
            what = f"{name} is new since {tag}"
            if _numbers(version) <= _numbers(tag):
                found.append(f"{what}: the version cannot be {version} any more")
            elif not said:
                found.append(f"{what}, and CHANGELOG.md does not say it in {version}")
            continue
        what = f"{name} is not {'the same' if name in after else 'there'} since {tag}"
        if _numbers(version)[:2] <= (major, minor):
            found.append(f"{what}: the version has to be {major}.{minor + 1}.0 or later, and it is {version}")
        elif not any(_TO_DO.search(line) for line in said):
            found.append(f"{what}, and CHANGELOG.md does not say in {version} what each program has to do")
    return found


def _whole(text: str) -> dict[str, str]:
    listed = promised.read(tomllib.loads(text))
    return {**listed.python, **listed.rust}


def _part(text: str, version: str) -> tuple[str, list[str]]:
    """The heading of a version, and each point of its list, on one line."""
    for part in re.split(r"^## ", text, flags=re.MULTILINE)[1:]:
        heading, _, body = part.partition("\n")
        if heading.split()[:1] == [version]:
            return heading, [" ".join(point.split()) for point in re.split(r"^- ", body, flags=re.MULTILINE)[1:]]
    return "", []

# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""Make what is handed out with each version: the three packages of Python and
``ogr3d``, for the system where it runs, with their licences.

    python tools/packages.py <a new or empty folder>

They are made from a copy with only what git would keep, without the folders of
this computer, and looked at before they are left in the folder: if something in
them cannot be public, or they need a newer Linux than the oldest that is
promised, nothing is left there. It needs Rust, and the packages of
``.venv``. To make those that are not compiled, pip brings setuptools for a while.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
#: Always the same folder: what is already compiled is not compiled again.
WORK = ROOT / "engine" / "target" / "packages"
#: Where each package is, in the copy.
PACKAGES = ("core", "gui", "engine/python")
#: What the libraries of others ask to be said of them.
NOTICES = "THIRD_PARTY.md"

sys.path.insert(0, str(ROOT / "core"))

from ogr3d_core.checks import packages  # noqa: E402
from ogr3d_core.checks.files import repository_files  # noqa: E402


def main(folder: Path) -> int:
    if folder.exists() and any(folder.iterdir()):
        return _stop(f"{folder} is not empty")
    if shutil.which("cargo") is None:
        return _stop("there is no Rust in this computer, or it is not in the path")
    source = _copy()
    with tempfile.TemporaryDirectory(prefix="ogr3d_") as made:
        with ThreadPoolExecutor() as both:
            works = [both.submit(_plain, source, made), both.submit(_compiled, source, made)]
        wrong = [work.result() for work in works if work.result()]
        if wrong:
            return _stop("\n".join(wrong))
        found = packages.problems(Path(made))
        if found:
            return _stop("this cannot be handed out:\n  " + "\n  ".join(found))
        shutil.copytree(made, folder, dirs_exist_ok=True)
    print(f"In {folder}, and nothing in them says where they were made:")
    print("\n".join(f"  {path.name}  {path.stat().st_size / 1024:.0f} kB" for path in sorted(folder.iterdir())))
    return 0


def _stop(why: str) -> int:
    print(f"NO PACKAGES: {why}")
    return 1


def _copy() -> Path:
    """What git would keep, and the licence inside each package, where it has to be.
    The engine also carries the notices of the libraries that are inside it."""
    source = WORK / "source"
    shutil.rmtree(source, ignore_errors=True)
    for path in repository_files(ROOT):
        to = source / path.relative_to(ROOT)
        to.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, to)
    for package in PACKAGES:
        shutil.copy2(ROOT / "LICENSE", source / package)
    shutil.copy2(ROOT / NOTICES, source / PACKAGES[2] / f"LICENSE-{NOTICES}")
    return source


def _plain(source: Path, made: str) -> str:
    """The two packages that carry nothing compiled."""
    return _run([sys.executable, "-m", "pip", "wheel", "--quiet", "--disable-pip-version-check", "--no-deps",
                 "--wheel-dir", made, *(str(source / package) for package in PACKAGES[:2])], source)


def _compiled(source: Path, made: str) -> str:
    """The engine and the program, without the folders of this computer."""
    home = Path.home()
    names = {os.environ.get("CARGO_HOME", home / ".cargo"): "cargo",
             os.environ.get("RUSTUP_HOME", home / ".rustup"): "rustup", source: "src"}
    flags = [f"--remap-path-prefix={written}={name}" for path, name in names.items()
             for written in dict.fromkeys((str(path), Path(path).as_posix()))]
    environment = {**os.environ, "CARGO_ENCODED_RUSTFLAGS": "\x1f".join(flags), "PYO3_PYTHON": sys.executable,
                   "CARGO_TARGET_DIR": str(WORK / "compiled"), "CARGO_PROFILE_RELEASE_STRIP": "symbols"}
    old = ["--compatibility", "manylinux_" + "_".join(map(str, packages.GLIBC))] if sys.platform == "linux" else []
    wrong = _run([sys.executable, "-m", "maturin", "build", "--release", "--locked", *old,
                  "--interpreter", sys.executable, "--manifest-path", str(source / "engine/python/Cargo.toml"),
                  "--out", made], source, environment)
    wrong = wrong or _run(["cargo", "build", "--release", "--locked", "--package", "ogr3d-cli"],
                          source / "engine", environment)
    if not wrong:
        program = "ogr3d.exe" if os.name == "nt" else "ogr3d"
        shutil.copy2(WORK / "compiled" / "release" / program, made)
        for name in ("LICENSE", NOTICES):  # those of the program, which has no other place for them
            shutil.copy2(ROOT / name, made)
    return wrong


def _run(order: list[str], folder: Path, environment: dict | None = None) -> str:
    """What it says if it fails, or nothing."""
    done = subprocess.run(order, cwd=folder, env=environment, capture_output=True, encoding="utf-8",
                          errors="replace", stdin=subprocess.DEVNULL)
    return "" if done.returncode == 0 else f"{' '.join(order[:4])}:\n{done.stdout}{done.stderr}"


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        print(__doc__)
        sys.exit(2)
    sys.exit(main(Path(sys.argv[1]).resolve()))

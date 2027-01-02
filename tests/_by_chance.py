# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""Projects that are made with orders given by chance, which are always the same ones: each
number gives its own. Run with two numbers, it checks those from the first to the second in
a Python where nothing of the window can be loaded, and writes what it has found and the
models.

    python tests/_by_chance.py 0 100
"""
from __future__ import annotations

import contextlib
import io
import json
import random
import runpy
import sys
import tempfile
import traceback
from collections import Counter
from pathlib import Path

if __name__ == "__main__":
    sys.path[:0] = [str(Path(__file__).resolve().parents[1] / folder) for folder in ("core", "engine/python")]

from _layers import _WINDOW
from _programs import ANCHORS
from ogr3d_core import orders, project, written
from ogr3d_core.kinds import Kind
from ogr3d_core.model import Model
from ogr3d_core.notices import Refused

NAMES = ("Terreno", "suelo ", "Suelo", "Roca", "Año 1", "斜面", "A1", "A2", 'x"y', "Límite")
#: What the files have inside. Two of them are called the same.
FILES = {"a/terreno.xyz": b"680120.5 4160310.0 120.0\n", "b/terreno.xyz": b"680120.5 4160310.0 121.0\n", "a/sondeos.csv": b"S1;3\n",
         "a/Falla.dxf": b"0\nEOF\n"}


def _number(chance: random.Random, kind: Kind) -> float:
    """With many digits or with few, and now and then beyond its limits."""
    low = next((one for one in (kind.least, kind.above) if one is not None), -50.0)
    high = next((one for one in (kind.most, kind.below) if one is not None), 1e3)
    return chance.choice((chance.uniform(low, high), float(chance.randint(int(low), int(high))), chance.uniform(0, 1) * 1e-9, -1.5e7))


def _faces(chance: random.Random, model: Model) -> dict[str, object]:
    pieces = [one.name for one in model.pieces] or ["none"]
    if chance.random() < 0.3:
        return {"piece": chance.choice(pieces), "point": _point(chance, 3)}
    rule: dict[str, object] = {"pieces": chance.sample(pieces, min(len(pieces), chance.randint(1, 2)))}
    if chance.random() < 0.5:
        rule["dip"] = sorted(chance.uniform(0, 90) for _ in range(2))
    if chance.random() < 0.5:
        rule["facing"] = chance.choice(("up", "down"))
    return rule


def _point(chance: random.Random, axes: int) -> tuple[float, ...]:
    far = chance.random() < 0.3
    return tuple(chance.uniform(0, 900) + (base if far else 0) for base in (680000.0, 4160000.0, 0.0)[:axes])


def _value(chance: random.Random, name: str, kind: Kind, one: project.Project, folder: Path) -> object:
    those = {"piece": one.model.pieces, "material": one.model.materials, "file": one.model.files}
    if kind.kind in those:
        return chance.choice([each.name for each in those[kind.kind]] or ["none"])
    if name == "notice":
        found = one.check()
        return chance.choice([each.name for each in (*found.notices, *found.accepted)] or ["none"])
    if name == "path":
        return folder / chance.choice(list(FILES))
    if kind.kind == "text":
        return chance.choice(NAMES) if kind.lines == "one" else chance.choice(("a\nb", "", "\ttab \\n"))
    return {"number": lambda: _number(chance, kind), "point": lambda: _point(chance, kind.axes),
            "choice": lambda: chance.choice(kind.options), "color": lambda: f"#{chance.randrange(1 << 24):06x}",
            "day": lambda: f"2027-{chance.randint(1, 12):02}-{chance.randint(1, 28):02}",
            "faces": lambda: _faces(chance, one.model)}[kind.kind]()


def _give(chance: random.Random, one: project.Project, folder: Path) -> str | None:
    """An order, if it is admitted. It gives its name if it has done anything."""
    known = {**one._orders, **orders.of_notices(one._look)}
    name = chance.choice([*known, *(each for each in known if each.endswith(".add"))] * 2 + ["file.bring", "piece.add"])
    data = {each: None if not kind.must and chance.random() < 0.1 else _value(chance, each, kind, one, folder)
            for each, kind in known[name].takes.items()
            if each not in ("bytes", "sha256") and (kind.must or each == "day" or chance.random() < 0.6)}
    if "from_" in data or "to" in data:
        corners = [sorted(chance.uniform(0, 500) for _ in range(2)) for _ in range(2)]
        data["from_"], data["to"] = zip(*corners)
    before = one.model
    with contextlib.suppress(Refused):
        one.do(name, **data)
    return name if one.model != before else None


def made(number: int, folder: Path) -> tuple[project.Project, list[Model], Counter]:
    """The project of that number, which is open, with each model it has gone through, and
    how many orders of each. Its files are left in ``folder``. One in three is saved half way,
    opened again and gone on with."""
    chance, count = random.Random(number), Counter()
    for name, inside in FILES.items():
        (folder / name).parent.mkdir(exist_ok=True)
        (folder / name).write_bytes(inside)
    one = project.new(ANCHORS, seen_in=chance.choice(("metric_kpa", "imperial_psf")), author=chance.choice(("", "Ana")))
    half = number % 3 == 0
    for part in range(2 if half else 1):
        if part:
            one.save(folder / f"start{number}", over=True)
            one.close()
            one = project.open(ANCHORS, folder / f"start{number}.exa")
        went = [one.model]
        for _ in range(chance.randint(4, 30)):
            if chance.random() < 0.15:
                with one.step():
                    gave = [_give(chance, one, folder) for _ in range(chance.randint(2, 4))]
            elif chance.random() < 0.05 and len(went) > 1:
                one.undo()
                went.pop()
                continue
            else:
                gave = [_give(chance, one, folder)]
            count.update(name for name in gave if name)
            if one.model != went[-1]:
                went.append(one.model)
    return one, went, count


def check(number: int, folder: Path) -> tuple[Counter, str]:
    """Save and open it, undo it to the beginning and do it again, and repeat its script:
    each time it has to be the same model. It gives what it has been made with, and the model
    as it is written."""
    one, went, count = made(number, folder)
    with one:
        last, script = went[-1], one.script()
        assert one.model == last
        text = written.write(last, "example_anchors", "0.1.0")
        assert written.read(text).model == last, "written"
        stood = [step.orders for step in one._done]
        for before in reversed(went[:-1]):
            one.undo()
            assert one.model == before, "undone"
        assert not one.undo(), "more steps than changes"
        for after in went[1:]:
            one.redo()
            assert one.model == after, "done again"
        assert one.script() == script, "the script after doing it again"
        one.save(folder / "saved", over=True)
    with project.open(ANCHORS, folder / "saved.exa") as two:
        assert two.model == last, "saved"
        assert all(two.copy_of(each.name).read_bytes() in FILES.values() for each in last.files), "the copies"
    _again(number, folder, script, last, stood)
    return count + Counter(projects=1, steps=len(stood), together=sum(len(each) > 1 for each in stood), files=len(last.files)), text


def _again(number: int, folder: Path, script: str, last: Model, stood: list[tuple]) -> None:
    """In another folder, where each file has another name."""
    place = folder / f"again{number}"
    place.mkdir()
    for at, inside in enumerate(FILES.values()):
        (place / f"{at}.txt").write_bytes(inside)
    if number % 3 == 0:
        (folder / f"start{number}.exa").rename(place / f"start{number}.exa")
    (place / "again.py").write_text(script, encoding="utf-8")
    with contextlib.redirect_stderr(io.StringIO()):
        left = runpy.run_path(str(place / "again.py"))["one"]
    assert left.model == last, "the script"
    assert [step.orders for step in left._done] == stood, "the steps of the script"


class _NoWindow:
    """Nothing of the window can be loaded."""

    def find_spec(self, name: str, path: object = None, target: object = None) -> None:
        if name.split(".")[0] in _WINDOW:
            raise ModuleNotFoundError(f"no {name} here", name=name)


def _main(first: int, last: int) -> None:
    sys.meta_path.insert(0, _NoWindow())
    count, wrong, models = Counter(), [], []
    with tempfile.TemporaryDirectory(prefix="ogr3d-test-") as folder:
        for number in range(first, last):
            try:
                made_with, text = check(number, Path(folder))
                count += made_with
                models.append(text)
            except Exception:
                wrong.append(f"{number}: {traceback.format_exc()}")
    print(json.dumps({"count": count, "wrong": wrong, "models": models, "window": sorted(set(_WINDOW) & sys.modules.keys())}))


if __name__ == "__main__":
    _main(int(sys.argv[1]), int(sys.argv[2]))

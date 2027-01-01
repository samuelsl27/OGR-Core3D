# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""A project while it is being worked on: its model, and the orders that change it.

    with project.new(PROGRAM) as one:
        one.do("project.set", title="North slope")

Numbers are always in the units of the file: m, kN, kPa, s, t, kJ and degrees, with
compression positive.
"""
from __future__ import annotations

import os
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import NamedTuple

from . import archive, notices, orders, units
from . import model as models
from .addon import Addon
from .archive import Desk
from .model import Model
from .notices import Notice, Refused
from .orders import Said

__all__ = ["Project", "new"]


#: The units that are said of a new project, and what each one measures.
_SAID = {"length": "length", "force": "force", "stress": "pressure", "weight": "unit_weight"}


class _Step(NamedTuple):
    before: Model
    after: Model
    orders: tuple[Said, ...]


class Project:
    """A project that is open. It is made with :func:`new`, and it is closed when it is not
    needed any more, or with ``with``."""

    #: What there was to tell when it was made.
    told: tuple[Notice, ...]

    def __init__(self, program: Addon, model: Model, told: tuple[Notice, ...] = ()) -> None:
        self.told = told
        self._program = program
        self._desk = Desk()
        self._model = model
        self._done: list[_Step] = []
        self._undone: list[_Step] = []
        self._inside: list[list[Said]] = []

    @property
    def model(self) -> Model:
        """What it describes now. It is never changed: after an order there is another one."""
        return self._model

    def do(self, order: str, /, **data: object) -> tuple[Notice, ...]:
        """Give an order, by its name and with its data, and get what there is to tell.
        Raises ``Refused``, which says why, if it cannot be done: then nothing changes."""
        known = orders.common()
        if order not in known:
            raise Refused(notices.NO_SUCH_ORDER.notice(name=str(order), names=tuple(known)))
        before = self._model
        data = {name: os.fspath(one) if isinstance(one, os.PathLike) else one for name, one in data.items()}
        done, said = orders.perform(known[order], before, data, self._desk)
        if done.model != before:
            self._model = done.model
            if self._inside:
                self._inside[-1].append(said)
            else:
                self._keep(before, (said,))
        return done.told

    @contextmanager
    def step(self) -> Iterator[None]:
        """All the orders that are given inside are undone at once. If anything fails, none
        of them has been done."""
        before, mine = self._model, []
        self._inside.append(mine)
        try:
            yield
        except BaseException:
            self._inside.pop()
            self._model = before
            raise
        self._inside.pop()
        if self._inside:
            self._inside[-1].extend(mine)
        elif self._model != before:
            self._keep(before, tuple(mine))

    def undo(self) -> tuple[str, ...]:
        """Go back to how it was before the last step. It gives the names of its orders, and
        none if there is nothing to undo."""
        return self._go(self._done, self._undone, "before")

    def redo(self) -> tuple[str, ...]:
        """Do again the last step that was undone, if no other one has been given since."""
        return self._go(self._undone, self._done, "after")

    def copy_of(self, file: str) -> Path:
        """Where the copy of a file is, by the name that it has in the project. It is to be
        read and not to be written, and it is there until the project is closed. Raises
        ``Refused`` if there is none called like that."""
        return self._desk.path(self._file(file).sha256)

    def is_same(self, file: str, path: str | os.PathLike[str]) -> bool:
        """Whether the file in ``path`` is the one that was brought as ``file``, the name
        that it has in the project. Raises ``Refused`` if it cannot be read, or if there is
        none called like that."""
        one = self._file(file)
        return archive.is_same(os.fspath(path), archive.Copy(one.bytes, one.sha256), ())

    def close(self) -> None:
        """Leave it. What has not been saved is lost."""
        self._desk.close()

    def __enter__(self) -> Project:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def _file(self, name: str) -> models.File:
        return models.find(self._model, orders.by_name(self._model)("file", name, ()))

    def _keep(self, before: Model, said: tuple[Said, ...]) -> None:
        self._done.append(_Step(before, self._model, said))
        self._undone.clear()

    def _go(self, here: list[_Step], there: list[_Step], to: str) -> tuple[str, ...]:
        if self._inside:
            raise RuntimeError("a step cannot be undone in the middle of another one")
        if not here:
            return ()
        step = here.pop()
        there.append(step)
        self._model = getattr(step, to)
        return tuple(said.order for said in step.orders)


def new(program: Addon, *, seen_in: str = "metric_kpa", author: str = "", company: str = "") -> Project:
    """A project with nothing in it, of ``program``. ``seen_in`` is the system of units it
    is seen in, one of those of :mod:`ogr3d_core.units`. Nothing is taken from the computer
    or from another project. Raises ``Refused`` if one of them cannot be."""
    said = {"seen_in": seen_in, "author": author, "company": company}
    given = orders.take(orders.as_in("project", *said, must=True), said, (), orders.by_name(models.empty()))
    nothing = models.empty()
    in_units = {name: units.label(quantity, seen_in) for name, quantity in _SAID.items()}
    return Project(program, nothing._replace(project=nothing.project._replace(**given)), (notices.UNITS.notice(**in_units),))

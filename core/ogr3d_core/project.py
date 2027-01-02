# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""A project while it is being worked on: its model, and the orders that change it.

    with project.new(PROGRAM) as one:
        one.do("project.set", title="North slope")
        one.save("north")

Numbers are always in the units of the file: m, kN, kPa, s, t, kJ and degrees, with
compression positive.
"""
from __future__ import annotations

import os
from collections.abc import Callable, Iterable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import NamedTuple

from . import addon, archive, fingerprint, form, kinds, notices, orders, review, script, units, written
from . import model as models
from .addon import Addon
from .archive import Desk, Mark
from .kinds import Record
from .model import Model
from .notices import Level, Notice, Refused
from .orders import Said

__all__ = ["Check", "Project", "new", "open"]


#: A folder or a project, or several of them.
Places = str | os.PathLike[str] | Iterable[str | os.PathLike[str]]
#: The units that are said of a new project, and what each one measures.
_SAID = {"length": "length", "force": "force", "stress": "pressure", "weight": "unit_weight"}


class _Step(NamedTuple):
    before: Model
    after: Model
    orders: tuple[Said, ...]


class Check(NamedTuple):
    """What there is to say of a model that has been checked: the notices, and apart, those
    that somebody has accepted."""

    notices: tuple[Notice, ...]
    accepted: tuple[Notice, ...]

    @property
    def ready(self) -> bool:
        """Whether it can be calculated. It cannot while there is a notice that stops it."""
        return not any(one.level is Level.STOPS for one in self.notices)


class Project:
    """A project that is open. It is made with :func:`new` or with :func:`open`, and it is
    closed when it is not needed any more, or with ``with``."""

    #: What there was to tell when it was made or opened.
    told: tuple[Notice, ...]

    def __init__(self, program: Addon, model: Model, told: tuple[Notice, ...] = ()) -> None:
        self.told = told
        self._program = program
        self._desk = Desk()
        self._path: str | None = None
        self._mark: Mark | None = None
        self._format = form.common()["format"]
        self._model = model
        self._done: list[_Step] = []
        self._undone: list[_Step] = []
        self._inside: list[list[Said]] = []
        self._start: script.Start | None = None
        self._tell: Callable[[Notice], None] | None = None
        self._orders = {**orders.common(), **orders.of_program(program)}

    @property
    def model(self) -> Model:
        """What it describes now. It is never changed: after an order there is another one."""
        return self._model

    @property
    def data(self) -> Record:
        """What its program keeps in it now. If it keeps nothing yet, what it starts with."""
        return self._program.kept(self._model)

    @property
    def path(self) -> Path | None:
        """The file it is in, or ``None`` if it has not been saved yet."""
        return None if self._path is None else Path(self._path)

    def do(self, order: str, /, **data: object) -> tuple[Notice, ...]:
        """Give an order, by its name and with its data, and get what there is to tell.
        Raises ``Refused``, which says why, if it cannot be done: then nothing changes."""
        with _telling(self._tell):
            return self._do(order, data)

    def _do(self, order: str, data: dict[str, object]) -> tuple[Notice, ...]:
        known = {**self._orders, **orders.of_notices(self._look)}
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
        return self._said(done.told)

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

    def check(self) -> Check:
        """Look at the whole model, and say what there is to solve before calculating, and
        then what is worth a look. Those of the same class are a single notice. One that does
        not stop the calculation can be accepted by its name, with ``notice.accept``, and told
        again with ``notice.restore``. It comes back by itself if it is about something else."""
        return Check(*(review.together(those) for those in review.accepted(self._model, self._look(self._model))))

    def fingerprint(self) -> str:
        """A text of 64 letters that changes if anything changes that reaches the calculation
        of its program, like the origin or the order of the pieces. It is the same whatever the
        names, the colors, the comments, the units it is seen in and what is of other programs.
        The engine gives the same one from the file, without Python."""
        return fingerprint.of(self._model, addon.keeps(self._program, self.data))

    def script(self, language: str = "en") -> str:
        """What has been done since it was made or opened, and has not been undone, as a
        program in Python that does it again. It says what the orders took from outside: the
        units, who did it, the days, which files, and which project it started from. Its
        comments are in ``language``, ``"en"`` or ``"es"``. Raises ``ValueError`` if its
        program does not say where Python finds it."""
        if self._inside:
            raise RuntimeError("there is no script in the middle of a step")
        if self._start is None:
            raise RuntimeError("only a project that is made with new or with open has a script")
        return script.write(self._program, self._start, (step.orders for step in self._done), self._path, language)

    def copy_of(self, file: str) -> Path:
        """Where the copy of a file is, by the name that it has in the project. It is to be
        read and not to be written, and it is there until the project is closed. Raises
        ``Refused`` if there is none called like that, or if it is damaged."""
        one = self._file(file)
        for said in review.damaged(self._model._replace(files=(one,)), self._desk.not_right((one,))):
            raise Refused(said._replace(level=Level.REFUSES))
        return self._desk.path(one.sha256)

    def is_same(self, file: str, path: str | os.PathLike[str]) -> bool:
        """Whether the file in ``path`` is the one that was brought as ``file``, the name
        that it has in the project. Raises ``Refused`` if it cannot be read, or if there is
        none called like that."""
        one = self._file(file)
        return archive.is_same(os.fspath(path), archive.Copy(one.bytes, one.sha256), ())

    def save(self, path: str | os.PathLike[str] | None = None, *, over: bool = False) -> tuple[Notice, ...]:
        """Write it in its file, or in ``path``, which is its file from then on, and get what
        there is to tell. A new project is given the extension of its program, if ``path``
        does not have it, and one that was opened, the one it had. What was done can still be
        undone. Raises ``Refused`` if it cannot be written, and also, unless it is confirmed
        with ``over``, if there is another file there, or its own has been changed since by
        something else. Then nothing changes."""
        if self._inside:
            raise RuntimeError("a project cannot be saved in the middle of a step")
        with _telling(self._tell):
            return self._save(path, over)

    def _save(self, path: str | os.PathLike[str] | None, over: bool) -> tuple[Notice, ...]:
        where = self._path if path is None else self._place(os.fspath(path))
        if where is None:
            raise Refused(notices.NO_PLACE.notice())
        text = written.write(self._model, self._program.name, self._program.version)
        mark = self._mark if self._path is not None and _is_one(where, self._path) else None
        self._mark = archive.save(where, text, self._model.files, self._desk, mark, over)
        before, self._path, self._format = self._format, where, form.common()["format"]
        return self._said((notices.FORMAT_PASSED.notice(found=before, known=self._format),) if before < self._format else ())

    def close(self) -> None:
        """Leave it. What has not been saved is lost."""
        self._desk.close()

    def __enter__(self) -> Project:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def _said(self, told: tuple[Notice, ...]) -> tuple[Notice, ...]:
        for one in told if self._tell else ():
            self._tell(one)
        return told

    def _look(self, model: Model) -> tuple[Notice, ...]:
        """All that there is to say of ``model``, one by one: first what stops it."""
        mine = self._program
        found = (*review.apart(review.impossible(model), mine.name, mine.groups),
                 *review.damaged(model, self._desk.not_right(model.files)), *review.unfinished(model, mine.needs),
                 *addon.looked(mine, model), *review.doubtful(model))
        return tuple(sorted(found, key=lambda one: one.level is not Level.STOPS))

    def _file(self, name: str) -> models.File:
        return models.find(self._model, orders.by_name(self._model)("file", name, ()))

    def _place(self, path: str) -> str:
        """Where that is, with the extension that the project has to have."""
        if not path:
            raise Refused(notices.NO_PLACE.notice())
        if os.path.basename(path) in ("", ".", ".."):
            raise Refused(notices.IS_A_FOLDER.notice(path=path))
        extension = os.path.splitext(self._path)[1] if self._path else self._program.extension
        if not path.casefold().endswith((extension.casefold(), self._program.extension.casefold())):
            path += extension
        if "\0" in path or os.name == "nt" and os.path.isreserved(path):
            raise Refused(notices.NAME_NOT_ADMITTED.notice(name=kinds.shown(os.path.basename(path))))
        path = os.path.abspath(path)
        if os.path.isdir(archive.reach(path)):
            raise Refused(notices.IS_A_FOLDER.notice(path=path))
        if not os.path.isdir(archive.reach(os.path.dirname(path))):
            raise Refused(notices.NO_FOLDER.notice(path=os.path.dirname(path)))
        return path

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


@contextmanager
def _telling(tell: Callable[[Notice], None] | None) -> Iterator[None]:
    """What is refused inside is also given to ``tell``, which knows in which language."""
    try:
        yield
    except Refused as error:
        if tell:
            tell(error.notice)
        raise


def _is_one(path: str, other: str) -> bool:
    """Whether the two are the same file, and it is there."""
    path, other = archive.reach(path), archive.reach(other)
    return os.path.exists(path) and os.path.exists(other) and os.path.samefile(path, other)


def new(program: Addon, *, seen_in: str = "metric_kpa", author: str = "", company: str = "", look_in: Places = (),
        tell: Callable[[Notice], None] | None = None) -> Project:
    """A project with nothing in it, of ``program``. ``seen_in`` is the system of units it
    is seen in, one of those of :mod:`ogr3d_core.units`. Nothing is taken from the computer
    or from another project.

    ``look_in`` is for a script: the folders, and the projects, where a file is looked for
    if its order says its ``bytes`` and its ``sha256``. First by what it has inside, and then
    by its name; if it is not the same one, it is told. ``tell`` is given each notice as it
    comes, and also why something is refused. Raises ``Refused`` if something of this cannot
    be."""
    said = {"seen_in": seen_in, "author": author, "company": company}
    with _telling(tell):
        given = orders.take(orders.as_in("project", *said, must=True), said, (), orders.by_name(models.empty()))
        desk = Desk(look_in)
    nothing = models.empty()
    in_units = {name: units.label(quantity, seen_in) for name, quantity in _SAID.items()}
    one = Project(program, nothing._replace(project=nothing.project._replace(**given)), (notices.UNITS.notice(**in_units),))
    one._desk, one._start, one._tell = desk, script.Start(given), tell
    one._said(one.told)
    return one


def open(program: Addon, path: str | os.PathLike[str], *, stamp: str = "", look_in: Places = (),
         tell: Callable[[Notice], None] | None = None) -> Project:
    """The project that is in ``path``, made by ``program`` or by another one. What is not of
    ``program`` is kept as it is. ``stamp`` is what a script says of the project that it
    started from: if this one is another, or has changed, it is told. ``look_in`` and ``tell``
    are as in :func:`new`. Raises ``Refused``, which says what happens and how to go on, if it
    cannot be opened."""
    path = os.path.abspath(path)
    with _telling(tell):
        desk = Desk(look_in)
        try:
            read, mark = archive.load(path, desk)
            model, passed = addon.fitted(program, read.model, f"{read.program} {read.version}")
        except BaseException:
            desk.close()
            raise
    known = form.common()["format"]
    older = (notices.OLDER_FORMAT.notice(found=read.format, known=known),) if read.format < known else ()
    wrong = review.apart(review.impossible(model), program.name, program.groups)
    another = (notices.NOT_THAT_PROJECT.notice(),) if stamp not in ("", read.stamp) else ()
    one = Project(program, model, (*another, *older, *read.notices, *passed, *review.together((*wrong, *review.damaged(model, desk.damaged))),
                                   *review.strangers(model, (program.name,), program.groups)))
    one._desk, one._path, one._mark, one._format = desk, path, mark, read.format
    one._start, one._tell = script.Start({}, os.path.basename(path), read.stamp), tell
    one._said(one.told)
    return one

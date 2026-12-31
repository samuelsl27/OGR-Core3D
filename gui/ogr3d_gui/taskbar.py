# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""What the taskbar of Windows is told of a window. Without it, it calls «Python»
whatever runs on Python, and to pin the program there would be to pin Python."""
from __future__ import annotations

import ctypes
import os
import subprocess
import sys
import uuid
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from ctypes import wintypes
from typing import NamedTuple

__all__: list[str] = []  # for this repository only: not promised

#: What Windows calls ``IPropertyStore``, and the properties ``System.AppUserModel``
#: and their numbers: ``propsys.h`` and ``propkey.h`` of its development kit.
_STORE = uuid.UUID("886d8eeb-8cf2-4446-8d02-cdba1dbdcf99").bytes_le
_PROPERTIES = uuid.UUID("9f4c2855-9f79-4b39-a8d0-e1d42de1d5f3").bytes_le
_ORDER, _NAME, _PROGRAM = 2, 4, 5
#: The kinds of value that are used, ``VT_EMPTY`` and ``VT_LPWSTR``.
_NOTHING, _TEXT = 0, 31


class _Key(ctypes.Structure):
    _fields_ = (("properties", ctypes.c_char * 16), ("number", wintypes.DWORD))


class _Value(ctypes.Structure):
    _fields_ = (("kind", wintypes.USHORT), ("reserved", wintypes.USHORT * 3),
                ("text", ctypes.c_wchar_p), ("rest", ctypes.c_void_p))


class _Methods(NamedTuple):
    """An object of Windows and the table of its functions."""

    this: ctypes.c_void_p
    table: ctypes._Pointer[ctypes.c_void_p]


def tell(window: int, program: str, name: str) -> None:
    """Tell Windows that ``window``, which is its number there, is of ``program``, the
    name that is shown, and the order that opens it. :func:`forget` has to come after,
    while the window is still there. Raises ``OSError``, with nothing told, if the order
    does not fit: in Windows 11 it takes up to 255 letters."""
    # Windows uses the name and the order only if it has the two, and the program:
    # https://learn.microsoft.com/en-us/windows/win32/properties/props-system-appusermodel-relaunchdisplaynameresource
    _put(window, {_ORDER: command(), _NAME: name, _PROGRAM: program})  # first, the one that may not fit


def forget(window: int) -> None:
    """Take it away. If it is not done before the window is deleted, Windows does not get
    back what it takes up, says its guide of ``SHGetPropertyStoreForWindow``."""
    _put(window, dict.fromkeys((_ORDER, _NAME, _PROGRAM)))


def command() -> str:
    """The order that opened this program. If it was a file, or something installed, it can
    be given again from any folder."""
    order = [sys.executable, *sys.orig_argv[1:]]
    if len(order) > 1 and not order[1].startswith("-"):
        order[1] = os.path.abspath(order[1])
    return subprocess.list2cmdline(order)


def _put(window: int, values: Mapping[int, str | None]) -> None:
    with _store(window) as methods:
        put = ctypes.WINFUNCTYPE(ctypes.HRESULT, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)(methods.table[6])
        for number, text in values.items():
            value = _Value(kind=_NOTHING if text is None else _TEXT, text=text)
            put(methods.this, ctypes.byref(_Key(_PROPERTIES, number)), ctypes.byref(value))


@contextmanager
def _store(window: int) -> Iterator[_Methods]:
    """The properties of ``window``. Raises ``OSError`` if Windows does not give them."""
    this = ctypes.c_void_p()
    find = ctypes.WinDLL("shell32").SHGetPropertyStoreForWindow
    find.argtypes, find.restype = (wintypes.HWND, ctypes.c_char_p, ctypes.c_void_p), ctypes.HRESULT
    find(window, _STORE, ctypes.byref(this))
    table = ctypes.cast(this, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p)))[0]
    try:
        yield _Methods(this, table)
    finally:
        ctypes.WINFUNCTYPE(wintypes.ULONG, ctypes.c_void_p)(table[2])(this)  # Release

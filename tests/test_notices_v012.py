# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.2 (spec 002, T4; RF-45): a notice says its name, its level, what happens, where
and how to go on, in English and in Spanish, and without a window."""
from __future__ import annotations

import re
from pathlib import Path

import ogr3d_engine
from _notices import words
from _window import PROGRAM
from ogr3d_core import kinds, notices, spanish
from ogr3d_core.notices import Amount, Level, Notice, Refused, Wording, Words
from ogr3d_gui import spanish as of_the_window
from ogr3d_gui import testing

HEAVY = Wording("made_up.heavy", Level.WARNS, "{count} weigh more than {most}: {names}.", "Look at {what}.")
ES = {"{count} weigh more than {most}: {names}.": "{count} pesan más de {most}: {names}.", "Look at {what}.": "Mira {what}.",
      "the unit weight": "el peso específico", "materials": "materiales", "line": "línea"}


def _notice() -> Notice:
    return HEAVY.notice((("materials", None), ("line", 3)), ("m1", "m2"), count=2, most=Amount(27.5, "unit_weight"),
                        names=("Clay", "unit weight"), what=Words("the unit weight"))


def _wrong(wordings: list[Wording], texts: dict) -> list[str]:
    """What a list of notices has badly said: a part that is empty or has no Spanish,
    a gap that is lost in it, and a name that is used twice."""
    names = [one.name for one in wordings]
    found = [f"{name}: twice" for name in sorted(set(names)) if names.count(name) > 1]
    for one in wordings:
        for text in (one.what, one.how, *filter(None, [one.several])):
            said = texts.get(text, "")
            if not text or not said:
                found.append(f"{one.name}: «{text}» has no Spanish")
            elif sorted(re.findall(r"\{\w+\}", text)) != sorted(re.findall(r"\{\w+\}", said)):
                found.append(f"{one.name}: «{said}» has not the gaps of «{text}»")
    return found


class TestNotice:
    def test_it_is_read_in_the_two_languages(self):
        assert _notice().text() == ("Materials, line 3: 2 weigh more than 27.5 kN/m³: Clay, unit weight. "
                                    "Look at the unit weight.")
        assert _notice().text("es", ES) == ("Materiales, línea 3: 2 pesan más de 27.5 kN/m³: Clay, unit weight. "
                                            "Mira el peso específico.")

    def test_it_says_what_it_is_about(self):
        one = _notice()
        assert (one.name, one.level, one.about) == ("made_up.heavy", Level.WARNS, ("m1", "m2"))
        assert one == _notice() and one != one._replace(about=("m1",))

    def test_a_name_is_never_translated_and_goes_between_quotes(self):
        one = HEAVY.notice((("materials", "line"),), count=1, most=1, names=("line",), what="line")
        assert one.text("es", ES) == "Materiales «line»: 1 pesan más de 1: line. Mira line."

    def test_without_a_place_it_starts_by_what_happens(self):
        assert HEAVY.notice(count=1, most=1, names="A", what="B").text() == "1 weigh more than 1: A. Look at B."

    def test_a_number_is_written_with_all_its_digits_and_a_point(self):
        for number, said in ((19.0, "19"), (0.1, "0.1"), (4160789.012, "4160789.012"), (1e16, "1e+16"), (-5.0, "-5"),
                             (3, "3")):
            assert notices.said(number) == said, number
        assert notices.said(Amount(30.0, "angle")) == "30°" and notices.said(Amount(2.0, "dimensionless")) == "2"

    def test_an_order_that_is_refused_carries_its_notice(self):
        error = Refused(_notice())
        assert isinstance(error, ValueError) and error.notice == _notice() and str(error) == _notice().text()


    def test_its_level_is_read_too(self):
        assert Level.WARNS.text() == "Warning" and Level.WARNS.text("es") == "Aviso"


class TestTexts:
    def test_this_repository(self):
        found = _wrong(list(notices.WORDINGS), spanish.ES)
        assert not found, "\n".join(found)

    def test_each_text_has_its_spanish_and_none_is_left_over(self):
        asked = {one.value for one in Level} | words(Path(notices.__file__).parent) | {text for one in notices.WORDINGS for text in (one.what, one.how, one.several) if text}
        assert not asked - spanish.ES.keys(), asked - spanish.ES.keys()
        names = {kinds.label(name) for name in re.findall(r'"(\w+)": ', ogr3d_engine.model_format())}
        left = spanish.ES.keys() - asked - names - {"item", "line", "order", "path", "x", "y", "z"}
        assert not left, left

    def test_one_without_its_spanish_or_with_a_gap_lost(self):
        assert _wrong([HEAVY], ES) == []
        assert _wrong([HEAVY], {**ES, HEAVY.how: ""}) == ["made_up.heavy: «Look at {what}.» has no Spanish"]
        assert "has not the gaps" in _wrong([HEAVY], {**ES, HEAVY.how: "Mira."})[0]
        assert _wrong([HEAVY._replace(several="{count} are heavy.")], ES) == ["made_up.heavy: «{count} are heavy.» has no Spanish"]
        assert _wrong([HEAVY, HEAVY], ES) == ["made_up.heavy: twice"]

    def test_the_window_says_them_in_spanish_too(self):
        from ogr_ui.i18n import tr

        text, said = next(iter(spanish.ES.items()))
        with testing.opened(PROGRAM) as window:
            window.use_language("es")
            assert tr(text) == said != text
        both = spanish.ES.keys() & of_the_window.ES.keys()
        assert all(spanish.ES[one] == of_the_window.ES[one] for one in both), both

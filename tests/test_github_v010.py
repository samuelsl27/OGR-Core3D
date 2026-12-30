# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T34 and T35; RF-33, RF-34): GitHub prepares, compiles and tests
this repository with the same orders that AGENTS.md gives to a person. Whether they
work there can only be seen there."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = (ROOT / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8")
GUIDE = (ROOT / "AGENTS.md").read_text(encoding="utf-8")


def _missing(guide: str, work: str) -> list[str]:
    """The orders of ``guide`` that ``work`` does not give. Which Python gives them is
    written in another way in each place."""
    blocks = re.findall(r"^```powershell\n(.*?)^```$", guide, re.MULTILINE | re.DOTALL)
    orders = [order for block in blocks for order in block.splitlines()]
    assert len(orders) >= 4, orders
    given = re.findall(r"python (.+)$", work, re.MULTILINE)
    return [order for order in orders if re.sub(r"^(py -3\.14|\.venv\S+python) ", "", order) not in given]


class TestGitHub:
    def test_the_orders_are_those_of_the_guide(self):
        assert not _missing(GUIDE, WORK), _missing(GUIDE, WORK)

    def test_an_order_that_changes_in_one_place(self):
        found = _missing(GUIDE.replace('"./core[test]"', '"./core"'), WORK)
        assert len(found) == 1 and '--only-deps "./core"' in found[0], found
        assert len(_missing(GUIDE, WORK.replace("tests/_runner.py", "tests/_runner.py --fast"))) == 1

    def test_it_can_only_read_and_has_the_whole_history(self):
        assert re.findall(r"^ *permissions:\n((?: +\S.*\n)+)", WORK, re.MULTILINE) == ["  contents: read\n"]
        assert "write" not in re.sub("#.*", "", WORK) and "fetch-depth: 0" in WORK

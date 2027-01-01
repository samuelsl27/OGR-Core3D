# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""0.1.0 (spec 001, T24; RF-16, RF-17): what is promised to the programs is
written, and is what the pieces of the engine offer."""
from __future__ import annotations

import os
import subprocess
import tomllib

import _promised
import _rust
from _trees import tree
from ogr3d_core import promised
from ogr3d_core.checks.files import repository_files

GOOD = {"Cargo.toml": '[package]\nname = "p-low"\n',
        "src/lib.rs": "mod inside;\npub mod seen;\npub use inside::{add, Pair as Two};\n"
                      "/// It.\npub const LIMIT: usize = 3;\nfn hidden() {}\n",
        "src/inside.rs": """
/// Two.
#[derive(Debug, Clone)]
pub struct Pair { /** One. */ pub one: f64, two: f64 }
impl Pair {
    /// Changes them.
    pub fn swap(&mut self) {}
    fn own(&self) {}
}
impl From<f64> for Pair { fn from(one: f64) -> Self { Self { one, two: one } } }
/// The sum.
///
/// # Errors
///
/// If it is
/// too long.
///
/// # Panics
///
/// Never.
pub fn add<T>(
    pair: &Pair,
    more: T,
) -> Result<f64, String> where T: Into<f64> { Ok(pair.one) }
""",
        "src/seen/mod.rs": "/// Which.\npub enum Which { /** a */ One, /** b */ Many { how: usize }, /** c */ Pair(u8, u8) }\n"}
LISTED = {"p_low::LIMIT": "const usize",
          "p_low::Two": "struct { one: f64, .. } is Clone, Debug, From<f64>",
          "p_low::Two::swap": "fn(&mut self)",
          "p_low::add": "fn<T>(pair: &Pair, more: T) -> Result<f64, String> where T: Into<f64>\nErrors: If it is too long.",
          "p_low::seen::Which": "enum { One, Many { how: usize }, Pair(u8, u8) }"}


def _found(changes: dict | None = None) -> list:
    with tree({**GOOD, **(changes or {})}) as root:
        offered, wrong = _promised.rust(root)
    return wrong + _promised.compare(LISTED, offered)


def _changed(file: str, before: str, after: str) -> list:
    assert before in GOOD[file]
    return _found({file: GOOD[file].replace(before, after)})


class TestRust:
    def test_this_repository(self):
        offered, wrong = _promised.rust(*_promised.pieces(_rust.ENGINE))
        found = wrong + _promised.compare(promised.load().rust, offered)
        assert not found, "\n".join(found)

    def test_the_pieces_that_a_program_can_use(self):
        pieces = ["base", "door", "model", "terrain"]
        assert sorted({name.split("::")[0] for name in promised.load().rust}) == [f"ogr3d_{piece}" for piece in pieces]
        assert [folder.name for folder in _promised.pieces(_rust.ENGINE)] == pieces

    def test_a_good_one(self):
        assert _found() == []

    def test_something_more_and_something_less(self):
        found = _changed("src/lib.rs", "fn hidden", "/// More.\npub fn hidden")
        assert found == ["p_low::hidden is offered and is not in promised.toml. It is: fn()"], found
        assert _changed("src/lib.rs", "pub const", "const") == ["p_low::LIMIT is in promised.toml and is not offered"]

    def test_what_has_changed(self):
        for file, before, after in (("src/lib.rs", "usize = 3", "u32 = 3"), ("src/inside.rs", "Debug, Clone", "Debug"),
                                    ("src/inside.rs", "&mut self", "&self"), ("src/inside.rs", "pub one", "one"),
                                    ("src/inside.rs", "too long", "too short"), ("src/inside.rs", "more: T,", "more: &T,"),
                                    ("src/inside.rs", "T: Into<f64>", "T: Copy"), ("src/seen/mod.rs", "how: usize", "how: u8"),
                                    ("src/inside.rs", "impl From<f64>", "impl Into<f64>")):
            found = _changed(file, before, after)
            assert len(found) == 1 and " has changed" in found[0], (after, found)

    def test_errors_that_are_not_said(self):
        assert '"# Errors"' in _changed("src/inside.rs", "/// # Errors", "/// Errors")[0]

    def test_a_way_of_offering_that_is_not_read_is_not_left_out(self):
        for line in ("pub use inside::*;", "pub use other_library::Thing;", "pub extern crate core;"):
            found = _changed("src/lib.rs", "fn hidden() {}", line)
            assert "is not read" in found[0] or "does not say what it offers" in found[0], (line, found)


class TestReached:
    def test_rust_does_not_compile_what_is_public_and_cannot_be_reached(self):
        files = {path.relative_to(_rust.ENGINE).as_posix(): path.read_bytes()
                 for path in repository_files(_rust.ENGINE.parent) if path.is_relative_to(_rust.ENGINE)}
        for extra, code in (("", 0), ("\n/// Nobody reaches it.\npub fn loose() {}\n", 101)):
            with tree({**files, "terrain/src/probe.rs": files["terrain/src/probe.rs"] + extra.encode()}) as root:
                done = subprocess.run(["cargo", "check", "--offline", "--locked", "-p", "ogr3d-terrain"], cwd=root,
                                      capture_output=True, encoding="utf-8", stdin=subprocess.DEVNULL,
                                      env={**os.environ, "CARGO_TARGET_DIR": str(root / "target")})
            assert done.returncode == code and ("unreachable `pub` item" in done.stderr) == bool(code), done.stderr

    def test_every_piece_has_the_rules_of_the_engine(self):
        for path in _rust.ENGINE.glob("*/Cargo.toml"):
            assert tomllib.loads(path.read_text(encoding="utf-8"))["lints"] == {"workspace": True}, path

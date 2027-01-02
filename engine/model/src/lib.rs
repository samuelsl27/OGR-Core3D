// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! The model as it is written in a project.
//!
//! What a model can hold is said only here, in `format.json`, and the core of the
//! programs, in Python, asks the engine for it. With [`read`] a program reads a
//! model where there is no Python. The two read the same, and the tests look at it.

mod admit;
mod fingerprint;
mod json;
pub(crate) mod kinds;
pub(crate) mod read;
mod value;
mod way;

use ogr3d_base::{piece, Piece};

pub use read::{read, Model, Notice};
pub use value::Value;

/// This piece.
pub const PIECE: Piece = piece!();

/// What a project can hold, as JSON: each thing with what it is, its limits, the
/// value it starts with, whether it counts for the fingerprint of the model and since
/// which version of the format it is there.
pub const FORMAT: &str = include_str!("format.json");

// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! The model as it is written in a project.
//!
//! For now it says what a model can hold, and where it is said is only here: the
//! core of the programs, in Python, asks the engine for it. Reading a model and its
//! stamp come with the rest of the specification 002.

use ogr3d_base::{piece, Piece};

/// This piece.
pub const PIECE: Piece = piece!();

/// What a project can hold, as JSON: each thing with what it is, its limits, the
/// value it starts with, whether it counts for the stamp of the model and since
/// which version of the format it is there.
pub const FORMAT: &str = include_str!("format.json");

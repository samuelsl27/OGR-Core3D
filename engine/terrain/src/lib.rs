// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! The terrain.

mod probe;

use ogr3d_base::{piece, Piece};

pub use probe::{probe_table, Probe};

/// This piece.
pub const PIECE: Piece = piece!();

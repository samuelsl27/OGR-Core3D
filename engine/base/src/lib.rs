// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! What every piece of the engine needs: its errors, its version and the stamp
//! of its code. And what every door needs: that no panic gets out.
//!
//! It depends on nothing.

mod error;
mod failure;
mod piece;
pub mod stamp;

pub use error::Error;
pub use failure::{run, Failure};
pub use piece::Piece;

/// The version of the engine: that of the whole repository.
pub const VERSION: &str = env!("CARGO_PKG_VERSION");

/// This piece.
pub const PIECE: Piece = piece!();

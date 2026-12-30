// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

/// What a piece says of itself.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Piece {
    /// Its name, that of its crate.
    pub name: &'static str,
    /// Its version, that of its repository.
    pub version: &'static str,
    /// The [stamp](crate::stamp) of the code it was compiled from.
    pub stamp: &'static str,
}

/// The [`Piece`] of the crate where it is written.
///
/// Its `build.rs` has to call [`stamp::leave`](crate::stamp::leave).
#[macro_export]
macro_rules! piece {
    () => {
        $crate::Piece { name: env!("CARGO_PKG_NAME"), version: env!("CARGO_PKG_VERSION"), stamp: env!("OGR3D_STAMP") }
    };
}

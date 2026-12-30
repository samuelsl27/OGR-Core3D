// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! What the doors from Python to an engine share: the one of this repository, and
//! that of each program.
//!
//! Only a door uses it. No piece that calculates knows that Python exists.

mod table;

use ogr3d_base::{piece, Error, Failure, Piece};
use pyo3::exceptions::{PyRuntimeError, PyValueError};
use pyo3::prelude::*;

pub use table::Table;

/// This piece.
pub const PIECE: Piece = piece!();

/// Does `work` leaving the other threads of Python free.
///
/// # Errors
///
/// A `ValueError` with the error of `work`, or a `RuntimeError` with the message
/// of its panic. A program can catch both, and go on.
pub fn run<T: Send>(py: Python<'_>, work: impl FnOnce() -> Result<T, Error> + Send) -> PyResult<T> {
    py.detach(|| ogr3d_base::run(work)).map_err(|failure| match failure {
        Failure::Given(error) => PyValueError::new_err(error.to_string()),
        Failure::Inside(_) => PyRuntimeError::new_err(failure.to_string()),
    })
}

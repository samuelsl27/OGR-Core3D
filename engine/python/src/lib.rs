// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! The door from Python to the engine: the module `ogr3d_engine._native`.
//!
//! It only turns what Python gives into what a piece takes, and back. What it
//! offers is not for programs: they use the package `ogr3d_engine`.

use ogr3d_base::{piece, Piece};
use ogr3d_door::Table;
use pyo3::prelude::*;

const PIECES: [Piece; 5] = [ogr3d_base::PIECE, ogr3d_model::PIECE, ogr3d_terrain::PIECE, ogr3d_door::PIECE, piece!()];

#[pyfunction]
fn version() -> &'static str {
    ogr3d_base::VERSION
}

#[pyfunction]
fn pieces() -> Vec<(&'static str, &'static str, &'static str)> {
    PIECES.iter().map(|piece| (piece.name, piece.version, piece.stamp)).collect()
}

#[pyfunction]
fn probe_table(py: Python<'_>, table: &Bound<'_, PyAny>) -> PyResult<(usize, Vec<f64>)> {
    let table = Table::from_python(table)?;
    let rows = table.rows();
    ogr3d_door::run(py, || ogr3d_terrain::probe_table(rows)).map(|probe| (probe.rows, probe.sums))
}

#[pyfunction]
fn model_format() -> &'static str {
    ogr3d_model::FORMAT
}

/// Fails on purpose, for the tests: a real mistake cannot be asked for.
#[pyfunction]
fn fail_inside(py: Python<'_>, message: String) -> PyResult<()> {
    ogr3d_door::run(py, || panic!("{message}"))
}

#[pymodule]
fn _native(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(version, module)?)?;
    module.add_function(wrap_pyfunction!(pieces, module)?)?;
    module.add_function(wrap_pyfunction!(probe_table, module)?)?;
    module.add_function(wrap_pyfunction!(model_format, module)?)?;
    module.add_function(wrap_pyfunction!(fail_inside, module)?)
}

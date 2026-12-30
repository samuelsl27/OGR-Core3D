// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

use numpy::PyReadonlyArray2;
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;

/// A table of numbers that came from Python.
pub struct Table<'py>(Kept<'py>);

enum Kept<'py> {
    /// An array of NumPy, where it is: a big one is not copied.
    Array(PyReadonlyArray2<'py, f64>),
    /// Anything else with rows, already read.
    Rows(Vec<Vec<f64>>),
}

impl<'py> Table<'py> {
    /// Reads an array of NumPy, or anything else that has rows of numbers.
    ///
    /// # Errors
    ///
    /// A `ValueError` that says in which row and column there is something that
    /// is not a number. Whether the rows are as long as each other is for who
    /// uses them.
    pub fn from_python(table: &Bound<'py, PyAny>) -> PyResult<Self> {
        if let Ok(array) = table.extract::<PyReadonlyArray2<'py, f64>>() {
            // one kept by columns, or a part of another one, has no rows to lend
            return Ok(Self(if array.as_array().is_standard_layout() {
                Kept::Array(array)
            } else {
                Kept::Rows(array.as_array().outer_iter().map(|row| row.to_vec()).collect())
            }));
        }
        let rows = table.try_iter().map_err(|_| PyValueError::new_err("it is not a table: it has no rows"))?;
        rows.enumerate()
            .map(|(row, cells)| read_row(&cells?, row + 1))
            .collect::<PyResult<_>>()
            .map(|rows| Self(Kept::Rows(rows)))
    }

    /// Its rows, one after another. They can go to another thread.
    pub fn rows(&self) -> Box<dyn Iterator<Item = &[f64]> + Send + '_> {
        match &self.0 {
            Kept::Array(array) => {
                let (count, columns) = array.as_array().dim();
                let values = array.as_slice().expect("it was looked at when it came in");
                Box::new((0..count).map(move |row| &values[row * columns..(row + 1) * columns]))
            }
            Kept::Rows(rows) => Box::new(rows.iter().map(Vec::as_slice)),
        }
    }
}

fn read_row(cells: &Bound<'_, PyAny>, row: usize) -> PyResult<Vec<f64>> {
    let cells = cells.try_iter().map_err(|_| PyValueError::new_err(format!("row {row} is not a row of numbers")))?;
    cells
        .enumerate()
        .map(|(column, cell)| {
            let cell = cell?;
            cell.extract().map_err(|_| {
                let said = cell.repr().map_or_else(|_| "it".to_string(), |said| said.to_string());
                PyValueError::new_err(format!("row {row}, column {}: {said} is not a number", column + 1))
            })
        })
        .collect()
}

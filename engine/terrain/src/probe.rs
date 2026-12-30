// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

use ogr3d_base::Error;

/// What [`probe_table`] says of a table.
#[derive(Debug, Clone, PartialEq)]
pub struct Probe {
    /// How many rows it has.
    pub rows: usize,
    /// The sum of each column.
    pub sums: Vec<f64>,
}

/// Counts the rows of a table and adds up each of its columns.
///
/// It is not a calculation of geotechnics, and its numbers have no units. It is
/// here to see data go through the engine, until this piece has a real
/// operation. It adds from the first row to the last, with nothing to make up
/// for rounding: the same table always gives the same bits.
///
/// # Errors
///
/// If the table has no rows or no columns, a row is longer or shorter than the
/// first one, or a value is not a finite number. It says where.
pub fn probe_table<R: AsRef<[f64]>>(rows: impl IntoIterator<Item = R>) -> Result<Probe, Error> {
    let mut count = 0;
    let mut sums: Vec<f64> = Vec::new();
    for row in rows {
        let row = row.as_ref();
        count += 1;
        if count == 1 {
            sums.resize(row.len(), 0.0);
        } else if row.len() != sums.len() {
            let (here, first) = (row.len(), sums.len());
            return Err(Error::new(format!("columns in row {count}: {here}, and in row 1: {first}")));
        }
        for (column, (sum, value)) in sums.iter_mut().zip(row).enumerate() {
            if !value.is_finite() {
                let column = column + 1;
                return Err(Error::new(format!("row {count}, column {column}: {value} is not a finite number")));
            }
            *sum += value;
        }
    }
    if count == 0 {
        return Err(Error::new("the table has no rows"));
    }
    if sums.is_empty() {
        return Err(Error::new("the table has no columns"));
    }
    Ok(Probe { rows: count, sums })
}

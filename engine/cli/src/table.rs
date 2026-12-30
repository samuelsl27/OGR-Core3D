// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

use ogr3d_base::Error;

/// The rows of a table written as text: a line for each one, its columns parted
/// by semicolons, and decimals with a point. Whether they are all as long is not
/// looked at here.
pub(crate) fn read(text: &str) -> Result<Vec<Vec<f64>>, Error> {
    // some programs of Windows start a text with this mark
    let text = text.strip_prefix('\u{feff}').unwrap_or(text);
    text.lines().enumerate().map(|(row, line)| read_row(line, row + 1)).collect()
}

fn read_row(line: &str, row: usize) -> Result<Vec<f64>, Error> {
    let cells = line.split(';').map(str::trim).enumerate();
    cells
        .map(|(column, cell)| {
            cell.parse().map_err(|_| {
                let place = format!("row {row}, column {}", column + 1);
                Error::new(if cell.is_empty() {
                    format!("{place} is empty")
                } else if cell.contains(',') {
                    format!("{place}: «{cell}» has a comma. Decimals go with a point, and semicolons part the columns")
                } else {
                    format!("{place}: «{cell}» is not a number")
                })
            })
        })
        .collect()
}

// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! Spec 001, T11 (RF-3, RF-6).

use ogr3d_terrain::{probe_table, Probe, PIECE};

const NONE: [[f64; 0]; 0] = [];

fn error<const N: usize>(rows: [&[f64]; N]) -> String {
    probe_table(rows).unwrap_err().to_string()
}

#[test]
fn the_sum_of_a_million_rows_is_exact() {
    // 1 + 2 + … + n = n(n + 1)/2, and every partial sum is a whole number
    // below 2^53, so there is nothing to round: no tolerance
    let n = 1_000_000_u32;
    let values: Vec<f64> = (1..=n).flat_map(|i| [f64::from(i), -f64::from(i), f64::from(i) / 4.0]).collect();
    let probe = probe_table(values.as_chunks::<3>().0).unwrap();
    assert_eq!(probe.rows, 1_000_000);
    assert_eq!(probe.sums, [500_000_500_000.0, -500_000_500_000.0, 125_000_125_000.0]);
}

#[test]
fn one_row_and_one_column() {
    let one_row = probe_table([[1.5, 2.0, -3.25]]).unwrap();
    assert_eq!(one_row, Probe { rows: 1, sums: vec![1.5, 2.0, -3.25] });
    let one_column = probe_table([[1.5], [2.0], [-3.25]]).unwrap();
    assert_eq!(one_column, Probe { rows: 3, sums: vec![0.25] });
}

#[test]
fn an_empty_table() {
    assert_eq!(probe_table(NONE).unwrap_err().to_string(), "the table has no rows");
    assert_eq!(error([&[], &[]]), "the table has no columns");
}

#[test]
fn rows_of_different_length_say_which() {
    assert_eq!(error([&[1.0, 2.0], &[3.0, 4.0], &[5.0]]), "columns in row 3: 1, and in row 1: 2");
    assert_eq!(error([&[1.0], &[3.0, 4.0]]), "columns in row 2: 2, and in row 1: 1");
    assert_eq!(error([&[1.0], &[]]), "columns in row 2: 0, and in row 1: 1");
}

#[test]
fn what_is_not_a_finite_number_says_where() {
    let nan = f64::NAN;
    assert_eq!(error([&[1.0, 2.0], &[3.0, nan]]), "row 2, column 2: NaN is not a finite number");
    assert_eq!(error([&[f64::INFINITY]]), "row 1, column 1: inf is not a finite number");
    assert_eq!(error([&[1.0, f64::NEG_INFINITY, nan]]), "row 1, column 2: -inf is not a finite number");
}

#[test]
fn the_piece_says_the_stamp_of_this_folder() {
    let here = ogr3d_base::stamp::of(env!("CARGO_MANIFEST_DIR").as_ref()).unwrap();
    assert_eq!((PIECE.name, PIECE.stamp), ("ogr3d-terrain", here.as_str()));
}

// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! Spec 002, T2 (RF-53).

use ogr3d_model::PIECE;

#[test]
fn the_piece_says_the_stamp_of_this_folder() {
    let here = ogr3d_base::stamp::of(env!("CARGO_MANIFEST_DIR").as_ref()).unwrap();
    assert_eq!((PIECE.name, PIECE.stamp), ("ogr3d-model", here.as_str()));
}

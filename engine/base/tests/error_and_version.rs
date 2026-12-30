// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! Spec 001, T9 (RF-1).

use ogr3d_base::{Error, VERSION};

#[test]
fn an_error_says_what_it_was_told() {
    let error: Box<dyn std::error::Error> = Box::new(Error::new("row 2 is empty"));
    assert_eq!(error.to_string(), "row 2 is empty");
}

#[test]
fn the_version_has_its_three_numbers() {
    let numbers = VERSION.split('-').next().unwrap();
    assert_eq!(numbers.split('.').filter(|n| n.parse::<u32>().is_ok()).count(), 3, "{VERSION}");
}

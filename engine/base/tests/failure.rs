// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! Spec 001, T14 (RF-7).

use ogr3d_base::{run, Error, Failure};

#[test]
fn what_goes_well_and_what_was_given_wrong_pass_as_they_are() {
    assert_eq!(run(|| Ok(3)), Ok(3));
    assert_eq!(run::<()>(|| Err(Error::new("no"))), Err(Failure::Given(Error::new("no"))));
}

#[test]
fn a_panic_becomes_its_message() {
    let row = 7;
    let said = |failure: Result<(), Failure>| failure.unwrap_err().to_string();
    assert_eq!(said(run(|| panic!("fixed"))), "the engine failed inside: fixed");
    assert_eq!(said(run(|| panic!("in row {row}"))), "the engine failed inside: in row 7");
    assert_eq!(said(run(|| std::panic::panic_any(3))), "the engine failed inside, and it did not say why");
    let nothing: Vec<f64> = Vec::new();
    let first = run(|| Ok(nothing[0])).unwrap_err().to_string();
    assert!(first.contains("index out of bounds"), "{first}");
}

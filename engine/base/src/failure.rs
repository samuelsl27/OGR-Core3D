// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

use crate::Error;
use std::fmt;
use std::panic::{catch_unwind, AssertUnwindSafe};

/// Why a work of the engine did not end.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Failure {
    /// What it was given is wrong.
    Given(Error),
    /// The engine made a mistake: the message of its panic, if it had one.
    Inside(Option<String>),
}

impl fmt::Display for Failure {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Given(error) => error.fmt(f),
            Self::Inside(Some(message)) => write!(f, "the engine failed inside: {message}"),
            Self::Inside(None) => f.write_str("the engine failed inside, and it did not say why"),
        }
    }
}

impl std::error::Error for Failure {}

/// Does `work` without letting a panic through.
///
/// It is for the doors: a panic that crosses into another language can close
/// the program of whoever called. `work` gives nothing if it panics, so it must
/// not leave half done anything that others will read.
///
/// # Errors
///
/// The error of `work`, or the message of its panic.
pub fn run<T>(work: impl FnOnce() -> Result<T, Error>) -> Result<T, Failure> {
    match catch_unwind(AssertUnwindSafe(work)) {
        Ok(done) => done.map_err(Failure::Given),
        Err(panic) => {
            let fixed = panic.downcast_ref::<&str>().map(|message| (*message).to_string());
            Err(Failure::Inside(fixed.or_else(|| panic.downcast_ref::<String>().cloned())))
        }
    }
}

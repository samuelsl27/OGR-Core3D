// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

use std::fmt;

/// What is wrong with what a piece was given, in words: what, and where.
///
/// Rows and columns are counted from 1, as a person does. A mistake of the
/// engine itself is not one of these: it panics, and whoever calls from
/// outside turns that into an error of its own.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Error(String);

impl Error {
    /// An error that says `message`: a sentence without capital nor full stop.
    pub fn new(message: impl Into<String>) -> Self {
        Self(message.into())
    }
}

impl fmt::Display for Error {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(&self.0)
    }
}

impl std::error::Error for Error {}

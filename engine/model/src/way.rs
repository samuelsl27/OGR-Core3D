// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! Where something is in a model, to say it: `pieces 2, material`.

use ogr3d_base::Error;
use std::fmt::{self, Write};

/// Which one of several it is.
#[derive(Clone, Debug, PartialEq)]
pub(crate) enum Which {
    Only,
    Number(usize),
    Name(String),
}

/// A step of the way: what it is, and which one.
#[derive(Clone, Debug, PartialEq)]
pub(crate) struct Step(pub(crate) String, pub(crate) Which);

/// The way to a thing, from the outside in. Each step is in the one before.
pub(crate) enum Way<'a> {
    Top,
    In(&'a Way<'a>, Step),
}

impl Way<'_> {
    /// The way to a datum of this thing. Its name is said with spaces.
    pub(crate) fn to(&self, name: &str) -> Way<'_> {
        Way::In(self, Step(name.trim_end_matches('_').replace('_', " "), Which::Only))
    }

    /// The way to one of the several that this thing has.
    pub(crate) fn one(&self, which: Which) -> Way<'_> {
        match self {
            Way::In(before, Step(what, Which::Only)) => Way::In(before, Step(what.clone(), which)),
            _ => Way::In(self, Step("item".into(), which)),
        }
    }

    pub(crate) fn steps(&self) -> Vec<Step> {
        match self {
            Way::Top => Vec::new(),
            Way::In(before, step) => {
                let mut steps = before.steps();
                steps.push(step.clone());
                steps
            }
        }
    }

    /// That `what` happens here.
    pub(crate) fn error(&self, what: impl fmt::Display) -> Error {
        match self {
            Way::Top => Error::new(what.to_string()),
            _ => Error::new(format!("{}: {what}", said(&self.steps()))),
        }
    }
}

pub(crate) fn said(steps: &[Step]) -> String {
    let steps: Vec<String> = steps.iter().map(ToString::to_string).collect();
    steps.join(", ")
}

impl fmt::Display for Step {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        let Self(what, which) = self;
        f.write_str(what)?;
        match which {
            Which::Only => Ok(()),
            Which::Number(number) => write!(f, " {number}"),
            Which::Name(name) => {
                f.write_char(' ')?;
                quoted(name, f)
            }
        }
    }
}

/// A text that comes from the project, which is not to be trusted: in one line,
/// and not too long.
pub(crate) fn quoted(said: &str, f: &mut fmt::Formatter<'_>) -> fmt::Result {
    f.write_char('«')?;
    for letter in said.chars().take(80) {
        if letter.is_control() {
            write!(f, "{}", letter.escape_default())?;
        } else {
            f.write_char(letter)?;
        }
    }
    f.write_str(if said.chars().nth(80).is_some() { "...»" } else { "»" })
}

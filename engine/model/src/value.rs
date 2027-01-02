// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

use std::collections::BTreeMap;

/// Something that a model has. Numbers are in the units of the file: m, kN, kPa,
/// s, t, kJ and degrees, with compression positive.
///
/// What names a piece, a material or a file is its identity, which is a text. A
/// point, a range and a list are all a list.
#[derive(Clone, Debug, PartialEq)]
pub enum Value {
    /// Nobody has given it. It is never to be taken as a zero.
    Empty,
    /// Yes or no.
    YesNo(bool),
    /// A whole number, like how many there are of something.
    Whole(i64),
    /// A number, which is never infinite.
    Number(f64),
    /// A text, one of several options or a day.
    Text(String),
    /// Several, in their order.
    List(Vec<Value>),
    /// Several, each one with its name.
    Record(BTreeMap<String, Value>),
}

impl Value {
    /// What is called `name`. If there is nothing with that name, it is empty.
    #[must_use]
    pub fn get(&self, name: &str) -> &Value {
        match self {
            Self::Record(all) => all.get(name).unwrap_or(&Self::Empty),
            _ => &Self::Empty,
        }
    }

    /// Each one of a list, and none if it is something else.
    #[must_use]
    pub fn list(&self) -> &[Value] {
        match self {
            Self::List(all) => all,
            _ => &[],
        }
    }

    /// The text that it is, if it is one.
    #[must_use]
    pub fn text(&self) -> Option<&str> {
        match self {
            Self::Text(said) => Some(said),
            _ => None,
        }
    }
}

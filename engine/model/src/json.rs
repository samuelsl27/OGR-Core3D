// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! A text in JSON, as it is written: with its order, and without admitting a name
//! that is twice, of which most readers keep one and say nothing.

use ogr3d_base::Error;
use serde_core::de::{self, Deserialize, Deserializer, MapAccess, SeqAccess, Visitor};
use std::collections::HashSet;
use std::fmt;

#[derive(Clone, Debug, PartialEq)]
pub(crate) enum Json {
    Null,
    YesNo(bool),
    Whole(i64),
    /// Also a whole number that does not fit in the other one.
    Number(f64),
    Text(String),
    List(Vec<Json>),
    Map(Vec<(String, Json)>),
}

impl Json {
    /// What is called `name`. What is not there is the same as what is null.
    pub(crate) fn get(&self, name: &str) -> &Json {
        let Self::Map(all) = self else { return &Self::Null };
        all.iter().find(|(own, _)| own == name).map_or(&Self::Null, |(_, value)| value)
    }

    pub(crate) fn text(&self) -> Option<&str> {
        match self {
            Self::Text(said) => Some(said),
            _ => None,
        }
    }
}

/// For a message: what it is, and not all of it.
impl fmt::Display for Json {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::Null => f.write_str("nothing"),
            Self::YesNo(true) => f.write_str("yes"),
            Self::YesNo(false) => f.write_str("no"),
            Self::Whole(number) => write!(f, "{number}"),
            Self::Number(number) => write!(f, "{number:?}"),
            Self::Text(said) => super::way::quoted(said, f),
            Self::List(_) => f.write_str("a list"),
            Self::Map(_) => f.write_str("several data with their names"),
        }
    }
}

/// # Errors
///
/// If it is not well written. It says the line.
pub(crate) fn read(text: &str) -> Result<Json, Error> {
    serde_json::from_str(text).map_err(|error| {
        let said = error.to_string();
        // the line goes first, as in all that is said of a project
        let what = said.rsplit_once(" at line ").map_or(said.as_str(), |(what, _)| what);
        Error::new(format!("line {}: {what}", error.line().max(1)))
    })
}

impl<'de> Deserialize<'de> for Json {
    fn deserialize<D: Deserializer<'de>>(from: D) -> Result<Self, D::Error> {
        from.deserialize_any(Any)
    }
}

struct Any;

impl<'de> Visitor<'de> for Any {
    type Value = Json;

    fn expecting(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str("what JSON has")
    }

    fn visit_unit<E>(self) -> Result<Json, E> {
        Ok(Json::Null)
    }

    fn visit_bool<E>(self, value: bool) -> Result<Json, E> {
        Ok(Json::YesNo(value))
    }

    fn visit_i64<E>(self, value: i64) -> Result<Json, E> {
        Ok(Json::Whole(value))
    }

    fn visit_u64<E>(self, value: u64) -> Result<Json, E> {
        Ok(i64::try_from(value).map_or(Json::Number(value as f64), Json::Whole))
    }

    fn visit_f64<E>(self, value: f64) -> Result<Json, E> {
        Ok(Json::Number(value))
    }

    fn visit_str<E>(self, value: &str) -> Result<Json, E> {
        Ok(Json::Text(value.to_owned()))
    }

    fn visit_string<E>(self, value: String) -> Result<Json, E> {
        Ok(Json::Text(value))
    }

    fn visit_seq<A: SeqAccess<'de>>(self, mut those: A) -> Result<Json, A::Error> {
        let mut found = Vec::new();
        while let Some(one) = those.next_element()? {
            found.push(one);
        }
        Ok(Json::List(found))
    }

    fn visit_map<A: MapAccess<'de>>(self, mut those: A) -> Result<Json, A::Error> {
        let (mut found, mut names) = (Vec::new(), HashSet::new());
        while let Some((name, value)) = those.next_entry::<String, Json>()? {
            if !names.insert(name.clone()) {
                return Err(de::Error::custom(format!("{name} is written twice")));
            }
            found.push((name, value));
        }
        Ok(Json::Map(found))
    }
}

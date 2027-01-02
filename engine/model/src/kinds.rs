// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! What each thing of a project is, and its limits. They are read from
//! `format.json`, those of every project, and from the project itself, those of a
//! program and those of a group of properties.
//!
//! The core of the programs does the same in Python, and the two have to admit
//! the same descriptions. So here nothing is let pass that is not known.

use super::admit::Reading;
use super::json::{self, Json};
use super::value::Value;
use super::way::Way;
use std::collections::{BTreeMap, HashSet};

/// Up to here, a number of 64 bits has every whole number.
pub(crate) const MOST_WHOLE: i64 = 1 << 53;

/// What every project can hold.
pub(crate) struct Format {
    /// The version.
    pub(crate) number: i64,
    /// What can be measured, and its unit.
    pub(crate) quantities: BTreeMap<String, String>,
    /// How it is said where some faces are: those of a piece or of two...
    pub(crate) rule: Kind,
    /// ... and only one.
    pub(crate) face: Kind,
    pub(crate) model: Kind,
}

impl Format {
    /// It is written in this piece, so a mistake in it is not of who reads a project.
    pub(crate) fn read(text: &str) -> Self {
        let said = json::read(text).expect("the format is well written");
        let Json::Whole(number) = *said.get("format") else { panic!("the format says its version") };
        let Json::Map(all) = said.get("quantities") else { panic!("the format says what can be measured") };
        let quantities = all.iter().map(|(name, unit)| (name.clone(), unit.text().unwrap_or("").to_owned())).collect();
        let nothing = || Kind { what: What::YesNo, must: false, start: Value::Empty, counts: false, since: 1 };
        let mut format = Self { number, quantities, rule: nothing(), face: nothing(), model: nothing() };
        let places = said.get("places");
        for (name, one) in [("rule", places.get("rule")), ("face", places.get("face")), ("model", said.get("model"))] {
            let kind = Kind::read(&format, one, true).unwrap_or_else(|| panic!("the format says what a {name} is"));
            match name {
                "rule" => format.rule = kind,
                "face" => format.face = kind,
                _ => format.model = kind,
            }
        }
        format
    }

    /// What is said of the faces that `value` is about: a rule, or a single face.
    pub(crate) fn place(&self, value: &Value) -> &Kind {
        if *value.get("piece") == Value::Empty {
            &self.rule
        } else {
            &self.face
        }
    }
}

/// What a thing is.
#[derive(Clone, Debug, PartialEq)]
pub(crate) struct Kind {
    pub(crate) what: What,
    /// Whether it has to be there.
    pub(crate) must: bool,
    /// What it has if nobody says it.
    pub(crate) start: Value,
    /// Whether the calculation depends on it.
    counts: bool,
    /// The version that brought it.
    pub(crate) since: i64,
}

#[derive(Clone, Debug, PartialEq)]
pub(crate) enum What {
    Number { quantity: String, limits: Limits<f64> },
    Whole(Limits<i64>),
    YesNo,
    Text { many_lines: bool },
    Choice(Vec<String>),
    Color,
    Day,
    Point(usize),
    Range { quantity: String, limits: Limits<f64>, round: bool },
    Piece,
    Material,
    File,
    Faces,
    List { of: Box<Kind>, limits: Limits<i64> },
    Record(Vec<(String, Kind)>),
    // those that only the common part has
    Identity(char),
    Fixed(Json),
    Sha256,
    Map(Box<Kind>),
    Groups,
    Is,
    Data,
}

/// Between what a number can be: `least` and `most` can be reached, and `above`
/// and `below` cannot.
#[derive(Clone, Debug, PartialEq)]
pub(crate) struct Limits<T> {
    pub(crate) least: Option<T>,
    pub(crate) most: Option<T>,
    pub(crate) above: Option<T>,
    pub(crate) below: Option<T>,
}

impl<T: Copy + PartialOrd> Limits<T> {
    pub(crate) fn has(&self, value: T) -> bool {
        self.least.is_none_or(|least| value >= least)
            && self.most.is_none_or(|most| value <= most)
            && self.above.is_none_or(|above| value > above)
            && self.below.is_none_or(|below| value < below)
    }

    /// Whether something fits in them.
    fn good(&self) -> bool {
        if self.least.is_some() && self.above.is_some() || self.most.is_some() && self.below.is_some() {
            return false;
        }
        match (self.least.or(self.above), self.most.or(self.below)) {
            (Some(low), Some(high)) => low < high || low == high && self.above.is_none() && self.below.is_none(),
            _ => true,
        }
    }
}

/// What each kind says besides `must`, `start`, `counts` and `since`.
fn says(kind: &str) -> Option<&'static [&'static str]> {
    Some(match kind {
        "number" => &["quantity", "least", "most", "above", "below"],
        "whole" => &["least", "most"],
        "yes_no" | "color" | "day" | "piece" | "material" | "file" | "faces" => &[],
        "text" => &["lines"],
        "choice" => &["options"],
        "point" => &["axes"],
        "range" => &["quantity", "least", "most", "round"],
        "list" => &["of", "least", "most"],
        "record" => &["fields"],
        _ => return None,
    })
}

/// The same, for those that only the common part has.
fn says_in_common(kind: &str) -> Option<&'static [&'static str]> {
    Some(match kind {
        "identity" => &["letter"],
        "fixed" => &["value"],
        "map" => &["of"],
        "sha256" | "groups" | "is" | "data" => &[],
        _ => return None,
    })
}

impl Kind {
    /// What `said` describes, if it is understood. `common` is that it is of what
    /// every project has, and not of a program.
    pub(crate) fn read(format: &Format, said: &Json, common: bool) -> Option<Self> {
        let Json::Map(given) = said else { return None };
        let kind = said.get("kind").text()?;
        let known = says(kind).or_else(|| if common { says_in_common(kind) } else { None })?;
        let each = ["kind", "must", "start", "counts", "since"];
        if !given.iter().all(|(name, _)| each.contains(&name.as_str()) || known.contains(&name.as_str())) {
            return None;
        }
        let there = |name: &str| given.iter().find(|(own, _)| own == name).map(|(_, value)| value);
        let yes_no = |name: &str, unsaid: bool| match there(name) {
            None => Some(unsaid),
            Some(Json::YesNo(value)) => Some(*value),
            Some(_) => None,
        };
        let since = match there("since") {
            None => 1,
            Some(Json::Whole(since)) if (1..=MOST_WHOLE).contains(since) => *since,
            Some(_) => return None,
        };
        let what = Self::what(format, kind, &there, common)?;
        let (must, counts) = (yes_no("must", false)?, yes_no("counts", true)?);
        let mut read = Self { what, must, start: Value::Empty, counts, since };
        if *said.get("start") != Json::Null {
            read.start = Reading::strict(format).admit(&read, said.get("start"), &Way::Top).ok()?;
        }
        Some(read)
    }

    fn what<'a>(format: &Format, kind: &str, there: &impl Fn(&str) -> Option<&'a Json>, common: bool) -> Option<What> {
        let quantity =
            || there("quantity")?.text().filter(|said| format.quantities.contains_key(*said)).map(Into::into);
        Some(match kind {
            "number" => What::Number { quantity: quantity()?, limits: limits(there, number)? },
            "whole" => What::Whole(limits(there, whole)?),
            "yes_no" => What::YesNo,
            "text" => What::Text {
                many_lines: match there("lines").map(Json::text) {
                    None | Some(Some("one")) => false,
                    Some(Some("many")) => true,
                    Some(_) => return None,
                },
            },
            "choice" => What::Choice(options(there("options")?)?),
            "color" => What::Color,
            "day" => What::Day,
            "point" => What::Point(match there("axes") {
                None | Some(Json::Whole(3)) => 3,
                Some(Json::Whole(2)) => 2,
                Some(_) => return None,
            }),
            "range" => What::Range {
                quantity: quantity()?,
                limits: limits(there, number)?,
                round: match there("round") {
                    None => false,
                    Some(Json::YesNo(round)) => *round,
                    Some(_) => return None,
                },
            },
            "piece" => What::Piece,
            "material" => What::Material,
            "file" => What::File,
            "faces" => What::Faces,
            "list" => {
                let limits = limits(there, whole)?;
                if limits.least.is_some_and(|few| few < 0) {
                    return None;
                }
                What::List { of: Box::new(Self::read(format, there("of")?, common)?), limits }
            }
            "record" => What::Record(match there("fields") {
                None => Vec::new(),
                Some(said) => Self::read_fields(format, said, common)?,
            }),
            "identity" => What::Identity(there("letter")?.text()?.chars().next()?),
            "fixed" => What::Fixed(there("value")?.clone()),
            "sha256" => What::Sha256,
            "map" => What::Map(Box::new(Self::read(format, there("of")?, common)?)),
            "groups" => What::Groups,
            "is" => What::Is,
            "data" => What::Data,
            _ => return None,
        })
    }

    /// What is inside a record, and how each one is called.
    fn read_fields(format: &Format, said: &Json, common: bool) -> Option<Vec<(String, Self)>> {
        let Json::Map(all) = said else { return None };
        let one = |(name, said): &(String, Json)| {
            is_a_name(name).then(|| Self::read(format, said, common)).flatten().map(|kind| (name.clone(), kind))
        };
        all.iter().map(one).collect()
    }

    /// Whether the calculation depends on it. A list, also by what it has inside.
    pub(crate) fn counts(&self) -> bool {
        self.counts
            && match &self.what {
                What::List { of, .. } | What::Map(of) => of.counts(),
                _ => true,
            }
    }

    pub(crate) fn fields(&self) -> &[(String, Self)] {
        match &self.what {
            What::Record(fields) => fields,
            _ => &[],
        }
    }

    /// What is said of it in a project, with all that it is.
    pub(crate) fn described(&self) -> Value {
        let text = |said: &str| Value::Text(said.to_owned());
        let (kind, besides): (&str, Vec<(&str, Value)>) = match &self.what {
            What::Number { quantity, limits } => {
                let mut said = limits.described(Value::Number);
                said.push(("quantity", text(quantity)));
                ("number", said)
            }
            What::Whole(limits) => ("whole", limits.described(Value::Whole)[..2].to_vec()),
            What::YesNo => ("yes_no", vec![]),
            What::Text { many_lines } => ("text", vec![("lines", text(if *many_lines { "many" } else { "one" }))]),
            What::Choice(options) => {
                ("choice", vec![("options", Value::List(options.iter().map(|one| text(one)).collect()))])
            }
            What::Color => ("color", vec![]),
            What::Day => ("day", vec![]),
            What::Point(axes) => ("point", vec![("axes", Value::Whole(if *axes == 2 { 2 } else { 3 }))]),
            What::Range { quantity, limits, round } => {
                let mut said = limits.described(Value::Number)[..2].to_vec();
                said.extend([("quantity", text(quantity)), ("round", Value::YesNo(*round))]);
                ("range", said)
            }
            What::Piece => ("piece", vec![]),
            What::Material => ("material", vec![]),
            What::File => ("file", vec![]),
            What::Faces => ("faces", vec![]),
            What::List { of, limits } => {
                let mut said = limits.described(Value::Whole)[..2].to_vec();
                said.push(("of", of.described()));
                ("list", said)
            }
            What::Record(fields) => ("record", vec![("fields", all_described(fields))]),
            // no program can say these
            What::Identity(_) | What::Fixed(_) | What::Sha256 | What::Map(_) | What::Groups | What::Is | What::Data => {
                ("", vec![])
            }
        };
        let mut said: BTreeMap<String, Value> = besides.into_iter().map(|(name, value)| (name.into(), value)).collect();
        said.extend([
            ("kind".into(), text(kind)),
            ("must".into(), Value::YesNo(self.must)),
            ("start".into(), self.start.clone()),
            ("counts".into(), Value::YesNo(self.counts)),
            ("since".into(), Value::Whole(self.since)),
        ]);
        Value::Record(said)
    }
}

impl<T: Copy> Limits<T> {
    fn described(&self, made: impl Fn(T) -> Value) -> Vec<(&'static str, Value)> {
        [("least", self.least), ("most", self.most), ("above", self.above), ("below", self.below)]
            .map(|(name, limit)| (name, limit.map_or(Value::Empty, &made)))
            .to_vec()
    }
}

pub(crate) fn all_described(fields: &[(String, Kind)]) -> Value {
    Value::Record(fields.iter().map(|(name, kind)| (name.clone(), kind.described())).collect())
}

/// What a program or a group says that each of its data is: a record with them.
pub(crate) fn read_is(format: &Format, said: &Json, way: &Way<'_>) -> Result<Kind, ogr3d_base::Error> {
    let Json::Map(all) = said else {
        return Err(way.error(format!("{said} does not say the name of each thing")));
    };
    let mut fields = Vec::new();
    for (name, one) in all {
        let kind = is_a_name(name).then_some(one).and_then(|one| Kind::read(format, one, false));
        fields.push((name.clone(), kind.ok_or_else(|| way.to(name).error("it is not known what this is"))?));
    }
    Ok(Kind { what: What::Record(fields), must: false, start: Value::Empty, counts: true, since: 1 })
}

/// Small letters, figures and `_`, and the first one is a letter.
pub(crate) fn is_a_name(said: &str) -> bool {
    said.starts_with(|first: char| first.is_ascii_lowercase())
        && said.bytes().all(|one| one.is_ascii_lowercase() || one.is_ascii_digit() || one == b'_')
}

fn options(said: &Json) -> Option<Vec<String>> {
    let Json::List(all) = said else { return None };
    let found: Vec<String> = all.iter().map(|one| one.text().map(Into::into)).collect::<Option<_>>()?;
    let different: HashSet<&String> = found.iter().collect();
    (!found.is_empty() && different.len() == found.len()).then_some(found)
}

/// Those that are said. None at all if one cannot be a limit, or nothing fits in them.
fn limits<'a, T: Copy + PartialOrd>(
    there: &impl Fn(&str) -> Option<&'a Json>,
    read: impl Fn(&Json) -> Option<T>,
) -> Option<Limits<T>> {
    let one = |name: &str| match there(name) {
        None | Some(Json::Null) => Some(None),
        Some(said) => read(said).map(Some),
    };
    let found = Limits { least: one("least")?, most: one("most")?, above: one("above")?, below: one("below")? };
    found.good().then_some(found)
}

fn number(said: &Json) -> Option<f64> {
    match said {
        Json::Whole(number) => Some(*number as f64),
        Json::Number(number) => Some(*number),
        _ => None,
    }
}

fn whole(said: &Json) -> Option<i64> {
    match said {
        Json::Whole(number) if (-MOST_WHOLE..=MOST_WHOLE).contains(number) => Some(*number),
        _ => None,
    }
}

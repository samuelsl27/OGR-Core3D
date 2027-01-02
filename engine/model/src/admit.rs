// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! Whether what is written can go in a thing, as it goes in the model.

use super::json::Json;
use super::kinds::{all_described, is_a_name, read_is, Format, Kind, Limits, What, MOST_WHOLE};
use super::value::Value;
use super::way::{Step, Way, Which};
use ogr3d_base::Error;
use std::collections::{BTreeMap, HashMap, HashSet};

/// Something that is of its kind and that no order would have admitted.
pub(crate) struct Beyond {
    pub(crate) name: &'static str,
    pub(crate) at: Vec<Step>,
    pub(crate) what: String,
}

pub(crate) struct Reading<'f> {
    format: &'f Format,
    strict: bool,
    /// What goes beyond its limits, if it is not strict.
    pub(crate) beyond: Vec<Beyond>,
}

impl<'f> Reading<'f> {
    /// One that does not admit what goes beyond its limits.
    pub(crate) fn strict(format: &'f Format) -> Self {
        Self { format, strict: true, beyond: Vec::new() }
    }

    /// One that takes it as it is, and says it.
    pub(crate) fn of_a_project(format: &'f Format) -> Self {
        Self { format, strict: false, beyond: Vec::new() }
    }

    fn stop(&mut self, name: &'static str, way: &Way<'_>, what: String) -> Result<(), Error> {
        if self.strict {
            return Err(way.error(what));
        }
        self.beyond.push(Beyond { name, at: way.steps(), what });
        Ok(())
    }

    /// `said`, if it can go in something of this `kind`. What only who reads the
    /// whole model can look at is left empty: the data of a program and the groups.
    pub(crate) fn admit(&mut self, kind: &Kind, said: &Json, way: &Way<'_>) -> Result<Value, Error> {
        let not = |what: &str| way.error(format!("{said} is not {what}"));
        Ok(match &kind.what {
            What::Number { quantity, limits } => Value::Number(self.number(quantity, limits, said, way)?),
            What::Whole(limits) => match said {
                Json::Whole(number) if (-MOST_WHOLE..=MOST_WHOLE).contains(number) => {
                    if !limits.has(*number) {
                        self.stop(
                            "out_of_limits",
                            way,
                            format!("{number} is not valid: it can be {}", words(limits, "")),
                        )?;
                    }
                    Value::Whole(*number)
                }
                _ => return Err(not("a whole number that can be here")),
            },
            What::YesNo => match said {
                Json::YesNo(value) => Value::YesNo(*value),
                _ => return Err(not("yes or no")),
            },
            What::Text { many_lines } => {
                let Json::Text(text) = said else { return Err(not("a text")) };
                let hidden = |letter: char| match letter {
                    '\n' | '\r' | '\t' => !many_lines,
                    '\u{2028}' | '\u{2029}' => true,
                    _ => letter.is_control(),
                };
                if text.contains(hidden) {
                    self.stop("hidden_letter", way, "it has a line break, or a sign that cannot be seen".into())?;
                }
                Value::Text(text.clone())
            }
            What::Choice(options) => match said {
                Json::Text(text) if options.contains(text) => Value::Text(text.clone()),
                _ => return Err(not(&format!("one of the options: {}", options.join(", ")))),
            },
            What::Color => match said.text().filter(|text| is_a_color(text)) {
                Some(text) => Value::Text(text.to_ascii_lowercase()),
                None => return Err(not("a color, like #b5835a")),
            },
            What::Day => match said.text().filter(|text| is_a_day(text)) {
                Some(text) => Value::Text(text.to_owned()),
                None => return Err(not("a day, like 2027-01-01")),
            },
            What::Point(axes) => match said {
                Json::List(all) if all.len() == *axes => {
                    let free = Limits { least: None, most: None, above: None, below: None };
                    let each = all.iter().zip(["x", "y", "z"]);
                    let found =
                        each.map(|(one, axis)| self.number("length", &free, one, &way.to(axis)).map(Value::Number));
                    Value::List(found.collect::<Result<_, _>>()?)
                }
                _ => return Err(not("a point")),
            },
            What::Range { quantity, limits, round } => {
                let Json::List(both) = said else { return Err(not("a first value and a last one")) };
                let [low, high] = both.as_slice() else { return Err(not("a first value and a last one")) };
                let low = self.number(quantity, limits, low, way)?;
                let high = self.number(quantity, limits, high, way)?;
                if low > high && !round {
                    self.stop("backwards", way, format!("{low:?} is greater than {high:?}"))?;
                }
                Value::List(vec![Value::Number(low), Value::Number(high)])
            }
            What::Piece => identity('p', said, way)?,
            What::Material => identity('m', said, way)?,
            What::File => identity('f', said, way)?,
            What::Identity(letter) => identity(*letter, said, way)?,
            What::List { of, limits } => {
                let Json::List(all) = said else { return Err(not("a list")) };
                let how_many = all.len() as i64;
                if !limits.has(how_many) {
                    self.stop("how_many", way, format!("there are {how_many}: there can be {}", words(limits, "")))?;
                }
                let each = all.iter().enumerate();
                let found = each.map(|(at, one)| self.admit(of, one, &way.one(Which::Number(at + 1))));
                Value::List(found.collect::<Result<_, _>>()?)
            }
            What::Record(fields) => self.record(fields, said, way)?,
            What::Faces => self.faces(said, way)?,
            What::Fixed(right) => fixed(right, said, way)?,
            What::Sha256 => match said {
                Json::Text(text)
                    if text.len() == 64 && text.bytes().all(|one| matches!(one, b'0'..=b'9' | b'a'..=b'f')) =>
                {
                    Value::Text(text.clone())
                }
                _ => return Err(not("the SHA-256 of a file")),
            },
            What::Map(of) => {
                let mut found = BTreeMap::new();
                for (name, one) in names(said, way)? {
                    if !is_a_name(name) {
                        return Err(way.error(format!("{} is not a name", Json::Text(name.clone()))));
                    }
                    found.insert(name.clone(), self.admit(of, one, &way.one(Which::Name(name.clone())))?);
                }
                Value::Record(found)
            }
            What::Is => all_described(read_is(self.format, said, way)?.fields()),
            What::Groups | What::Data => {
                names(said, way)?;
                Value::Empty
            }
        })
    }

    fn number(&mut self, quantity: &str, limits: &Limits<f64>, said: &Json, way: &Way<'_>) -> Result<f64, Error> {
        let number = match said {
            Json::Whole(number) => *number as f64,
            Json::Number(number) => *number,
            _ => return Err(way.error(format!("{said} is not a number"))),
        };
        let number = number + 0.0; // and not -0.0, which is the same number written in another way
        if !limits.has(number) {
            let unit = self.format.quantities.get(quantity).map_or("", String::as_str);
            self.stop("out_of_limits", way, format!("{number:?} is not valid: it can be {}", words(limits, unit)))?;
        }
        Ok(number)
    }

    fn record(&mut self, fields: &[(String, Kind)], said: &Json, way: &Way<'_>) -> Result<Value, Error> {
        let Json::Map(all) = said else {
            return Err(way.error(format!("{said} does not say what each datum is")));
        };
        // both can be very long, if somebody has made them so
        let given: HashMap<&str, &Json> = all.iter().map(|(name, value)| (name.as_str(), value)).collect();
        if fields.iter().filter(|(name, _)| given.contains_key(name.as_str())).count() < given.len() {
            let known: HashSet<&str> = fields.iter().map(|(name, _)| name.as_str()).collect();
            let strange = all.iter().find(|(name, _)| !known.contains(name.as_str())).map_or("", |(name, _)| name);
            return Err(way.error(format!("there is no {} here", Json::Text(strange.into()))));
        }
        let mut found = BTreeMap::new();
        for (name, kind) in fields {
            let value = match given.get(name.as_str()).copied().unwrap_or(&Json::Null) {
                Json::Null if kind.must => return Err(way.to(name).error("it is missing")),
                Json::Null => kind.start.clone(),
                given => self.admit(kind, given, &way.to(name))?,
            };
            found.insert(name.clone(), value);
        }
        Ok(Value::Record(found))
    }

    /// Where some faces are: a rule, or a single face.
    fn faces(&mut self, said: &Json, way: &Way<'_>) -> Result<Value, Error> {
        let Json::Map(all) = said else { return Err(way.error(format!("{said} does not say where some faces are"))) };
        let format = self.format;
        if all.iter().any(|(name, _)| format.face.fields().iter().any(|(own, _)| own == name)) {
            return self.admit(&format.face, said, way);
        }
        let found = self.admit(&format.rule, said, way)?;
        let pieces = found.get("pieces").list();
        if pieces.len() > 1 && pieces.iter().enumerate().any(|(at, one)| at > 0 && pieces[0] == *one) {
            self.stop("same_piece_twice", way, "it is the same piece twice".into())?;
        }
        Ok(found)
    }
}

/// What only who reads the whole model can look at: that it says the name of each thing.
fn names<'a>(said: &'a Json, way: &Way<'_>) -> Result<&'a [(String, Json)], Error> {
    match said {
        Json::Map(all) => Ok(all),
        _ => Err(way.error(format!("{said} does not say the name of each thing"))),
    }
}

/// A letter and a number, up to the 16 figures of the greatest one that there can be.
fn identity(letter: char, said: &Json, way: &Way<'_>) -> Result<Value, Error> {
    let number = said.text().and_then(|text| text.strip_prefix(letter)).unwrap_or("");
    if (1..=16).contains(&number.len()) && !number.starts_with('0') && number.bytes().all(|one| one.is_ascii_digit()) {
        return Ok(Value::Text(format!("{letter}{number}")));
    }
    Err(way.error(format!("{said} does not name anything of this kind")))
}

fn fixed(right: &Json, said: &Json, way: &Way<'_>) -> Result<Value, Error> {
    let Json::Map(all) = right else {
        let value = match right {
            Json::Text(text) => Value::Text(text.clone()),
            _ => Value::Empty,
        };
        let not = || way.error(format!("{said} is not what it has to be: {right}"));
        return if said == right { Ok(value) } else { Err(not()) };
    };
    let mut found = BTreeMap::new();
    for (name, _) in names(said, way)? {
        if *right.get(name) == Json::Null {
            return Err(way.error(format!("there is no {} here", Json::Text(name.clone()))));
        }
    }
    for (name, one) in all {
        found.insert(name.clone(), fixed(one, said.get(name), &way.to(name))?);
    }
    Ok(Value::Record(found))
}

fn is_a_color(text: &str) -> bool {
    text.len() == 7 && text.starts_with('#') && text.bytes().skip(1).all(|one| one.is_ascii_hexdigit())
}

/// One of the calendar, which has no year 0.
fn is_a_day(text: &str) -> bool {
    let figures =
        text.bytes().enumerate().all(|(at, one)| if at == 4 || at == 7 { one == b'-' } else { one.is_ascii_digit() });
    if text.len() != 10 || !figures {
        return false;
    }
    let number = |from: usize, to: usize| text[from..to].parse::<u32>().unwrap_or(0);
    let (year, month, day) = (number(0, 4), number(5, 7), number(8, 10));
    let leap = year % 4 == 0 && (year % 100 != 0 || year % 400 == 0);
    let last = match month {
        2 if leap => 29,
        2 => 28,
        4 | 6 | 9 | 11 => 30,
        1..=12 => 31,
        _ => 0,
    };
    year > 0 && (1..=last).contains(&day)
}

/// Between what a number can be, in words.
fn words<T: Copy + std::fmt::Debug>(limits: &Limits<T>, unit: &str) -> String {
    let space = if unit.is_empty() { "" } else { " " };
    let low = limits.least.map(|low| format!("{low:?}{space}{unit} or more"));
    let low = low.or(limits.above.map(|low| format!("more than {low:?}{space}{unit}")));
    let high = limits.most.map(|high| format!("{high:?}{space}{unit} or less"));
    let high = high.or(limits.below.map(|high| format!("less than {high:?}{space}{unit}")));
    match (low, high) {
        (Some(low), Some(high)) => format!("{low}, and {high}"),
        (one, other) => one.or(other).unwrap_or_else(|| "any number".into()),
    }
}

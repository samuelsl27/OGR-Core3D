// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

use super::admit::{Beyond, Reading};
use super::json::{self, Json};
use super::kinds::{read_is, Format, Kind, What};
use super::value::Value;
use super::way::{said, Step, Way, Which};
use super::FORMAT;
use ogr3d_base::Error;
use std::collections::{BTreeMap, HashMap, HashSet};
use std::sync::OnceLock;

/// The lists whose things have an identity: how they are called, one of them, and its letter.
const LISTS: [(&str, &str); 3] = [("files", "file"), ("materials", "material"), ("pieces", "piece")];

/// A model, as it is written in a project.
pub struct Model {
    pub(crate) format: &'static Format,
    /// All that it has. The data of each program and of each group are as they say.
    pub(crate) all: Value,
    /// What each datum of each program is, and of each group of properties.
    pub(crate) programs: BTreeMap<String, Kind>,
    pub(crate) groups: BTreeMap<String, Kind>,
    notices: Vec<Notice>,
}

/// Something that there is to say of a model that has been read.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Notice {
    /// What it is, in a word that does not change. It is the same one that the core
    /// of the programs says.
    pub name: &'static str,
    /// Where: `pieces «Suelo», material`.
    pub at: String,
    /// What happens.
    pub what: String,
    /// Whether with it the model cannot be calculated.
    pub stops: bool,
}

impl Model {
    /// All that it has, by the names that it goes with in the project: `pieces`,
    /// `materials`, `project`...
    #[must_use]
    pub fn value(&self) -> &Value {
        &self.all
    }

    /// What no order would have admitted, and what has been put because the project
    /// is of an earlier version and did not say it. That two things have the same
    /// name is only looked at by the core of the programs.
    #[must_use]
    pub fn notices(&self) -> &[Notice] {
        &self.notices
    }
}

/// The model that is in `text`, in JSON.
///
/// # Errors
///
/// If it is not a model, it is not well written, it is of a later version of the
/// format or it has something that is not known. It says what and where.
pub fn read(text: &[u8]) -> Result<Model, Error> {
    static OURS: OnceLock<Format> = OnceLock::new();
    read_as(OURS.get_or_init(|| Format::read(FORMAT)), text)
}

/// The same, with what a project can hold in `format`.
pub(crate) fn read_as(format: &'static Format, text: &[u8]) -> Result<Model, Error> {
    let strange = || Error::new("it is not a project of these programs");
    let given = json::read(std::str::from_utf8(text).map_err(|_| strange())?)?;
    let version = match given.get("format") {
        Json::Whole(version) if *version > 0 => *version,
        _ => return Err(strange()),
    };
    if version > format.number {
        let who = given.get("saved_by");
        let who = match (who.get("program").text(), who.get("version").text()) {
            (Some(program), Some(version)) => Json::Text(format!("{program} {version}")).to_string(),
            _ => "a later version".into(),
        };
        let known = format.number;
        return Err(Error::new(format!(
            "it is in version {version} of the format, and here they are read up to version {known}: it was saved with {who}"
        )));
    }
    let mut reading = Reading::of_a_project(format);
    let mut all = reading.admit(&format.model, &given, &Way::Top)?;
    let (programs, groups) = (descriptions(format, &given, "programs")?, descriptions(format, &given, "groups")?);
    data_of_programs(&mut reading, &programs, &given, &mut all)?;
    groups_of_materials(&mut reading, &groups, &given, &mut all)?;
    let assumed = if version < format.number { put(&format.model, &given, version) } else { Vec::new() };
    assume(&mut all, format.number, &assumed);
    look_at_identities(&all)?;
    look_at_places(&all)?;
    let mut found = Model { format, all, programs, groups, notices: Vec::new() };
    found.notices = wrong(&found, reading.beyond);
    found.notices.extend(assumed.into_iter().map(|(way, value)| Notice {
        name: "assumed",
        at: way.iter().map(|one| one.replace('_', " ")).collect::<Vec<_>>().join(", "),
        what: format!("the project was of an earlier version and did not say it: it has been put as {value}"),
        stops: false,
    }));
    Ok(found)
}

/// What each one of the programs, or of the groups, says that its data are.
fn descriptions(format: &Format, given: &Json, there: &str) -> Result<BTreeMap<String, Kind>, Error> {
    let Json::Map(all) = given.get(there) else { return Ok(BTreeMap::new()) };
    let one = |(name, said): &(String, Json)| Ok((name.clone(), read_is(format, said.get("is"), &Way::Top)?));
    all.iter().map(one).collect()
}

fn part<'a>(all: &'a mut Value, name: &str) -> &'a mut Value {
    match all {
        Value::Record(parts) => parts.entry(name.to_owned()).or_insert(Value::Empty),
        _ => unreachable!("a model is a record"),
    }
}

/// Puts the data of each program in its place, now that it is known what they are.
fn data_of_programs(
    reading: &mut Reading<'_>,
    programs: &BTreeMap<String, Kind>,
    given: &Json,
    all: &mut Value,
) -> Result<(), Error> {
    let Json::Map(given) = given.get("programs") else { return Ok(()) };
    for (name, one) in given {
        let Some(kind) = programs.get(name) else { continue };
        let way = Way::In(&Way::Top, Step("programs".into(), Which::Name(name.clone())));
        let data = reading.admit(kind, one.get("data"), &way.to("data"))?;
        *part(part(part(all, "programs"), name), "data") = data;
    }
    Ok(())
}

/// The same with the groups of properties of each material.
fn groups_of_materials(
    reading: &mut Reading<'_>,
    groups: &BTreeMap<String, Kind>,
    given: &Json,
    all: &mut Value,
) -> Result<(), Error> {
    let (Json::List(given), Value::List(materials)) = (given.get("materials"), part(all, "materials")) else {
        return Ok(());
    };
    for (at, (said, material)) in given.iter().zip(materials).enumerate() {
        let way = Way::In(&Way::Top, Step("materials".into(), Which::Number(at + 1)));
        let mut found = BTreeMap::new();
        if let Json::Map(those) = said.get("groups") {
            for (name, values) in those {
                let way = Way::In(&way, Step("groups".into(), Which::Name(name.clone())));
                let kind = groups.get(name).ok_or_else(|| way.error("the project does not say what this group has"))?;
                found.insert(name.clone(), reading.admit(kind, values, &way)?);
            }
        }
        *part(material, "groups") = Value::Record(found);
    }
    Ok(())
}

/// What a text in an earlier `version` of the format does not say and has a value to
/// start with: the way to it, without saying which one of a list, and that value. What
/// starts empty has not been put.
fn put(kind: &Kind, given: &Json, version: i64) -> Vec<(Vec<String>, String)> {
    fn look(kind: &Kind, given: &Json, version: i64, way: &[String], found: &mut Vec<(Vec<String>, String)>) {
        match (&kind.what, given) {
            (What::Record(fields), _) => {
                for (name, one) in fields {
                    let way = [way, std::slice::from_ref(name)].concat();
                    match given.get(name) {
                        Json::Null if one.since > version => {
                            if let Some(value) = written(&one.start) {
                                if !found.iter().any(|(there, _)| *there == way) {
                                    found.push((way, value));
                                }
                            }
                        }
                        Json::Null => {}
                        said => look(one, said, version, &way, found),
                    }
                }
            }
            (What::List { of, .. }, Json::List(all)) => all.iter().for_each(|one| look(of, one, version, way, found)),
            (What::Map(of), Json::Map(all)) => all.iter().for_each(|(_, one)| look(of, one, version, way, found)),
            _ => {}
        }
    }
    let mut found = Vec::new();
    look(kind, given, version, &[], &mut found);
    found
}

/// A value that something starts with, as a text, and nothing if it is as if it was empty.
fn written(value: &Value) -> Option<String> {
    match value {
        Value::Empty | Value::Record(_) => None,
        Value::Text(text) => (!text.is_empty()).then(|| text.clone()),
        Value::YesNo(value) => Some(value.to_string()),
        Value::Whole(number) => Some(number.to_string()),
        Value::Number(number) => Some(format!("{number:?}")),
        Value::List(all) => {
            let each: Vec<String> = all.iter().filter_map(written).collect();
            (!each.is_empty()).then(|| format!("[{}]", each.join(", ")))
        }
    }
}

/// Leaves in the model what has been put.
fn assume(all: &mut Value, format: i64, those: &[(Vec<String>, String)]) {
    let Value::List(assumed) = part(all, "assumed") else { return };
    assumed.extend(those.iter().map(|(way, value)| {
        let said = [
            ("format", Value::Whole(format)),
            ("what", Value::Text(way.join("."))),
            ("value", Value::Text(value.clone())),
        ];
        Value::Record(said.map(|(name, value)| (name.to_owned(), value)).into())
    }));
}

fn id(one: &Value) -> &str {
    one.get("id").text().unwrap_or("")
}

/// Each one is of only one thing, and its number has been given.
fn look_at_identities(all: &Value) -> Result<(), Error> {
    for (there, one) in LISTS {
        let Value::Whole(last) = *all.get("last").get(one) else { continue };
        let mut seen = HashSet::new();
        for (at, thing) in all.get(there).list().iter().enumerate() {
            let own = id(thing);
            if !seen.insert(own) {
                let way = Way::In(&Way::Top, Step(there.into(), Which::Number(at + 1)));
                return Err(way.to("id").error(format!("{own} is also the identity of another one")));
            }
            if own[1..].parse::<i64>().unwrap_or(i64::MAX) > last {
                let way = Way::Top;
                return Err(way.to("last").to(one).error(format!("it is {last}, and there is already {own}")));
            }
        }
    }
    Ok(())
}

/// The copy of each file is where it can be, and never outside.
fn look_at_places(all: &Value) -> Result<(), Error> {
    for (at, file) in all.get("files").list().iter().enumerate() {
        let inside = file.get("inside").text().unwrap_or("");
        let rest = inside.strip_prefix("files/").and_then(|rest| rest.strip_prefix(id(file)));
        let name = rest.and_then(|rest| rest.strip_prefix('_'));
        if !name.is_some_and(|name| name.bytes().all(|one| one.is_ascii_alphanumeric() || one == b'.' || one == b'-')) {
            let way = Way::In(&Way::Top, Step("files".into(), Which::Number(at + 1)));
            let what = format!("{} is not where the copy of this file can be", Json::Text(inside.into()));
            return Err(way.to("inside").error(what));
        }
    }
    Ok(())
}

/// What an order would not have admitted: what went `beyond` its limits, what has no name
/// and what names something that is not there.
fn wrong(model: &Model, beyond: Vec<Beyond>) -> Vec<Notice> {
    let notice = |name, at: &[Step], what| Notice { name, at: said(at), what, stops: true };
    let mut found = Vec::new();
    for mut one in beyond {
        if one.at.first().is_some_and(|step| step.0 == "saved by") {
            continue; // it is of the file, and not of the model
        }
        // it is said by its name, as who uses the program knows it
        if let Some(Step(there, which @ Which::Number(_))) = one.at.first_mut() {
            if LISTS.iter().any(|(list, _)| list == there) {
                let Which::Number(at) = *which else { continue };
                *which = Which::Name(called(&model.all.get(there).list()[at - 1]));
            }
        }
        found.push(notice(one.name, &one.at, one.what));
    }
    let mut there = HashSet::new();
    for (list, _) in LISTS {
        for one in model.all.get(list).list() {
            there.insert(id(one));
            if one.get("name").text().is_none_or(|name| trimmed(name).is_empty()) {
                let at = [Step(list.into(), Which::Name(called(one)))];
                found.push(notice("no_name", &at, "it has no name".into()));
            }
        }
    }
    let gone = model.all.get("gone").list().iter();
    let gone: HashMap<&str, &str> = gone.map(|one| (id(one), one.get("name").text().unwrap_or(""))).collect();
    for (at, identity) in named(model) {
        if !there.contains(identity.as_str()) {
            let last = gone.get(identity.as_str()).copied().unwrap_or(&identity);
            found.push(notice("not_there", &at, format!("{} is not in the project", Json::Text(last.into()))));
        }
    }
    found
}

/// Without the spaces at the sides, counting as a space what Python does.
fn trimmed(name: &str) -> &str {
    name.trim_matches(|letter: char| letter.is_whitespace() || ('\u{1c}'..='\u{1f}').contains(&letter))
}

/// How a piece, a material or a file is called where it is spoken of.
fn called(one: &Value) -> String {
    let name = trimmed(one.get("name").text().unwrap_or(""));
    if name.is_empty() { id(one) } else { name }.to_owned()
}

/// Each place where a piece, a material or a file is named, and the identity that is there.
fn named(model: &Model) -> Vec<(Vec<Step>, String)> {
    let mut found = Vec::new();
    for piece in model.all.get("pieces").list() {
        let way = Way::In(&Way::Top, Step("pieces".into(), Which::Name(called(piece))));
        for what in ["material", "file"] {
            if let Some(identity) = piece.get(what).text() {
                found.push((way.to(what).steps(), identity.to_owned()));
            }
        }
    }
    for (name, kind) in &model.programs {
        let way = Way::In(&Way::Top, Step("programs".into(), Which::Name(name.clone())));
        let data = model.all.get("programs").get(name).get("data");
        names_in(model.format, kind, data, &way.to("data"), &mut found);
    }
    found
}

fn names_in(format: &Format, kind: &Kind, value: &Value, way: &Way<'_>, found: &mut Vec<(Vec<Step>, String)>) {
    match &kind.what {
        What::Piece | What::Material | What::File => {
            found.extend(value.text().map(|identity| (way.steps(), identity.to_owned())));
        }
        What::Faces => names_in(format, format.place(value), value, way, found),
        What::List { of, .. } => {
            for (at, one) in value.list().iter().enumerate() {
                names_in(format, of, one, &way.one(Which::Number(at + 1)), found);
            }
        }
        What::Record(fields) => {
            for (name, one) in fields {
                names_in(format, one, value.get(name), &way.to(name), found);
            }
        }
        _ => {}
    }
}

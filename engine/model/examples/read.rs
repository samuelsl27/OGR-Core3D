// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! `read <folder> [<format>]`: all that there is in each model of a folder, one line
//! for each datum, for the tests that compare it with what Python reads. The second one
//! is what a project can hold, if it is not what this piece says.

// with its code, and not with what it offers: the version of a format that is still to
// come is only for the tests
#[path = "../src/lib.rs"]
#[allow(dead_code, unreachable_pub, unused_imports)]
mod model;

use model::kinds::Format;
use model::read::read_as;
use model::{read, Value};
use std::path::PathBuf;
use std::{env, fs};

fn main() {
    let given: Vec<PathBuf> = env::args_os().skip(1).map(PathBuf::from).collect();
    let format = given.get(1).map(|file| {
        let text = fs::read_to_string(file).expect("the format can be read");
        &*Box::leak(Box::new(Format::read(&text)))
    });
    let inside = fs::read_dir(&given[0]).expect("the folder can be read");
    let mut files: Vec<PathBuf> = inside.map(|one| one.expect("the folder can be read").path()).collect();
    files.sort();
    let mut said = String::new();
    for file in files {
        said += &format!("== {}\n", file.file_stem().expect("it has a name").display());
        let text = fs::read(&file).expect("the model can be read");
        match format.map_or_else(|| read(&text), |format| read_as(format, &text)) {
            Ok(found) => {
                lines("", found.value(), &mut said);
                for program in found.programs() {
                    let fingerprint = found.fingerprint(program).expect("it is in the model");
                    said += &format!("# {program} {fingerprint}\n");
                }
                for one in found.notices() {
                    said += &format!("! {} {} {}: {}\n", one.name, one.stops, one.at, one.what);
                }
            }
            Err(error) => said += &format!("refused: {error}\n"),
        }
    }
    print!("{said}");
}

fn lines(way: &str, value: &Value, said: &mut String) {
    let line = match value {
        Value::Empty => "-".into(),
        Value::YesNo(value) => value.to_string(),
        Value::Whole(number) => format!("w {number}"),
        Value::Number(number) => format!("n {:016x}", number.to_bits()),
        Value::Text(text) => format!("t {}", serde_json::to_string(text).expect("a text can always be written")),
        Value::List(all) => format!("{} of them", all.len()),
        Value::Record(_) => "each one".into(),
    };
    said.push_str(&format!("{way} {line}\n"));
    match value {
        Value::List(all) => {
            all.iter().enumerate().for_each(|(at, one)| lines(&format!("{way}.{}", at + 1), one, said));
        }
        Value::Record(all) => all.iter().for_each(|(name, one)| lines(&format!("{way}.{name}"), one, said)),
        _ => {}
    }
}

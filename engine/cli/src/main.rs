// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! `ogr3d`: the engine from the command line, without Python.

mod table;
mod zip;

use ogr3d_base::{piece, Error, Piece};
use ogr3d_model::Value;
use std::ffi::OsString;
use std::io::{self, Write};
use std::path::Path;
use std::process::ExitCode;
use std::{env, fs};

const PIECES: [Piece; 4] = [ogr3d_base::PIECE, ogr3d_model::PIECE, ogr3d_terrain::PIECE, piece!()];

const USAGE: &str = "\
ogr3d version         the version of the engine and the code of each of its pieces
ogr3d probe <file>    how many rows a table has, and the sum of each column
ogr3d model <file>    what a project has, and its fingerprint for each program

The fingerprint changes if something changes that reaches the calculation.

A table is a text in UTF-8, with a line for each row and no titles. Semicolons
part the columns, and decimals go with a point: 1.5;2.0;-3.25
";

fn main() -> ExitCode {
    let orders: Vec<OsString> = env::args_os().skip(1).collect();
    let words: Vec<&str> = orders.iter().map(|order| order.to_str().unwrap_or("")).collect();
    let answer = match words[..] {
        ["version"] => Ok(version()),
        ["--help" | "-h"] => Ok(USAGE.to_string()),
        ["probe", _] => probe(Path::new(&orders[1])),
        ["model", _] => model(Path::new(&orders[1])),
        _ => {
            eprint!("{USAGE}");
            return ExitCode::from(2);
        }
    };
    match answer {
        // whoever was reading may have gone away, and that is not a crash
        Ok(said) if io::stdout().write_all(said.as_bytes()).is_ok() => ExitCode::SUCCESS,
        Ok(_) => ExitCode::FAILURE,
        Err(error) => {
            eprintln!("ogr3d: {error}");
            ExitCode::FAILURE
        }
    }
}

fn version() -> String {
    let mut said = format!("ogr3d {}\n", ogr3d_base::VERSION);
    for piece in PIECES {
        said += &format!("{} {} {}\n", piece.name, piece.version, piece.stamp);
    }
    said
}

fn probe(file: &Path) -> Result<String, Error> {
    let of_the_file = |what: String| Error::new(format!("{}: {what}", file.display()));
    let content = fs::read(file).map_err(|error| {
        of_the_file(match error.kind() {
            io::ErrorKind::NotFound => "there is no such file".to_string(),
            _ => format!("it cannot be read: {error}"),
        })
    })?;
    let text = String::from_utf8(content).map_err(|_| of_the_file("it is not text in UTF-8".to_string()))?;
    let probe =
        table::read(&text).and_then(ogr3d_terrain::probe_table).map_err(|error| of_the_file(error.to_string()))?;
    // {:?} writes the fewest digits that give the same number when read back
    let sums: Vec<String> = probe.sums.iter().map(|sum| format!("{sum:?}")).collect();
    Ok(format!("{}\n{}\n", probe.rows, sums.join(";")))
}

fn model(file: &Path) -> Result<String, Error> {
    let model = zip::model(file).map_err(|error| Error::new(format!("{}: {error}", file.display())))?;
    let all = model.value();
    let text = |value: &Value| in_one_line(value.text().unwrap_or(""));
    let how_many = |name: &str| all.get(name).list().len();
    let origin: Vec<String> = all.get("project").get("origin").list().iter().map(number).collect();
    let who = all.get("saved_by");
    let mut said = format!("format: {}\n", number(all.get("format")));
    said += &format!("saved by: {} {}\n", text(who.get("program")), text(who.get("version")));
    said += &format!("origin: {}\n", if origin.is_empty() { "none".into() } else { origin.join(";") });
    said += &format!("pieces: {}\nmaterials: {}\n", how_many("pieces"), how_many("materials"));
    said += &format!("copies of files: {}\n", how_many("files"));
    for program in model.programs() {
        said += &format!("fingerprint for {program}: {}\n", model.fingerprint(program).unwrap_or_default());
    }
    for one in model.notices() {
        let what = if one.stops { "it cannot be calculated" } else { "to be looked at" };
        said += &format!("{what}: {}: {}\n", one.at, one.what);
    }
    said += "not looked at: whether a copy is damaged, and whether two things have the same name\n";
    Ok(said)
}

fn number(value: &Value) -> String {
    match value {
        Value::Whole(number) => number.to_string(),
        Value::Number(number) => format!("{number:?}"),
        _ => String::new(),
    }
}

/// A text that comes from a file, which is not to be trusted: with no order for the
/// window where it is written, and not too long.
fn in_one_line(text: &str) -> String {
    let plain = |letter: char| if letter.is_control() { letter.escape_default().to_string() } else { letter.into() };
    text.chars().take(80).map(plain).collect()
}

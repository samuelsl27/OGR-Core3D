// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! `ogr3d`: the engine from the command line, without Python.

mod table;

use ogr3d_base::{piece, Error, Piece};
use std::ffi::OsString;
use std::io::{self, Write};
use std::path::Path;
use std::process::ExitCode;
use std::{env, fs};

const PIECES: [Piece; 4] = [ogr3d_base::PIECE, ogr3d_model::PIECE, ogr3d_terrain::PIECE, piece!()];

const USAGE: &str = "\
ogr3d version         the version of the engine and the code of each of its pieces
ogr3d probe <file>    how many rows a table has, and the sum of each column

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

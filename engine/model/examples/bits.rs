// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! `bits <file>`: the eight bytes of each number of a list written in JSON, for
//! the test that compares them with those of Python.

use std::fmt::Write;
use std::process::ExitCode;
use std::{env, fs};

fn main() -> ExitCode {
    let file = env::args_os().nth(1).expect("the file with the numbers");
    let text = fs::read_to_string(file).expect("the file can be read");
    match serde_json::from_str::<Vec<f64>>(&text) {
        Ok(numbers) => {
            let mut said = String::with_capacity(17 * numbers.len());
            for number in numbers {
                writeln!(said, "{:016x}", number.to_bits()).expect("a text can always grow");
            }
            print!("{said}");
            ExitCode::SUCCESS
        }
        Err(error) => {
            eprintln!("{error}");
            ExitCode::FAILURE
        }
    }
}

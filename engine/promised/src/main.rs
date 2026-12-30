// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! What a piece of the engine offers to the others, read from its code.
//!
//! `ogr3d-promised <folder of a piece>...` writes one record for each thing that
//! can be reached from outside: its name, a tab and what it is, on one or two
//! lines, and an empty line after it. The tests compare it with the list of
//! what is promised. It is in no package.
//!
//! It knows the ways of writing that the pieces use. When it finds another one
//! it stops and says it, so that nothing public is left out in silence.

mod items;
mod text;

use std::path::Path;
use std::process::ExitCode;

fn main() -> ExitCode {
    for folder in std::env::args().skip(1) {
        match items::of(Path::new(&folder)) {
            Ok(offered) => {
                for (name, what) in offered {
                    println!("{name}\t{what}\n");
                }
            }
            Err(why) => {
                eprintln!("{folder}: {why}");
                return ExitCode::FAILURE;
            }
        }
    }
    ExitCode::SUCCESS
}

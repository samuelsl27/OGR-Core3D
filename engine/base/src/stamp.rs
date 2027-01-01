// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! The stamp of the code of a piece: a count that changes when the code does.
//!
//! It says whether what is compiled is still what is written. It does not
//! protect from anybody. It takes the `Cargo.toml`, the `build.rs` and, of
//! `src`, the `.rs` files and the `.json` ones, which are compiled inside. They
//! go by the order of their names and without carriage returns, so that it is
//! the same on Windows and on Linux. `ogr3d_core.stamp` does the same count in
//! Python: whoever changes one changes the other.

use std::path::{Path, PathBuf};
use std::{env, fs, io};

/// The name of the variable where the `build.rs` of a piece leaves its stamp.
const VARIABLE: &str = "OGR3D_STAMP";

/// The whole `build.rs` of a piece: it leaves its stamp for `piece!`.
///
/// # Panics
///
/// If it is not called from a `build.rs`, or the code cannot be read.
pub fn leave() {
    let folder = PathBuf::from(env::var_os("CARGO_MANIFEST_DIR").expect("only a build.rs calls this"));
    let stamp = of(&folder).expect("the code of the piece can be read");
    println!("cargo:rustc-env={VARIABLE}={stamp}");
    for watched in ["Cargo.toml", "build.rs", "src"] {
        println!("cargo:rerun-if-changed={watched}");
    }
}

/// The stamp of the piece in `folder`: 16 digits, in base 16.
///
/// # Errors
///
/// If one of its files cannot be read.
pub fn of(folder: &Path) -> io::Result<String> {
    let mut files = vec!["Cargo.toml".to_string(), "build.rs".to_string()];
    list(folder, "src", &mut files)?;
    files.sort();
    let mut count = Fnv1a::new();
    for file in files {
        count.add(file.as_bytes());
        count.add(&[0]);
        let text = fs::read(folder.join(&file))?;
        count.add(&text.into_iter().filter(|b| *b != b'\r').collect::<Vec<_>>());
        count.add(&[0]);
    }
    Ok(format!("{:016x}", count.0))
}

fn list(folder: &Path, inside: &str, files: &mut Vec<String>) -> io::Result<()> {
    for entry in fs::read_dir(folder.join(inside))? {
        let entry = entry?;
        let name = format!("{inside}/{}", entry.file_name().to_string_lossy());
        if entry.file_type()?.is_dir() {
            list(folder, &name, files)?;
        } else if name.ends_with(".rs") || name.ends_with(".json") {
            files.push(name);
        }
    }
    Ok(())
}

/// FNV-1a of 64 bits (Fowler, Noll and Vo; RFC 9923).
struct Fnv1a(u64);

impl Fnv1a {
    fn new() -> Self {
        Self(0xcbf2_9ce4_8422_2325)
    }

    fn add(&mut self, bytes: &[u8]) {
        for byte in bytes {
            self.0 = (self.0 ^ u64::from(*byte)).wrapping_mul(0x0000_0100_0000_01b3);
        }
    }
}

// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! Spec 001, T10 (RF-2). The same folder and the same stamp are in
//! `tests/test_stamp_v010.py`.

use ogr3d_base::{stamp, PIECE};
use std::fs;
use std::path::PathBuf;

const PIECE_FILES: [(&str, &str); 4] = [
    ("Cargo.toml", "[package]\nname = \"p\"\n"),
    ("build.rs", "fn main() {}\n"),
    ("src/lib.rs", "mod a;\n"),
    ("src/a/mod.rs", "// años\n"),
];
const STAMP: &str = "4366775c0f35a8a4";

/// A folder of its own for each test, deleted when it goes out of use.
struct Folder(PathBuf);

impl Folder {
    fn with(name: &str, line_end: &str) -> Self {
        let root = PathBuf::from(env!("CARGO_TARGET_TMPDIR")).join(name);
        let _ = fs::remove_dir_all(&root);
        for (file, text) in PIECE_FILES {
            let path = root.join(file);
            fs::create_dir_all(path.parent().unwrap()).unwrap();
            fs::write(path, text.replace('\n', line_end)).unwrap();
        }
        Self(root)
    }
}

impl Drop for Folder {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}

#[test]
fn the_same_as_in_python_with_any_line_end() {
    for (name, line_end) in [("stamp_lf", "\n"), ("stamp_crlf", "\r\n")] {
        let folder = Folder::with(name, line_end);
        assert_eq!(stamp::of(&folder.0).unwrap(), STAMP);
    }
}

#[test]
fn a_letter_changes_it() {
    let folder = Folder::with("stamp_letter", "\n");
    fs::write(folder.0.join("src/lib.rs"), "mod b;\n").unwrap();
    assert_ne!(stamp::of(&folder.0).unwrap(), STAMP);
}

#[test]
fn a_piece_says_its_name_its_version_and_the_stamp_of_this_folder() {
    assert_eq!((PIECE.name, PIECE.version), ("ogr3d-base", ogr3d_base::VERSION));
    let here = stamp::of(env!("CARGO_MANIFEST_DIR").as_ref()).unwrap();
    assert_eq!(PIECE.stamp, here);
}

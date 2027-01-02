// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! Spec 001, T12 (RF-2, RF-3, RF-5, RF-6), and spec 002, T47 (RF-11, RF-52): the
//! program itself, as whoever uses it runs it.

use std::ffi::OsStr;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::{env, fs};

const PROGRAM: &str = env!("CARGO_BIN_EXE_ogr3d");

/// Its code, what it says and what it says of an error, with no Python in sight.
fn run<S: AsRef<OsStr>>(orders: &[S]) -> (i32, String, String) {
    let done = Command::new(PROGRAM).args(orders).env("PATH", "").output().unwrap();
    let text = |bytes| String::from_utf8(bytes).unwrap().replace("\r\n", "\n");
    (done.status.code().unwrap(), text(done.stdout), text(done.stderr))
}

/// `probe` on a file with `content`, whose name has spaces, accents and eñes.
fn probe(test: &str, content: impl AsRef<[u8]>) -> (i32, String, String) {
    let folder = PathBuf::from(env!("CARGO_TARGET_TMPDIR")).join(format!("tabla de España, {test}"));
    fs::create_dir_all(&folder).unwrap();
    let file = folder.join("años y días.txt");
    fs::write(&file, content).unwrap();
    let said = run(&[OsStr::new("probe"), file.as_os_str()]);
    fs::remove_dir_all(&folder).unwrap();
    said
}

fn error(test: &str, content: &str) -> String {
    let (code, said, error) = probe(test, content);
    assert_eq!((code, said.as_str()), (1, ""), "{error}");
    error.trim_end().rsplit_once("txt: ").unwrap().1.to_string()
}

#[test]
fn version_says_the_engine_and_each_piece() {
    let (code, said, error) = run(&["version"]);
    assert_eq!((code, error.as_str()), (0, ""));
    let lines: Vec<Vec<&str>> = said.lines().map(|line| line.split(' ').collect()).collect();
    assert_eq!(lines[0], ["ogr3d", ogr3d_base::VERSION]);
    let names: Vec<&str> = lines[1..].iter().map(|line| line[0]).collect();
    assert_eq!(names, ["ogr3d-base", "ogr3d-model", "ogr3d-terrain", "ogr3d-cli"]);
    for line in &lines[1..] {
        assert_eq!((line[1], line[2].len()), (ogr3d_base::VERSION, 16), "{line:?}");
    }
    assert_eq!(lines[1][2], ogr3d_base::PIECE.stamp);
}

#[test]
fn probe_says_the_rows_and_the_sums() {
    let wanted = (0, "2\n4.5;-1.0;0.30000000000000004\n".to_string(), String::new());
    assert_eq!(probe("plain", "1.5;2;.1\n3;-3.0;2e-1\n"), wanted);
    assert_eq!(probe("as Windows writes it", "\u{feff}1.5; 2 ;.1\r\n3;-3.0;2e-1"), wanted);
}

#[test]
fn a_number_that_is_written_can_be_read_back() {
    let (_, said, _) = probe("digits", "0.1;5e-324;1.7976931348623157e308;-1e16\n");
    let read: Vec<f64> = said.lines().nth(1).unwrap().split(';').map(|n| n.parse().unwrap()).collect();
    assert_eq!(read, [0.1, 5e-324, f64::MAX, -1e16]);
}

#[test]
fn a_comma_is_explained() {
    let said = error("comma", "1.5;2.0\n3.0;1,5\n");
    assert_eq!(said, "row 2, column 2: «1,5» has a comma. Decimals go with a point, and semicolons part the columns");
}

#[test]
fn what_is_not_a_table_says_where() {
    assert_eq!(error("empty", ""), "the table has no rows");
    assert_eq!(error("word", "1;2\n3;x\n"), "row 2, column 2: «x» is not a number");
    assert_eq!(error("hole", "1;;3\n"), "row 1, column 2 is empty");
    assert_eq!(error("blank line", "1\n\n2\n"), "row 2, column 1 is empty");
    assert_eq!(error("uneven", "1;2\n3\n"), "columns in row 2: 1, and in row 1: 2");
    assert_eq!(error("infinite", "1;2\n3;inf\n"), "row 2, column 2: inf is not a finite number");
    let (code, _, said) = probe("latin", b"1;2\n3;\xf1\n");
    assert!(code == 1 && said.ends_with("it is not text in UTF-8\n"), "{said}");
}

#[test]
fn a_file_that_is_not_there_is_explained() {
    let (code, said, error) = run(&["probe", "no está.txt"]);
    assert_eq!((code, said.as_str()), (1, ""));
    assert_eq!(error, "ogr3d: no está.txt: there is no such file\n");
}

/// The examples that the programs have, which are made with Python.
fn example(name: &str) -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../core/ogr3d_core/examples/made").join(name)
}

/// What `model` says of a project, line by line, and its fingerprint apart.
fn model(file: &Path) -> (Vec<String>, String) {
    let (code, said, error) = run(&[OsStr::new("model"), file.as_os_str()]);
    assert_eq!((code, error.as_str()), (0, ""));
    let (prints, rest): (Vec<_>, Vec<_>) = said.lines().partition(|line| line.starts_with("fingerprint for "));
    assert_eq!(prints.len(), 1, "{said}");
    (rest.into_iter().map(Into::into).collect(), prints[0].into())
}

#[test]
fn model_says_what_each_example_has() {
    let mut all = Vec::new();
    // as the script of each one says
    for (name, program, origin, pieces, materials, copies) in [
        ("slope_stability.exs", "example_slope", "680000.0;4160000.0", 6, 3, 1),
        ("rockfall.exr", "example_rockfall", "none", 3, 2, 1),
        ("runout.exm", "example_runout", "none", 2, 1, 1),
        ("stress_strain.exd", "example_stress", "none", 3, 3, 0),
    ] {
        let (said, print) = model(&example(name));
        let wanted = [
            "format: 1".to_string(),
            format!("saved by: {program} 0.1.0"),
            format!("origin: {origin}"),
            format!("pieces: {pieces}"),
            format!("materials: {materials}"),
            format!("copies of files: {copies}"),
            "not looked at: whether a copy is damaged, and whether two things have the same name".to_string(),
        ];
        assert_eq!(said, wanted, "{name}");
        let print = print.strip_prefix(&format!("fingerprint for {program}: ")).unwrap().to_string();
        assert!(print.len() == 64 && print.bytes().all(|one| one.is_ascii_hexdigit()), "{print}");
        all.push(print);
    }
    all.dedup();
    assert_eq!(all.len(), 4);
}

#[test]
fn what_is_not_a_project_says_why() {
    for (file, why) in [
        (example("slope_stability.py"), "it is not a project of these programs"),
        (example("no está.exs"), "there is no such file"),
        (example(""), "there is no such file"),
    ] {
        let (code, said, error) = run(&[OsStr::new("model"), file.as_os_str()]);
        assert_eq!((code, said.as_str()), (1, ""));
        assert_eq!(error, format!("ogr3d: {}: {why}\n", file.display()));
    }
}

#[test]
fn an_order_that_does_not_exist_teaches_the_ones_that_do() {
    for orders in [&[][..], &["fly"], &["probe"], &["probe", "a", "b"], &["model"], &["version", "x"]] {
        let (code, said, error) = run(orders);
        assert_eq!((code, said.as_str()), (2, ""), "{orders:?}");
        assert!(error.contains("ogr3d probe <file>") && error.contains("ogr3d model <file>"), "{error}");
    }
    let (code, said, _) = run(&["--help"]);
    assert!(code == 0 && said.contains("ogr3d version"), "{said}");
}

#[test]
fn it_does_not_ask_for_python() {
    // the libraries a program asks for are written in it by their name
    let program = fs::read(PROGRAM).unwrap().to_ascii_lowercase();
    for name in [&b"python3"[..], b"libpython"] {
        assert!(!program.windows(name.len()).any(|w| w == name));
    }
}

// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! The fingerprint of a model for a program: a text that changes if anything changes
//! that reaches its calculation, and with nothing else. With it, it is known whether a
//! result is of the model as it is.
//!
//! It is the SHA-256 of what counts, each thing with a letter that says what it is:
//!
//! | | |
//! |---|---|
//! | `n` | a number, in its eight bytes |
//! | `w` | a whole number, in eight bytes too |
//! | `y`, `x` | yes, no |
//! | `t` | a text: how many bytes, and those in UTF-8 |
//! | `l` | a list, a point or a range: how many there are, and each one |
//! | `r` | several data: how many there are, and each one with its name, by the order of them |
//! | `p` | a piece: its place in the list, from 1 |
//! | `-` | something that is named and is not there |
//!
//! The bytes of a number go from the lowest to the highest. A material and a file are
//! what they have, and not where they are. What does not count is left out, and so are
//! what is empty, what is as it started, and the properties of a material that are of no
//! group of the program. The core of the programs works it out too, in Python, and the
//! two have to give the same.

use super::kinds::{Kind, What};
use super::read::Model;
use super::value::Value;
use sha2::{Digest, Sha256};
use std::collections::{HashMap, HashSet};

impl Model {
    /// The programs that keep something in it, by the names that they have inside the
    /// project.
    pub fn programs(&self) -> impl Iterator<Item = &str> {
        self.programs.keys().map(String::as_str)
    }

    /// A text of 64 letters that changes if anything changes that reaches the
    /// calculation of `program`, and with nothing else: not with a name, a color or what
    /// is of other programs. If it keeps nothing in the model, there is none.
    #[must_use]
    pub fn fingerprint(&self, program: &str) -> Option<String> {
        let kind = self.programs.get(program)?;
        let mine = self.all.get("programs").get(program);
        let places =
            self.all.get("pieces").list().iter().zip(1u64..).filter_map(|(one, at)| Some((one.get("id").text()?, at)));
        let identities = |there| self.all.get(there).list().iter().filter_map(|one| Some((one.get("id").text()?, one)));
        let mut writing = Writing {
            model: self,
            kind,
            mine,
            groups: mine.get("groups").list().iter().filter_map(Value::text).collect(),
            places: places.collect(),
            things: ["materials", "files"].into_iter().flat_map(identities).collect(),
            said: HashMap::new(),
        };
        // the materials and the files go where they are named
        let parts = self.format.model.fields().iter().filter(|(name, _)| name != "materials" && name != "files");
        let said = writing.record(parts, &self.all);
        Some(Sha256::digest(said).iter().map(|byte| format!("{byte:02x}")).collect())
    }
}

const GONE: &[u8] = b"-";

struct Writing<'m> {
    model: &'m Model,
    /// What each datum of the program is, and what the model has of it.
    kind: &'m Kind,
    mine: &'m Value,
    groups: HashSet<&'m str>,
    places: HashMap<&'m str, u64>,
    /// Each material and each file, by its identity.
    things: HashMap<&'m str, &'m Value>,
    /// What has been said of those that have been named, for they are named many times.
    said: HashMap<String, Vec<u8>>,
}

impl<'m> Writing<'m> {
    /// Those of `fields` that count and are not as they started, by their names.
    fn record<'k>(&mut self, fields: impl Iterator<Item = &'k (String, Kind)>, values: &Value) -> Vec<u8> {
        let mut fields: Vec<_> = fields.filter(|(_, kind)| kind.counts()).collect();
        fields.sort_by_key(|(name, _)| name);
        let mut each = Vec::new();
        for (name, kind) in fields {
            let value = values.get(name);
            if *value != Value::Empty && *value != kind.start {
                let said = self.said(kind, value);
                if !said.is_empty() {
                    each.push([text(name), said].concat());
                }
            }
        }
        several(b"r", &each)
    }

    /// `value`, in bytes, and none if it is as if it was empty.
    fn said(&mut self, kind: &Kind, value: &Value) -> Vec<u8> {
        match (&kind.what, value) {
            (What::Piece, Value::Text(identity)) => match self.places.get(identity.as_str()) {
                Some(at) => [b"p".as_slice(), &at.to_le_bytes()].concat(),
                None => GONE.into(),
            },
            (What::Material, Value::Text(identity)) => self.thing("materials", identity),
            (What::File, Value::Text(identity)) => self.thing("files", identity),
            (What::Faces, _) => self.said(self.model.format.place(value), value),
            (What::List { of, .. }, Value::List(all)) => {
                let each: Vec<_> = all.iter().map(|one| self.said(of, one)).collect();
                several(b"l", &each)
            }
            (What::Record(fields), _) => self.record(fields.iter(), value),
            // the programs, and of them only its own
            (What::Map(of), _) => self.said(of, self.mine),
            (What::Data, _) => self.said(self.kind, value),
            (What::Groups, Value::Record(all)) => {
                let mut each = Vec::new();
                for (name, values) in all {
                    let Some(kind) = self.model.groups.get(name).filter(|_| self.groups.contains(name.as_str())) else {
                        continue;
                    };
                    let said = self.said(kind, values);
                    if said != several(b"r", &[]) {
                        each.push([text(name), said].concat());
                    }
                }
                if each.is_empty() {
                    Vec::new()
                } else {
                    several(b"r", &each)
                }
            }
            _ => plain(value),
        }
    }

    fn thing(&mut self, there: &str, identity: &str) -> Vec<u8> {
        if let Some(said) = self.said.get(identity) {
            return said.clone();
        }
        let one = self.things.get(identity).copied();
        let list = self.model.format.model.fields().iter().find(|(name, _)| name == there);
        let said = match (one, list.map(|(_, kind)| &kind.what)) {
            (Some(one), Some(What::List { of, .. })) => self.said(of, one),
            _ => GONE.into(),
        };
        self.said.insert(identity.to_owned(), said.clone());
        said
    }
}

/// What has nothing inside that is named.
fn plain(value: &Value) -> Vec<u8> {
    match value {
        Value::Empty => Vec::new(),
        Value::YesNo(true) => b"y".into(),
        Value::YesNo(false) => b"x".into(),
        Value::Whole(number) => [b"w".as_slice(), &number.to_le_bytes()].concat(),
        Value::Number(number) => [b"n".as_slice(), &number.to_le_bytes()].concat(),
        Value::Text(said) => [b"t".to_vec(), text(said)].concat(),
        Value::List(all) => several(b"l", &all.iter().map(plain).collect::<Vec<_>>()),
        Value::Record(all) => {
            let each: Vec<_> = all.iter().map(|(name, one)| [text(name), plain(one)].concat()).collect();
            several(b"r", &each)
        }
    }
}

fn text(said: &str) -> Vec<u8> {
    [&how_many(said.len()), said.as_bytes()].concat()
}

fn several(letter: &[u8], each: &[Vec<u8>]) -> Vec<u8> {
    [letter, &how_many(each.len()), &each.concat()].concat()
}

fn how_many(number: usize) -> [u8; 8] {
    (number as u64).to_le_bytes()
}

#[cfg(test)]
mod tests {
    use super::{Digest, Sha256};

    /// The examples of its standard: NIST, FIPS 180-4, and its examples of SHA-256.
    #[test]
    fn sha_256_is_the_one_of_its_standard() {
        let of = |said: &[u8]| Sha256::digest(said).iter().map(|byte| format!("{byte:02x}")).collect::<String>();
        assert_eq!(of(b"abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
        let two_blocks = b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq";
        assert_eq!(of(two_blocks), "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1");
    }
}

// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! Opens the file of a project: a ZIP with the model, as text, and a copy of each
//! file that was brought. The form of a ZIP is that of its own document, APPNOTE 6.3.
//!
//! It admits the same as the core of the programs, in Python, and the tests look at
//! it. The copies are not taken out, and so it is not known whether they are right.

use miniz_oxide::inflate::core::{decompress, inflate_flags, DecompressorOxide};
use miniz_oxide::inflate::TINFLStatus;
use ogr3d_base::Error;
use ogr3d_model::Model;
use std::collections::HashSet;
use std::fs::File;
use std::io::{self, Read, Seek, SeekFrom};
use std::path::Path;

/// What the model is called inside.
const MODEL: &[u8] = b"model.json";
/// How long its text can be, in bytes: what is longer would fill the memory.
const LONGEST: u64 = 1 << 28;

const START: &[u8] = b"PK\x03\x04";
const PLACE: &[u8] = b"PK\x01\x02";
const END: &[u8] = b"PK\x05\x06";
const LONG_END: &[u8] = b"PK\x06\x06";
const WHERE_LONG_END: &[u8] = b"PK\x06\x07";

/// What is not read of a ZIP: what is ciphered, in one way or in another, and what
/// only is what changes of another file.
const NOT_READ: u64 = 0x01 | 0x40 | 0x20;
const IN_UTF_8: u64 = 0x800;
const AS_IT_IS: u64 = 0;
const PRESSED: u64 = 8;
/// The last version of a ZIP that is known, in tenths.
const KNOWN: u64 = 63;

/// Something that is inside, as the list at the end of the ZIP says.
struct Place {
    name: Vec<u8>,
    flags: u64,
    method: u64,
    sum: u64,
    pressed: u64,
    size: u64,
    at: i128,
}

/// The model of the project that is in `path`.
///
/// # Errors
///
/// If it is not a project, or it cannot be read. It says why.
pub(crate) fn model(path: &Path) -> Result<Model, Error> {
    if !path.is_file() {
        return Err(Error::new("there is no such file"));
    }
    let mut file = File::open(path).map_err(not_read)?;
    looks_like_one(&mut file)?;
    let (places, list_at) = places(&mut file)?;
    let text = text_of_the_model(&mut file, &places, list_at)?;
    let model = ogr3d_model::read(&text)?;
    let copies = model.value().get("files").list().iter().filter_map(|one| one.get("inside").text());
    let copies: HashSet<&[u8]> = copies.map(str::as_bytes).collect();
    let (copies, others): (Vec<&Place>, Vec<&Place>) =
        places.iter().partition(|one| copies.contains(one.name.as_slice()));
    // what is not known can be there to do harm
    if let Some(one) = others.iter().find(|one| one.name != MODEL && one.name != b"files/") {
        return Err(Error::new(format!("it has something inside that is not of a project: {}", one.called())));
    }
    if let Some(one) = copies.iter().find(|one| !one.can_be_read()) {
        return Err(Error::new(format!("{}: {BADLY}", one.called())));
    }
    Ok(model)
}

const BADLY: &str = "it is not packed as it has to be";

fn badly() -> Error {
    Error::new(BADLY)
}

fn not_read(error: io::Error) -> Error {
    Error::new(format!("it cannot be read: {error}"))
}

impl Place {
    /// Its name, which is not to be trusted, in one line and not too long.
    fn called(&self) -> String {
        format!("«{}»", crate::in_one_line(&String::from_utf8_lossy(&self.name)))
    }

    fn can_be_read(&self) -> bool {
        self.flags & NOT_READ == 0 && matches!(self.method, AS_IT_IS | PRESSED)
    }
}

/// What there is from `at` on: `long` bytes, or up to the end if there are fewer.
fn piece(file: &mut File, at: u64, long: u64) -> Result<Vec<u8>, Error> {
    let mut found = Vec::new();
    file.seek(SeekFrom::Start(at)).and_then(|_| file.take(long).read_to_end(&mut found)).map_err(not_read)?;
    Ok(found)
}

/// The number that is in `long` bytes from `at` on. The lowest one goes first.
fn number(bytes: &[u8], at: usize, long: usize) -> u64 {
    bytes[at..at + long].iter().rev().fold(0, |sum, byte| sum << 8 | u64::from(*byte))
}

/// It starts and ends as a ZIP, with nothing before nor after.
fn looks_like_one(file: &mut File) -> Result<(), Error> {
    let size = file.metadata().map_err(not_read)?.len();
    let start = piece(file, 0, 30 + MODEL.len() as u64)?;
    let end = piece(file, size.saturating_sub(22), 22)?;
    if !start.starts_with(START) || !(end.starts_with(END) || start.ends_with(MODEL)) {
        return Err(Error::new("it is not a project of these programs"));
    }
    if !end.starts_with(END) {
        return Err(Error::new("it is not whole: its end is missing"));
    }
    Ok(())
}

/// All that is inside, and where the list that says it begins.
fn places(file: &mut File) -> Result<(Vec<Place>, u64), Error> {
    let mut end_at = file.metadata().map_err(not_read)?.len() - 22;
    let end = piece(file, end_at, 22)?;
    // it says how long is what there is after it, which is nothing: another end in its
    // place would be that of another ZIP
    if end[20..] != [0, 0] && end[1..].windows(4).any(|some| some == END) {
        return Err(badly());
    }
    let (mut long, mut from) = (number(&end, 12, 4), number(&end, 16, 4));
    if let Some(found) = long_end(file, end_at)? {
        (long, from, end_at) = found;
    }
    let list_at = end_at.checked_sub(long).ok_or_else(badly)?;
    // where each thing is, if something had been put before: it is looked at below
    let moved = i128::from(list_at) - i128::from(from);
    file.seek(SeekFrom::Start(list_at)).map_err(not_read)?;
    let mut list = io::BufReader::new(file.take(long));
    let mut found = Vec::new();
    let mut read = 0;
    while read < long {
        let (place, size) = place(&mut list, moved)?;
        found.push(place);
        read += size;
    }
    if !found.iter().any(|one| one.name == MODEL) {
        return Err(Error::new("it is not a project of these programs"));
    }
    let names: HashSet<&[u8]> = found.iter().map(|one| one.name.as_slice()).collect();
    if names.len() < found.len() || found.iter().map(|one| one.at).min() != Some(0) {
        return Err(badly());
    }
    Ok((found, list_at))
}

/// What a ZIP of more than 4 GB, or with something after them, says of its list: how long
/// it is, where it begins and where it ends.
fn long_end(file: &mut File, end_at: u64) -> Result<Option<(u64, u64, u64)>, Error> {
    let Some(before) = end_at.checked_sub(20) else { return Ok(None) };
    let there = piece(file, before, 20)?;
    if !there.starts_with(WHERE_LONG_END) {
        return Ok(None);
    }
    let at = number(&there, 8, 8);
    let last = before.checked_sub(56).filter(|last| at <= *last).ok_or_else(badly)?;
    if number(&there, 4, 4) != 0 || number(&there, 16, 4) > 1 {
        return Err(badly());
    }
    let (mut more, mut end) = (last - at, piece(file, at, 56)?);
    if !end.starts_with(LONG_END) {
        (more, end) = (0, piece(file, last, 56)?);
    }
    let (size, long, from) = (number(&end, 4, 8), number(&end, 40, 8), number(&end, 48, 8));
    let right = from.checked_add(long) == Some(at) && size.checked_add(12) == Some(56 + more);
    if !end.starts_with(LONG_END) || !right {
        return Err(badly());
    }
    Ok(Some((long, from, last - more)))
}

/// The next one of the list, and how long it says that it is there.
fn place(list: &mut impl Read, moved: i128) -> Result<(Place, u64), Error> {
    let mut some = |long: u64| {
        let mut found = Vec::new();
        list.take(long).read_to_end(&mut found).map(|_| found).map_err(not_read)
    };
    let said = some(46)?;
    if said.len() != 46 || !said.starts_with(PLACE) || number(&said, 6, 1) > KNOWN {
        return Err(badly());
    }
    let (name, more, comment) = (number(&said, 28, 2), number(&said, 30, 2), number(&said, 32, 2));
    let size = 46 + name + more + comment;
    let (name, more, _) = (some(name)?, some(more)?, some(comment)?);
    let flags = number(&said, 8, 2);
    if flags & IN_UTF_8 != 0 && std::str::from_utf8(&name).is_err() {
        return Err(badly());
    }
    let mut found = Place {
        flags,
        method: number(&said, 10, 2),
        sum: number(&said, 16, 4),
        pressed: number(&said, 20, 4),
        size: number(&said, 24, 4),
        at: i128::from(number(&said, 42, 4)),
        name,
    };
    long_numbers(&mut found, &more)?;
    found.at += moved;
    Ok((found, size))
}

/// Reads what does not fit in the four bytes of each number, which is written apart.
fn long_numbers(place: &mut Place, mut more: &[u8]) -> Result<(), Error> {
    const ELSEWHERE: u64 = 0xFFFF_FFFF;
    while more.len() >= 4 {
        let (what, long) = (number(more, 0, 2), number(more, 2, 2) as usize);
        let mut said = more.get(4..4 + long).ok_or_else(badly)?;
        more = &more[4 + long..];
        if what == 1 {
            let mut next = || {
                let found = said.get(..8).map(|some| number(some, 0, 8)).ok_or_else(badly);
                said = said.get(8..).unwrap_or(&[]);
                found
            };
            if place.size == ELSEWHERE {
                place.size = next()?;
            }
            if place.pressed == ELSEWHERE {
                place.pressed = next()?;
            }
            if place.at == i128::from(ELSEWHERE) {
                place.at = i128::from(next()?);
            }
        } else if what == 0x7075 {
            // its name in another way, which is not used here but has to be right
            let of_this = said.len() >= 5 && said[0] == 1 && number(said, 1, 4) == u64::from(sum(&place.name));
            if said.len() < 5 || of_this && std::str::from_utf8(&said[5..]).is_err() {
                return Err(badly());
            }
        }
    }
    Ok(())
}

fn text_of_the_model(file: &mut File, places: &[Place], list_at: u64) -> Result<Vec<u8>, Error> {
    let badly = || Error::new(format!("model.json: {BADLY}"));
    // each thing ends where the next one begins, and the last one, where the list does
    let mut by_place: Vec<&Place> = places.iter().collect();
    by_place.sort_by_key(|one| one.at);
    let which = by_place.iter().position(|one| one.name == MODEL).ok_or_else(badly)?;
    let (place, next) = (by_place[which], by_place.get(which + 1).map_or(i128::from(list_at), |one| one.at));
    if place.size > LONGEST {
        return Err(Error::new("the text of its model is too long to be read"));
    }
    let at = u64::try_from(place.at).map_err(|_| badly())?;
    let header = piece(file, at, 30)?;
    if !place.can_be_read() || header.len() != 30 || !header.starts_with(START) {
        return Err(badly());
    }
    let (name, more) = (number(&header, 26, 2), number(&header, 28, 2));
    let from = at + 30 + name + more;
    let end = i128::from(from) + i128::from(place.pressed);
    if piece(file, at + 30, name)? != MODEL || end > next && next != place.at {
        return Err(badly());
    }
    file.seek(SeekFrom::Start(from)).map_err(not_read)?;
    let mut source = file.take(place.pressed);
    let most = place.size as usize + 1; // one more than it says, to know if there are more
    let text = if place.method == PRESSED {
        unpressed(&mut source, most)?
    } else {
        let mut text = Vec::new();
        source.take(most as u64).read_to_end(&mut text).map_err(not_read)?;
        Some(text)
    };
    text.filter(|text| text.len() as u64 == place.size && u64::from(sum(text)) == place.sum).ok_or_else(badly)
}

/// What was pressed in `source`, up to `most` bytes, and nothing if it is not right.
fn unpressed(source: &mut io::Take<&mut File>, most: usize) -> Result<Option<Vec<u8>>, Error> {
    const FLAGS: u32 =
        inflate_flags::TINFL_FLAG_USING_NON_WRAPPING_OUTPUT_BUF | inflate_flags::TINFL_FLAG_HAS_MORE_INPUT;
    let mut state = Box::<DecompressorOxide>::default();
    // it grows as it is filled: how long it says that it is may not be true
    let mut text = vec![0; most.min(1 << 20)];
    let mut written = 0;
    let mut given = vec![0; 1 << 16];
    loop {
        let some = source.read(&mut given).map_err(not_read)?;
        let mut left = &given[..some];
        if left.is_empty() {
            text.truncate(written);
            return Ok((source.limit() == 0).then_some(text));
        }
        loop {
            let (status, used, more) = decompress(&mut state, left, &mut text, written, FLAGS);
            (left, written) = (&left[used..], written + more);
            match status {
                TINFLStatus::Done => {
                    text.truncate(written);
                    return Ok(Some(text));
                }
                TINFLStatus::NeedsMoreInput => break,
                TINFLStatus::HasMoreOutput if text.len() < most => text.resize(most.min(2 * text.len()), 0),
                _ => return Ok(None),
            }
        }
    }
}

/// The sum that a ZIP has of each thing: CRC-32, as APPNOTE 4.4.7 says it.
fn sum(bytes: &[u8]) -> u32 {
    const TABLE: [u32; 256] = {
        let mut table = [0; 256];
        let mut at = 0;
        while at < 256 {
            let mut value = at as u32;
            let mut bit = 0;
            while bit < 8 {
                value = if value & 1 == 1 { value >> 1 ^ 0xEDB8_8320 } else { value >> 1 };
                bit += 1;
            }
            table[at] = value;
            at += 1;
        }
        table
    };
    !bytes.iter().fold(!0, |sum, byte| TABLE[usize::from(sum as u8 ^ byte)] ^ sum >> 8)
}

#[cfg(test)]
mod tests {
    use super::sum;

    /// The value that the catalogues of sums give to know a CRC-32.
    #[test]
    fn the_sum_is_the_one_of_a_zip() {
        assert_eq!(sum(b"123456789"), 0xCBF4_3926);
        assert_eq!(sum(b""), 0);
    }
}

// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 Samuel Sáez López

//! Leaves the stamp of this piece, which cannot depend on itself: it takes its
//! own file.

#[path = "src/stamp.rs"]
#[allow(unreachable_pub)]
mod stamp;

fn main() {
    stamp::leave();
}

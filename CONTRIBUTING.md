# Contributing to OGR Core3D

Thanks for wanting to help. *OpenGeoRock* (or *OGR Suite*) is the umbrella over the suite's programs;
**OGR Core3D** is what its 3D programs share, and it is what this repository contains.

Licence: **AGPL-3.0-or-later**. Contributions are accepted under the terms in [`CLA.md`](CLA.md), the
same agreement as the rest of the suite. Read it before your first pull request, and add your line to
[`CONTRIBUTORS.md`](CONTRIBUTORS.md).

How to prepare, build and test it is in [`AGENTS.md`](AGENTS.md), in Spanish. Every run of the tests ends
saying whether the result is good to publish.

## What a change must satisfy

- **The specification comes first.** No code without an approved one in `spec/`.
- **Nothing is made up.** Every formula cites its published source, and every result is checked against
  something external: a closed-form solution, a test or a published case.
- **All the computation is in Rust**; the window and the files, in Python.
- **Nothing here names a program.** The engine, the core and the interface do not know which ones exist.
- **What a program may use is on a list.** Removing or changing something on it needs a new version number
  and a line in the changelog.
- **No names of commercial geotechnical software**, in files, commit messages or branch names. Write
  "the reference program", and cite the scientific source.
- Every source file carries the licence header, every visible text has its Spanish, and no setting may
  do nothing.

The full rules are in the [principles](spec/constitution/principles.md) (in Spanish). They apply equally
to people and to AI agents.

## Commits and branches

- Branch from `main` as `dev/short-description`.
- Sign off your commits: `git commit -s -m "..."` (Developer Certificate of Origin).
- Start the subject with the piece you change, in English: `terrain: read contour lines from a DXF`.

---

© 2026 Samuel Sáez López — AGPL-3.0-or-later

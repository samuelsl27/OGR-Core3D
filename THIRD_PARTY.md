# Third-party notices

OGR Core3D is released under the AGPL-3.0-or-later (see [`LICENSE`](LICENSE)). It uses the following
works, which are distributed under their own licences. All of them are compatible with it.

## Inside what is compiled

These libraries are inside the engine, `ogr3d_engine`, or the program `ogr3d`. A test compares this list
with what Rust puts there. Those that offer a choice of licences are used under the MIT licence.

| Library | Licence | Copyright |
|---|---|---|
| [adler2](https://github.com/oyvindln/adler2) (only in `ogr3d`) | MIT | Jonas Schievink, oyvindln |
| [block-buffer](https://github.com/RustCrypto/utils) | MIT | © 2018–2025 The RustCrypto Project Developers |
| [cfg-if](https://github.com/rust-lang/cfg-if) | MIT | © 2014 Alex Crichton |
| [cpufeatures](https://github.com/RustCrypto/utils) | MIT | © 2020–2026 The RustCrypto Project Developers |
| [crypto-common](https://github.com/RustCrypto/traits) | MIT | © 2021–2026 RustCrypto Developers |
| [digest](https://github.com/RustCrypto/traits) | MIT | © 2017–2025 RustCrypto Developers, © 2017 Artyom Pavlov |
| [hybrid-array](https://github.com/RustCrypto/hybrid-array) | MIT | © 2022–2026 The RustCrypto Project Developers |
| [itoa](https://github.com/dtolnay/itoa) | MIT | David Tolnay |
| [libc](https://github.com/rust-lang/libc) | MIT | © The Rust Project Developers |
| [matrixmultiply](https://github.com/bluss/matrixmultiply) | MIT | © 2016–2023 Ulrik Sverdrup “bluss”, © 2018 R. Janis Goldschmidt, © 2021 DutchGhost |
| [memchr](https://github.com/BurntSushi/memchr) | MIT | © 2015 Andrew Gallant |
| [miniz_oxide](https://github.com/Frommi/miniz_oxide) (only in `ogr3d`) | MIT | © 2013–2014 RAD Game Tools and Valve Software, © 2010–2014 Rich Geldreich and Tenacious Software LLC, © 2017 Frommi |
| [ndarray](https://github.com/rust-ndarray/ndarray) | MIT | © 2015–2021 Ulrik Sverdrup “bluss”, Jim Turner and ndarray developers |
| [num-complex](https://github.com/rust-num/num-complex) | MIT | © 2014 The Rust Project Developers |
| [num-integer](https://github.com/rust-num/num-integer) | MIT | © 2014 The Rust Project Developers |
| [num-traits](https://github.com/rust-num/num-traits) | MIT | © 2014 The Rust Project Developers |
| [numpy](https://github.com/PyO3/rust-numpy) (the one of Rust) | BSD-2-Clause | © 2017 Toshiki Teramura |
| [once_cell](https://github.com/matklad/once_cell) | MIT | Aleksey Kladov |
| [pyo3](https://github.com/PyO3/pyo3) | MIT | © 2023–present PyO3 Project and Contributors |
| [pyo3-ffi](https://github.com/PyO3/pyo3) | MIT | © 2023–present PyO3 Project and Contributors |
| [rawpointer](https://github.com/bluss/rawpointer) | MIT | © 2015 bluss |
| [rustc-hash](https://github.com/rust-lang/rustc-hash) | MIT | The Rust Project Developers |
| [serde_core](https://github.com/serde-rs/serde) | MIT | Erick Tryzelaar, David Tolnay |
| [serde_json](https://github.com/serde-rs/json) | MIT | Erick Tryzelaar, David Tolnay. Its reading of numbers is adapted from rust-lexical, of Alexander Huszagh |
| [sha2](https://github.com/RustCrypto/hashes) | MIT | © 2016–2026 The RustCrypto Project Developers, © 2016 Artyom Pavlov, © 2009–2013 Mozilla Foundation |
| [typenum](https://github.com/paholg/typenum) | MIT | © 2014 Paho Lurie-Gregg |
| [zmij](https://github.com/dtolnay/zmij) | MIT | David Tolnay, from the work of Victor Zverovich |

The [standard library of Rust](https://github.com/rust-lang/rust) is inside the engine and inside the
program `ogr3d`: MIT or Apache-2.0, © The Rust Project Contributors. The notices of its own parts come
with Rust, in `COPYRIGHT-library.html`.

## Installed beside it

They are not in this repository nor in its packages.

| Library | Licence | Used for |
|---|---|---|
| [NumPy](https://numpy.org) | BSD-3-Clause and others | the tables that go in and out of the engine |
| [OGR Core](https://github.com/samuelsl27/OGR-Core) | AGPL-3.0-or-later, the same author | the units, and the runner of the tests |
| [OGR GUI](https://github.com/samuelsl27/OGR-GUI) | AGPL-3.0-or-later, the same author | the pieces of the window. Its icons and libraries are in its own notices |
| [PySide6](https://www.qt.io/qt-for-python) (Qt) | LGPL-3.0 | the window |

OGR Core brings these. They are installed, and nothing of this repository loads them:

| Library | Licence | Brought by |
|---|---|---|
| [SciPy](https://scipy.org) | BSD-3-Clause. Inside it, the GCC runtime: GPL-3.0 with its exception, which lets any program use it | OGR Core |
| [Shapely](https://github.com/shapely/shapely) | BSD-3-Clause. Inside it, as a library of its own, [GEOS](https://libgeos.org): LGPL-2.1 | OGR Core |
| [h5py](https://www.h5py.org) | BSD-3-Clause. Inside it, HDF5, with a licence like it | OGR Core |
| [ezdxf](https://github.com/mozman/ezdxf) | MIT | OGR Core |
| [ReportLab](https://www.reportlab.com) | BSD-3-Clause. Among its fonts, DarkGarden: GPL-2.0, with an exception for the documents that use it. It is not used, and what is handed out with everything inside can leave it out | OGR Core |
| [fontTools](https://github.com/fonttools/fonttools) | MIT | ezdxf |
| [pyparsing](https://github.com/pyparsing/pyparsing) | MIT | ezdxf |
| [typing_extensions](https://github.com/python/typing_extensions) | PSF-2.0 | ezdxf |
| [Pillow](https://python-pillow.github.io) | MIT-CMU | ReportLab |
| [charset-normalizer](https://github.com/jawah/charset_normalizer) | MIT | ReportLab |

Only to compile and to test: [maturin](https://www.maturin.rs) (MIT or Apache-2.0) and
[syn](https://github.com/dtolnay/syn) (MIT or Apache-2.0).

## The MIT licence

> Permission is hereby granted, free of charge, to any
> person obtaining a copy of this software and associated
> documentation files (the "Software"), to deal in the
> Software without restriction, including without
> limitation the rights to use, copy, modify, merge,
> publish, distribute, sublicense, and/or sell copies of
> the Software, and to permit persons to whom the Software
> is furnished to do so, subject to the following
> conditions:
>
> The above copyright notice and this permission notice
> shall be included in all copies or substantial portions
> of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF
> ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED
> TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A
> PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT
> SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY
> CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
> OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR
> IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
> DEALINGS IN THE SOFTWARE.

## The BSD 2-Clause licence

> Redistribution and use in source and binary forms, with or without
> modification, are permitted provided that the following conditions are met:
>
> * Redistributions of source code must retain the above copyright notice, this
>   list of conditions and the following disclaimer.
>
> * Redistributions in binary form must reproduce the above copyright notice,
>   this list of conditions and the following disclaimer in the documentation
>   and/or other materials provided with the distribution.
>
> THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
> AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
> IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
> DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
> FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
> DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
> SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
> CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
> OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
> OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

## The way of working

The templates of `spec/features/000-plantilla/` and the skills `/sdd-*` of `.claude/` are an adaptation to
this suite, in Spanish, of [hello-sdd](https://github.com/mouredev/hello-sdd) (Apache-2.0). They are not in
the packages.

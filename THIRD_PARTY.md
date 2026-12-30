# Third-party notices

OGR Core3D is released under the AGPL-3.0-or-later (see [`LICENSE`](LICENSE)). It uses the following
works, which are distributed under their own licences. All of them are compatible with it.

## Inside what is compiled

These libraries are inside the engine, `ogr3d_engine`. A test compares this list with what Rust puts
there. Those that offer a choice of licences are used under the MIT licence.

| Library | Licence | Copyright |
|---|---|---|
| [libc](https://github.com/rust-lang/libc) | MIT | © The Rust Project Developers |
| [matrixmultiply](https://github.com/bluss/matrixmultiply) | MIT | © 2016–2023 Ulrik Sverdrup “bluss”, © 2018 R. Janis Goldschmidt, © 2021 DutchGhost |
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

The [standard library of Rust](https://github.com/rust-lang/rust) is inside the engine and inside the
program `ogr3d`: MIT or Apache-2.0, © The Rust Project Contributors. The notices of its own parts come
with Rust, in `COPYRIGHT-library.html`.

## Installed beside it

They are not in this repository nor in its packages.

| Library | Licence | Used for |
|---|---|---|
| [NumPy](https://numpy.org) | BSD-3-Clause and others | the tables that go in and out of the engine |
| [OGR GUI](https://github.com/samuelsl27/OGR-GUI) | AGPL-3.0-or-later, the same author | the pieces of the window. Its icons and libraries are in its own notices |
| [PySide6](https://www.qt.io/qt-for-python) (Qt) | LGPL-3.0 | the window |

Only to compile and to test: [maturin](https://www.maturin.rs) (MIT or Apache-2.0),
[syn](https://github.com/dtolnay/syn) (MIT or Apache-2.0) and
[OGR Core](https://github.com/samuelsl27/OGR-Core) (AGPL-3.0-or-later, the same author).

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

# Licence texts that their packages leave out

Everything in Beonux comes with its licence, and System Settings shows them without a network. Some projects name a licence and forget its text in the package. These are the texts, each copied from the project itself on 29 December 2026:

| File | From |
| :--- | :--- |
| `libraries/drm-fourcc.txt` | `danielzfranklin/drm-fourcc-rs`, `LICENSE` |
| `libraries/gbm-sys.txt` | `Drakulix/gbm.rs`, `LICENSE` |
| `libraries/libseat.txt` | the project has none; a note and the usual words of the licence it names |
| `libraries/Go.txt` | `golang/go`, `LICENSE`, for the language's own library in each program |
| `libraries/poppler.txt` | the server of `World/Rust/poppler-rs` does not answer programs; a note and the usual words of the licence it names |
| `libraries/profiling.txt` | `aclysma/profiling`, `LICENSE-MIT` |
| `libraries/reedsolomon.txt` | `yeqown/reedsolomon`, `LICENSE`, added there in March 2026 |
| `libraries/the-rust-language.txt` | `rust-lang/rust`, `LICENSE-MIT`, for the language's own library in each program |
| `packages/cpptrace.txt` | `jeremy-rifkin/cpptrace`, `LICENSE` |
| `packages/e2fsprogs.txt` | `tytso/e2fsprogs`, `NOTICE` |
| `packages/fish.txt` | `fish-shell/fish-shell`, `doc_src/license.rst` |
| `packages/licenses.txt` | our own note: the package is the collection itself |
| `packages/python-protobuf.txt` | `protocolbuffers/protobuf`, `LICENSE` at v37.1, copied on 30 December 2026; only the image for ARM has this package |
| `spdx/*.txt` | `spdx/license-list-data`, `text/` |

`scripts/licences.py` uses them while an image is built. It stops the build when anything has no text, so a new gap is seen before a person is.

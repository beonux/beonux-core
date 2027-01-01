//! Puts the Beonux that is running, as from a USB stick, on a disk and encrypts
//! the part that a person writes to.
//!
//! The read-only system goes there block by block, with its hashes and the
//! signature on them, so the disk holds what was signed or the installation
//! says that it does not. The settings of a new system come from a file in
//! that same read-only system, never from what somebody did on the key. The
//! language that was chosen on the key is the one exception: its name goes over.
//! They and everything a person saves go into a LUKS2 partition from the first byte
//! on. There is no option to leave the encryption out.
//!
//! Everything that is decided is a plain function ([`disk`], [`keyboard`],
//! [`source`], [`secret`], [`plan`]). [`mod@install`] carries it out through a [`System`],
//! which the tests replace.

#![forbid(unsafe_code)]
#![deny(missing_docs)]

pub mod disk;
pub mod install;
pub mod keyboard;
pub mod options;
pub mod plan;
pub mod secret;
pub mod source;
mod start_files;
pub mod system;
pub mod words;

pub use install::install;
pub use system::System;

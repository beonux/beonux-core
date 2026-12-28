//! Puts a verified Beonux image on a disk and encrypts the part that a person
//! writes to.
//!
//! The image goes on the disk as it is: the start partition, the read-only
//! system and the signatures on it. Then the last partition, which holds the
//! settings and everything a person saves, becomes a LUKS2 partition before
//! the first start. So nothing personal is ever written in the clear, and
//! there is no option to leave the encryption out.
//!
//! Everything that is decided is a plain function ([`disk`], [`keyboard`],
//! [`manifest`], [`secret`], [`plan`]). [`mod@install`] carries it out through a [`System`],
//! which the tests replace.

#![forbid(unsafe_code)]
#![deny(missing_docs)]

pub mod computer;
pub mod disk;
pub mod install;
pub mod keyboard;
pub mod manifest;
pub mod options;
pub mod plan;
pub mod secret;
pub mod system;

pub use install::install;
pub use system::System;

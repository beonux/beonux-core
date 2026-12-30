//! Any transfer file is read without a fault.

#![no_main]
#![forbid(unsafe_code)]
#![warn(missing_docs)]

use libfuzzer_sys::fuzz_target;

#[path = "../properties/sysupdate_transfer.rs"]
mod property;

fuzz_target!(|data: &[u8]| {
    if let Ok(text) = std::str::from_utf8(data) {
        property::holds(text);
    }
});

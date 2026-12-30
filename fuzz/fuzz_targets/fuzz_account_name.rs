//! An account name made from any text can be used.

#![no_main]
#![forbid(unsafe_code)]
#![warn(missing_docs)]

use libfuzzer_sys::fuzz_target;

#[path = "../properties/account_name.rs"]
mod property;

fuzz_target!(|data: &[u8]| {
    if let Ok(text) = std::str::from_utf8(data) {
        property::holds(text);
    }
});

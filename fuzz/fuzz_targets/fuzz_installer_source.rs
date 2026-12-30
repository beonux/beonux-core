#![no_main]
use libfuzzer_sys::fuzz_target;

#[path = "../properties/installer_source.rs"]
mod property;

fuzz_target!(|data: &[u8]| {
    if let Ok(text) = std::str::from_utf8(data) {
        property::holds(text);
    }
});

#![no_main]
use beonux_install::source;
use libfuzzer_sys::fuzz_target;

// The hash and the name go into commands, so they are plain or refused.
fuzz_target!(|data: &[u8]| {
    if let Ok(text) = std::str::from_utf8(data) {
        if let Ok(hash) = source::hash(text) {
            assert!(hash.len() == 64 && hash.bytes().all(|b| b.is_ascii_hexdigit()));
        }
        if let Ok(name) = source::name(text) {
            assert!(name.starts_with("beonux"));
            assert!(!name.contains([' ', '/', '*', '+', '\n']));
        }
    }
});

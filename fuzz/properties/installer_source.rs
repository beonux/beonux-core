//! The hash and the name go into commands, so they are plain or refused.

use beonux_install::source;

/// Stops when it is not so.
pub fn holds(text: &str) {
    if let Ok(hash) = source::hash(text) {
        assert!(hash.len() == 64 && hash.bytes().all(|b| b.is_ascii_hexdigit()));
    }
    if let Ok(name) = source::name(text) {
        assert!(name.starts_with("beonux"));
        assert!(!name.contains([' ', '/', '*', '+', '\n']));
    }
}

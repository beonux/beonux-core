//! A list of check sums names plain files and whole hashes.

/// Stops when it is not so.
pub fn holds(text: &str) {
    if let Ok(entries) = beonux_ctl::parse_sha256sums(text) {
        for e in entries {
            assert_eq!(e.sha256.len(), 64);
            assert!(e
                .sha256
                .bytes()
                .all(|b| b.is_ascii_hexdigit() && !b.is_ascii_uppercase()));
            assert!(!e.filename.is_empty());
            assert!(!e.filename.contains(".."));
            assert!(!e.filename.contains('/'));
            assert!(!e.filename.contains('\\'));
            assert!(!e.filename.bytes().any(|b| b.is_ascii_control()));
        }
    }
}

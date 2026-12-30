//! A key of os-release is a plain word.

/// Stops when it is not so.
pub fn holds(text: &str) {
    let map = beonux_ctl::parse_os_release(text);
    for key in map.keys() {
        assert!(!key.is_empty());
        assert!(key.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'_'));
    }
}

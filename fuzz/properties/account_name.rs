//! A name for an account is safe in commands and in files.

/// Stops when it is not so.
pub fn holds(text: &str) {
    if beonux_ctl::valid_account_name(text) {
        assert!(!text.is_empty() && text.len() <= 32);
        assert!(!text.contains(':'));
        assert!(!text.contains('/'));
        assert!(!text.contains('\\'));
        assert!(!text
            .bytes()
            .any(|b| b.is_ascii_whitespace() || b.is_ascii_control()));
    }
}

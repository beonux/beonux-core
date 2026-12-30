//! Words on the command line are understood or refused in a sentence.

use beonux_ctl::cli::Options;
use beonux_ctl::escape_json;
use beonux_ctl::i18n::{fill, Locale};

/// Stops when it is not so.
pub fn holds(text: &str) {
    let words: Vec<&str> = text.split_whitespace().take(12).collect();
    if let Err(mistake) = Options::parse(&words, Locale::EnGb) {
        assert!(!mistake.is_empty());
    }
    let locale = Locale::from_env_vars(&[Some(text)]);
    let _ = fill(locale.texts().unknown_command, &[text]);
    assert!(!escape_json(text).contains(['\n', '\r']));
}

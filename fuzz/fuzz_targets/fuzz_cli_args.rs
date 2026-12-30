#![no_main]
use beonux_ctl::cli::Options;
use beonux_ctl::escape_json;
use beonux_ctl::i18n::{fill, Locale};
use libfuzzer_sys::fuzz_target;

fuzz_target!(|data: &[u8]| {
    if let Ok(text) = std::str::from_utf8(data) {
        let words: Vec<&str> = text.split_whitespace().take(12).collect();
        if let Err(mistake) = Options::parse(&words, Locale::EnGb) {
            assert!(!mistake.is_empty());
        }
        let locale = Locale::from_env_vars(&[Some(text)]);
        let _ = fill(locale.texts().unknown_command, &[text]);
        assert!(!escape_json(text).contains(['\n', '\r']));
    }
});

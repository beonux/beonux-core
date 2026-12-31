//! `beonux-ctl` says how this Beonux computer stands, and starts an update.
//!
//! [`cli`] has the commands, [`probe`] asks the computer, and [`i18n`] has the texts in six languages. This file reads
//! what the system says about itself. The files of an update and the rules of a start on trial are in beonux-upgrade.
//!
//! # Examples
//!
//! ```
//! use beonux_ctl::parse_os_release;
//!
//! let meta = parse_os_release("ID=beonux\nIMAGE_VERSION=\"0.0.1\"\n");
//! assert_eq!(meta.get("ID").map(String::as_str), Some("beonux"));
//! ```

#![forbid(unsafe_code)]
#![deny(clippy::all)]
#![deny(missing_docs)]
#![deny(rustdoc::broken_intra_doc_links)]

pub mod cli;
pub mod i18n;
pub mod probe;

use std::collections::BTreeMap;

/// Parse `/usr/lib/os-release` key-value content safely, ignoring comments,
/// blank lines, malformed lines, and non-identifier keys.
pub fn parse_os_release(input: &str) -> BTreeMap<String, String> {
    let mut map = BTreeMap::new();
    for raw_line in input.lines() {
        let line = raw_line.trim();
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        let Some((key, val)) = line.split_once('=') else {
            continue;
        };
        let key = key.trim();
        if key.is_empty() || !key.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'_') {
            continue;
        }
        let cleaned = strip_matching_quotes(val.trim());
        map.insert(key.to_string(), cleaned.to_string());
    }
    map
}

fn strip_matching_quotes(s: &str) -> &str {
    let bytes = s.as_bytes();
    if bytes.len() >= 2
        && ((bytes[0] == b'"' && bytes[bytes.len() - 1] == b'"')
            || (bytes[0] == b'\'' && bytes[bytes.len() - 1] == b'\''))
    {
        &s[1..s.len() - 1]
    } else {
        s
    }
}

/// Escape a string according to RFC 8259 JSON string rules.
pub fn escape_json(input: &str) -> String {
    let mut out = String::with_capacity(input.len());
    for ch in input.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => {
                out.push_str(&format!("\\u{:04x}", c as u32));
            }
            c => out.push(c),
        }
    }
    out
}

#[cfg(test)]
mod lib_tests;

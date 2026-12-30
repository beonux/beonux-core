//! `beonux-ctl` says how this Beonux computer stands, and starts an update.
//!
//! [`cli`] has the commands, [`probe`] asks the computer, and [`i18n`] has the texts in six languages. This file has
//! readers for the files of an update and the rules of a start on trial.
//!
//! # Examples
//!
//! ```
//! use beonux_ctl::{compare_versions, parse_os_release};
//! use std::cmp::Ordering;
//!
//! assert_eq!(compare_versions("0.0.999", "0.1.0").unwrap(), Ordering::Less);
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

use std::cmp::Ordering;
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

/// A validated entry from a `systemd-sysupdate` `SHA256SUMS` manifest.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ChecksumEntry {
    /// Lowercase 64-character hexadecimal SHA-256 digest.
    pub sha256: String,
    /// Validated single-component filename (no slashes, `..`, or control bytes).
    pub filename: String,
}

/// Parse and strictly validate a `SHA256SUMS` OTA manifest.
///
/// Rejects invalid hex digests, path traversal (`..`), directory separators,
/// extra whitespace tokens, and ASCII control characters.
pub fn parse_sha256sums(input: &str) -> Result<Vec<ChecksumEntry>, String> {
    let mut entries = Vec::new();
    for (idx, raw_line) in input.lines().enumerate() {
        let line = raw_line.trim();
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        let mut parts = line.split_whitespace();
        let digest = parts
            .next()
            .expect("non-empty trimmed line always yields a token");
        let Some(raw_name) = parts.next() else {
            return Err(format!("line {}: missing filename", idx + 1));
        };
        if parts.next().is_some() {
            return Err(format!("line {}: unexpected extra tokens", idx + 1));
        }
        if digest.len() != 64 || !digest.bytes().all(|b| b.is_ascii_hexdigit()) {
            return Err(format!("line {}: invalid sha256 digest", idx + 1));
        }
        let filename = raw_name.strip_prefix('*').unwrap_or(raw_name);
        if filename.is_empty()
            || filename.contains('/')
            || filename.contains('\\')
            || filename.contains("..")
            || filename.bytes().any(|b| b.is_ascii_control())
        {
            return Err(format!("line {}: unsafe filename", idx + 1));
        }
        entries.push(ChecksumEntry {
            sha256: digest.to_ascii_lowercase(),
            filename: filename.to_string(),
        });
    }
    Ok(entries)
}

/// Compare two dotted numeric version strings (e.g. `0.0.999` vs `0.1.0`)
/// using numeric segment ordering matching `systemd-sysupdate` / `strverscmp`.
pub fn compare_versions(a: &str, b: &str) -> Result<Ordering, String> {
    let parse = |s: &str| -> Result<Vec<u64>, String> {
        let trimmed = s.strip_prefix('v').unwrap_or(s);
        if trimmed.is_empty() {
            return Err("empty version string".to_string());
        }
        trimmed
            .split('.')
            .map(|part| {
                part.parse::<u64>()
                    .map_err(|_| format!("invalid numeric version segment: {part}"))
            })
            .collect()
    };

    let va = parse(a)?;
    let vb = parse(b)?;
    let max_len = va.len().max(vb.len());
    for i in 0..max_len {
        let pa = va.get(i).copied().unwrap_or(0);
        let pb = vb.get(i).copied().unwrap_or(0);
        match pa.cmp(&pb) {
            Ordering::Equal => continue,
            non_eq => return Ok(non_eq),
        }
    }
    Ok(Ordering::Equal)
}

/// Derive a default POSIX account name from a person's display name:
/// lower-case first word, basic Latin accents folded, ASCII alphanumerics only.
pub fn derive_account_name(full_name: &str) -> String {
    let mut word = String::new();
    for ch in full_name.chars() {
        let folded = fold_latin_char(ch);
        if folded.is_ascii_alphanumeric() {
            word.push(folded.to_ascii_lowercase());
        } else if ch.is_whitespace() && !word.is_empty() {
            break;
        }
    }
    word.truncate(32);
    word
}

fn fold_latin_char(ch: char) -> char {
    match ch {
        'à' | 'á' | 'â' | 'ã' | 'ä' | 'å' | 'À' | 'Á' | 'Â' | 'Ã' | 'Ä' | 'Å' => 'a',
        'ç' | 'Ç' => 'c',
        'è' | 'é' | 'ê' | 'ë' | 'È' | 'É' | 'Ê' | 'Ë' => 'e',
        'ì' | 'í' | 'î' | 'ï' | 'Ì' | 'Í' | 'Î' | 'Ï' => 'i',
        'ñ' | 'Ñ' => 'n',
        'ò' | 'ó' | 'ô' | 'õ' | 'ö' | 'ø' | 'Ò' | 'Ó' | 'Ô' | 'Õ' | 'Ö' | 'Ø' => 'o',
        'ù' | 'ú' | 'û' | 'ü' | 'Ù' | 'Ú' | 'Û' | 'Ü' => 'u',
        'ý' | 'ÿ' | 'Ý' => 'y',
        other => other,
    }
}

/// Validate a POSIX account name (`^[a-z][a-z0-9_-]{0,31}$`), preventing
/// `/etc/passwd` delimiter injection and invalid characters.
pub fn valid_account_name(name: &str) -> bool {
    let bytes = name.as_bytes();
    if bytes.is_empty() || bytes.len() > 32 {
        return false;
    }
    if !bytes[0].is_ascii_lowercase() {
        return false;
    }
    bytes[1..]
        .iter()
        .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || *b == b'_' || *b == b'-')
}

/// Parsed `systemd-sysupdate` transfer definition.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SysupdateTransfer {
    /// Source `MatchPattern` value.
    pub source_pattern: String,
    /// Target `Type` (`regular-file` or `partition`).
    pub target_type: String,
    /// Optional `MatchPartitionType` when targeting GPT partitions.
    pub partition_type: Option<String>,
    /// Maximum A/B instances retained (`InstancesMax`).
    pub instances_max: u32,
}

/// Parse and validate a `systemd-sysupdate` `.transfer` INI definition.
pub fn parse_sysupdate_transfer(input: &str) -> Result<SysupdateTransfer, String> {
    let mut section = "";
    let mut source_pattern = None;
    let mut target_type = None;
    let mut partition_type = None;
    let mut instances_max = None;

    for raw in input.lines() {
        let line = raw.trim();
        if line.is_empty() || line.starts_with('#') || line.starts_with(';') {
            continue;
        }
        if line.starts_with('[') && line.ends_with(']') {
            section = &line[1..line.len() - 1];
            continue;
        }
        let Some((key, val)) = line.split_once('=') else {
            return Err(format!("malformed transfer line: {line}"));
        };
        let key = key.trim();
        let val = val.trim();
        match (section, key) {
            ("Source", "MatchPattern") => source_pattern = Some(val.to_string()),
            ("Target", "Type") => target_type = Some(val.to_string()),
            ("Target", "MatchPartitionType") => partition_type = Some(val.to_string()),
            ("Target", "InstancesMax") => {
                let parsed = val
                    .parse::<u32>()
                    .map_err(|_| format!("invalid InstancesMax: {val}"))?;
                instances_max = Some(parsed);
            }
            _ => {}
        }
    }

    let source_pattern =
        source_pattern.ok_or_else(|| "missing [Source] MatchPattern".to_string())?;
    let target_type = target_type.ok_or_else(|| "missing [Target] Type".to_string())?;
    let instances_max = instances_max.ok_or_else(|| "missing [Target] InstancesMax".to_string())?;
    if instances_max < 2 {
        return Err("InstancesMax must be >= 2 for A/B rollback".to_string());
    }
    if target_type == "partition" && partition_type.is_none() {
        return Err("partition transfer requires MatchPartitionType".to_string());
    }

    Ok(SysupdateTransfer {
        source_pattern,
        target_type,
        partition_type,
        instances_max,
    })
}

/// Active A/B immutable `/usr` partition slot.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum BootSlot {
    /// Primary slot A.
    SlotA,
    /// Secondary slot B.
    SlotB,
}

impl BootSlot {
    /// Return the alternate idle slot.
    pub const fn other(self) -> Self {
        match self {
            Self::SlotA => Self::SlotB,
            Self::SlotB => Self::SlotA,
        }
    }
}

/// What `beonux-health.service` sees of a start.
///
/// These are the facts of `has_passed_trial` in beonux-decisions, which decides
/// on a real computer. Nobody has signed in yet, so the desktop is not one.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct BootHealth {
    /// Whether systemd said which services failed.
    pub failures_known: bool,
    /// Number of failed services (`0` required).
    pub failed_services: u32,
    /// Whether greetd, the sign-in screen, is running.
    pub login_running: bool,
    /// Whole seconds since the sign-in screen last started (`10` required).
    pub login_seconds: u32,
}

impl BootHealth {
    /// Return `true` only when every health invariant passes.
    pub const fn is_healthy(self) -> bool {
        self.failures_known
            && self.failed_services == 0
            && self.login_running
            && self.login_seconds >= 10
    }
}

/// Fail-safe A/B boot-counting state machine (mirrors `proofs/BeonuxProofs/Security.lean`).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct BootState {
    /// Currently booted slot.
    pub active: BootSlot,
    /// Last known-good blessed slot.
    pub blessed: BootSlot,
    /// Remaining boot attempts for an unblessed candidate slot.
    pub tries_left: u8,
}

impl BootState {
    /// Stage an atomic A/B update into the idle slot with `tries` boot attempts.
    pub const fn stage_update(self, tries: u8) -> Self {
        Self {
            active: self.blessed.other(),
            blessed: self.blessed,
            tries_left: tries,
        }
    }

    /// Apply `beonux-health.service` verification to the current boot state.
    ///
    /// - If healthy, the active slot is blessed and `tries_left` resets to `0`.
    /// - If unhealthy and `tries_left > 1`, decrements `tries_left` without blessing.
    /// - If unhealthy and `tries_left <= 1`, rolls back deterministically to `blessed`.
    pub const fn step_boot(self, health: BootHealth) -> Self {
        if health.is_healthy() {
            Self {
                active: self.active,
                blessed: self.active,
                tries_left: 0,
            }
        } else if self.tries_left > 1 {
            Self {
                active: self.active,
                blessed: self.blessed,
                tries_left: self.tries_left - 1,
            }
        } else {
            Self {
                active: self.blessed,
                blessed: self.blessed,
                tries_left: 0,
            }
        }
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

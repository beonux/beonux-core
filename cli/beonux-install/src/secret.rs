//! What opens the disk.

use std::fmt;

/// A passphrase or a recovery key. It never shows in a message or a log.
#[derive(Clone, PartialEq, Eq)]
pub struct Secret(String);

/// The fewest characters of a passphrase.
pub const LEAST: usize = 8;

impl Secret {
    /// Take the text as it is.
    #[must_use]
    pub fn new(text: &str) -> Self {
        Self(text.into())
    }

    /// The text itself, for the program that needs it.
    #[must_use]
    pub fn reveal(&self) -> &str {
        &self.0
    }

    /// Whether a person typed this recovery key: the case, the spaces and the
    /// dashes do not matter.
    #[must_use]
    pub fn is_typed(&self, text: &str) -> bool {
        let plain = |s: &str| {
            let letters = s.chars().filter(char::is_ascii_alphabetic);
            letters.map(|c| c.to_ascii_lowercase()).collect::<String>()
        };
        !plain(&self.0).is_empty() && plain(text) == plain(&self.0)
    }
}

impl fmt::Debug for Secret {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str("(hidden)")
    }
}

/// Whether this can be the passphrase of a disk.
///
/// The question at the start knows only the letters of a plain keyboard, so
/// one that a person could not type there is refused here.
///
/// # Errors
///
/// Why not, in words for a person.
pub fn check(first: &str, again: &str) -> Result<Secret, String> {
    if first.chars().count() < LEAST {
        return Err(format!("Use at least {LEAST} characters."));
    }
    // Three signs are missing or need two keys on some keyboards.
    if !first
        .bytes()
        .all(|b| (b' '..b'~').contains(&b) && !b"^`".contains(&b))
    {
        return Err(
            "Use letters without accents, digits, spaces and signs, but not ^, ` or ~.".into(),
        );
    }
    if first != again {
        return Err("The two are not the same.".into());
    }
    Ok(Secret::new(first))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_passphrase_can_be_typed_at_the_start() {
        assert_eq!(
            check("two words", "two words").unwrap().reveal(),
            "two words"
        );
        for (first, again) in [
            ("short", "short"),
            ("éléphant", "éléphant"),
            ("a sign^", "a sign^"),
            ("tab\tseparated", "tab\tseparated"),
            ("long enough", "Long enough"),
        ] {
            assert!(check(first, again).is_err(), "{first}");
        }
    }

    #[test]
    fn a_secret_does_not_show() {
        assert_eq!(format!("{:?}", Secret::new("two words")), "(hidden)");
    }

    #[test]
    fn a_recovery_key_is_compared_by_its_letters() {
        let key = Secret::new("vlhkbvtu-cdefghij");
        assert!(key.is_typed("VLHK BVTU cdef ghij\n"));
        assert!(!key.is_typed("vlhkbvtu"));
        assert!(!Secret::new("").is_typed(""));
    }
}

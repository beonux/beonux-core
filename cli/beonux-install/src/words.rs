//! The language: the one of the person who installs, and of the new system.

use beonux_settings_core::texts::Language;

const FRENCH: &str = include_str!("../languages/fr.txt");

/// The words for a value such as `fr_FR.UTF-8`.
#[must_use]
pub fn of(locale: &str) -> Language {
    Language::with(locale, FRENCH)
}

/// Some lines for the person, each in these words.
#[must_use]
pub fn said(words: &Language, text: &str) -> String {
    let lines = text.split('\n').map(|line| words.say(line));
    lines.collect::<Vec<_>>().join("\n")
}

/// The language that was chosen on the key, for the new system, in what
/// `/etc/locale.conf` says. Only the name of a language goes over, nothing
/// else that somebody may have written there.
#[must_use]
pub fn kept(file: &str) -> Option<String> {
    let lang = file.lines().find_map(|line| line.strip_prefix("LANG="))?;
    let lang = lang.trim_matches('"');
    let (name, code) = lang.split_once('.')?;
    let (tongue, land) = name.split_once('_')?;
    let all = |part: &str, is: fn(&u8) -> bool| {
        (2..=3).contains(&part.len()) && part.bytes().all(|b| is(&b))
    };
    let known = all(tongue, u8::is_ascii_lowercase)
        && all(land, u8::is_ascii_uppercase)
        && ["UTF-8", "utf8"].contains(&code);
    known.then(|| format!("LANG={lang}\n"))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_french_person_reads_french() {
        let french = of("fr_FR.UTF-8");
        for (english, wanted) in [
            ("Passphrase:", "Phrase secrète\u{a0}:"),
            (
                "  2  /dev/sda  64 GB  Fast",
                "  2  /dev/sda  64\u{a0}Go  Fast",
            ),
            ("  2  /dev/vda  42 GB", "  2  /dev/vda  42\u{a0}Go"),
            (
                "beonux-v3_0.0.1 is ready for /dev/vda (42 GB).",
                "beonux-v3_0.0.1 est prêt pour /dev/vda (42\u{a0}Go).",
            ),
            (
                "beonux-v3_0.0.1 is ready for /dev/sda (Fast 1.5, 64 GB).",
                "beonux-v3_0.0.1 est prêt pour /dev/sda (Fast 1.5, 64\u{a0}Go).",
            ),
            (
                "/dev/sda is in use now. Nothing was changed.",
                "/dev/sda est en cours d’utilisation. Rien n’a été modifié.",
            ),
            (
                "tee: no room\nThe disk is not ready. Please start the installation again.",
                "tee: no room\nLe disque n’est pas prêt. Veuillez recommencer l’installation.",
            ),
            (
                "This copy of Beonux is damaged. Write the USB key again. dd: error",
                "Cette copie de Beonux est endommagée. Réécrivez la clé USB. dd: error",
            ),
            ("\n  vlhkbvtu-cdefghij\n", "\n  vlhkbvtu-cdefghij\n"),
        ] {
            assert_eq!(said(&french, english), wanted);
            assert_eq!(said(&of("en_GB.UTF-8"), english), english);
        }
    }

    #[test]
    fn only_a_language_goes_to_the_disk() {
        let french = Some("LANG=fr_FR.UTF-8\n".to_owned());
        assert_eq!(kept("LC_TIME=C\nLANG=fr_FR.UTF-8\n"), french);
        assert_eq!(kept("LANG=\"fr_FR.UTF-8\"\n"), french);
        for other in [
            "",
            "LANG=C",
            "LANG=C.UTF-8",
            "LANG=fr_FR.ISO-8859-1",
            "LANG=fr_$(x).UTF-8",
            "LANG=french_FR.UTF-8",
        ] {
            assert_eq!(kept(other), None, "{other}");
        }
    }
}

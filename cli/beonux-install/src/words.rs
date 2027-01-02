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
    let lines = text.split('\n').map(|line| quoted(words, &words.say(line)));
    lines.collect::<Vec<_>>().join("\n")
}

/// The name of a disk stands in quotes, and each language has its own.
fn quoted(words: &Language, line: &str) -> String {
    let (mut done, mut rest) = (String::new(), line);
    while let Some((before, name, after)) = between(rest) {
        done = done + before + &words.say(&format!("“{name}”"));
        rest = after;
    }
    done + rest
}

fn between(line: &str) -> Option<(&str, &str, &str)> {
    let (before, name) = line.split_once('“')?;
    let (name, after) = name.split_once('”')?;
    Some((before, name, after))
}

/// A terminal cuts a long line in the middle of a word, so break it between
/// words. A width of 0 leaves the text whole.
#[must_use]
pub fn folded(text: &str, width: usize) -> String {
    let lines = text.split('\n').map(|line| fold(line, width));
    lines.collect::<Vec<_>>().join("\n")
}

fn fold(line: &str, width: usize) -> String {
    let long = |text: &str| width > 0 && text.chars().count() > width;
    let (mut done, mut now) = (String::new(), String::new());
    for piece in line.split_inclusive(' ') {
        if !now.trim().is_empty() && long(&format!("{now}{}", piece.trim_end())) {
            done += now.trim_end();
            done.push('\n');
            now.clear();
        }
        now += piece;
    }
    done + &now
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
                "  1  /dev/sda  64 GB  Fast · USB · “Photos”",
                "  1  /dev/sda  64\u{a0}Go  Fast · USB · «\u{a0}Photos\u{a0}»",
            ),
            (
                "Everything on /dev/sda (Fast · “Été” · “My work”, 64 GB) will be erased.",
                "Tout le contenu de /dev/sda (Fast · «\u{a0}Été\u{a0}» · «\u{a0}My work\u{a0}», 64\u{a0}Go) sera effacé.",
            ),
            ("  one “ alone", "  one “ alone"),
            (
                "Everything on /dev/sda (Fast · SN 1, 64 GB) will be erased.",
                "Tout le contenu de /dev/sda (Fast · SN 1, 64\u{a0}Go) sera effacé.",
            ),
            (
                "Everything on /dev/vda (42 GB) will be erased.",
                "Tout le contenu de /dev/vda (42\u{a0}Go) sera effacé.",
            ),
            (
                "/dev/sda is in use now. Nothing was changed.",
                "/dev/sda est en cours d’utilisation. Rien n’a été modifié.",
            ),
            (
                "/dev/vda has the same disk identifier as a disk in use. Nothing was changed.",
                "/dev/vda porte le même identifiant qu’un disque en cours d’utilisation. Rien n’a été modifié.",
            ),
            (
                "tee: no room\nThe disk is not ready. Please start the installation again.",
                "tee: no room\nLe disque n’est pas prêt. Veuillez recommencer l’installation.",
            ),
            (
                "This copy of Beonux is damaged. Write the USB stick again. dd: error",
                "Cette copie de Beonux est endommagée. Réécrivez la clé USB. dd: error",
            ),
            ("\n  vlhkbvtu-cdefghij\n", "\n  vlhkbvtu-cdefghij\n"),
        ] {
            assert_eq!(said(&french, english), wanted);
            assert_eq!(said(&of("en_GB.UTF-8"), english), english);
        }
    }

    #[test]
    fn every_reason_is_french_to_its_end() {
        let french = of("fr_FR.UTF-8");
        for part in include_str!("install.rs").split('"').skip(1).step_by(2) {
            if part.ends_with('.') && part.contains(' ') && !part.contains('{') {
                for sentence in said(&french, part).split(". ") {
                    assert!(!part.contains(sentence), "{sentence}");
                }
            }
        }
    }

    #[test]
    fn a_line_breaks_between_words() {
        assert_eq!(folded("one two three", 7), "one two\nthree");
        assert_eq!(folded("one two three", 0), "one two three");
        assert_eq!(folded("  1  /dev/sda", 20), "  1  /dev/sda");
        assert_eq!(folded("sera effacé.\nà nous", 12), "sera effacé.\nà nous");
        assert_eq!(folded("sera effacé.", 11), "sera\neffacé.");
        assert_eq!(folded("  incomprehensible", 5), "  incomprehensible");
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

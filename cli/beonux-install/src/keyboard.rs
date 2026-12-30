//! The keyboard that a person types the passphrase with, now and at every start.

/// The type of the partition that the computer starts from.
const START: &str = "C12A7328-F81F-11D2-BA4B-00A0C93EC93B";
/// Where the start finds the layout: `systemd-boot` hands this file to the
/// first programs, before the disk is open.
pub const FILE: &str = "loader/credentials/beonux-keyboard.cred";
/// The keyboards on which every sign that a passphrase may have is one key,
/// with Shift or the right Alt. Measured with libxkbcommon.
const LATIN: &str = "al at ba be br bw ca cd ch cm cn cz de dk dz ee epo es fi fo fr gb gh hr hu \
                     id ie is it jp ke kr latam lt lv md me ml mm mt ng nl no nz ph pl pt ro se si \
                     sk sn tg tm tr tw us za au";
/// The keyboards with other letters on their first level.
const OTHER: &str =
    "af am ara az bd bg brai bt by eg et ge gn gr il in iq ir kg kh kz la lk ma mk mn \
                     mv my np pk rs ru sy th tj tz ua uz vn";

/// What is written about a keyboard.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Keyboard {
    /// Its short name.
    pub name: String,
    /// For the question of the passphrase, at every start.
    pub start: String,
    /// For the sign-in screen and the desktop.
    pub desktop: String,
}

/// The keyboard with this short name, if there is one.
///
/// A passphrase has plain letters only, so a keyboard with others is used as
/// a US one at the start, as its keys are marked too. The desktop gets both,
/// and the left Alt with Shift changes between them.
#[must_use]
pub fn named(name: &str) -> Option<Keyboard> {
    let is_in = |all: &str| all.split_whitespace().any(|known| known == name);
    let line = |layout: &str| format!("XKBLAYOUT={layout}\n");
    if is_in(LATIN) {
        return Some(Keyboard {
            name: name.into(),
            start: line(name),
            desktop: line(name),
        });
    }
    is_in(OTHER).then(|| Keyboard {
        name: name.into(),
        start: line("us"),
        desktop: line(&format!("us,{name}")) + "XKBOPTIONS=grp:alt_shift_toggle\n",
    })
}

/// The partition that the computer starts from, in what `sfdisk --dump` says
/// of the disk at `disk`.
///
/// # Errors
///
/// When there is none, or more than one.
pub fn partition(table: &str, disk: &str) -> Result<String, String> {
    crate::disk::part(table, disk, "type", START)
        .ok_or_else(|| format!("The system on {disk} has no single partition to start from."))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_keyboard_with_other_letters_has_two_layouts() {
        for name in ["de", "us"] {
            let found = named(name).unwrap();
            assert_eq!(found.start, format!("XKBLAYOUT={name}\n"));
            assert_eq!(found.desktop, found.start);
        }
        let russian = named("ru").unwrap();
        assert_eq!(russian.start, "XKBLAYOUT=us\n");
        assert!(russian
            .desktop
            .starts_with("XKBLAYOUT=us,ru\nXKBOPTIONS=grp:"));
        for name in ["", "german", "DE", "de fr", "de\nX=1"] {
            assert_eq!(named(name), None, "{name:?}");
        }
    }

    #[test]
    fn no_keyboard_is_in_both_lists() {
        let other: Vec<_> = OTHER.split_whitespace().collect();
        assert!(!LATIN.split_whitespace().any(|name| other.contains(&name)));
    }
}

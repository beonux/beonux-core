//! What the command line asks for.

/// The options of one run.
#[derive(Debug, Clone, PartialEq, Eq, Default)]
pub struct Options {
    /// The disk to erase, such as `/dev/nvme0n1`. Asked for when not given.
    pub disk: Option<String>,
    /// The keyboard, such as `gb`. Asked for when not given.
    pub keyboard: Option<String>,
    /// Check everything and write nothing.
    pub dry_run: bool,
    /// Write the disk, as the program asks itself to in a unit of its own. It
    /// is not for a person, so the text below does not name it.
    pub write: bool,
    /// Only say how the program is used.
    pub help: bool,
}

/// How the program is used.
pub const USAGE: &str = "\
Usage: beonux-install [--disk DEVICE] [--keyboard NAME] [--dry-run]

Puts the Beonux that is running, as from a USB stick, on a disk and encrypts it.
Everything on that disk is erased.

  --disk DEVICE       the disk to use, such as /dev/nvme0n1
  --keyboard NAME     the keyboard you type with, such as us, gb, fr or de
  --dry-run           check everything and write nothing
  --help              show this text
";

/// Read the options.
///
/// # Errors
///
/// An option that does not exist, or one that lacks its value.
pub fn parse<I: IntoIterator<Item = String>>(args: I) -> Result<Options, String> {
    let mut found = Options::default();
    let mut args = args.into_iter();
    while let Some(name) = args.next() {
        let mut value = || args.next().ok_or_else(|| format!("{name} needs a value."));
        match name.as_str() {
            "--disk" => found.disk = Some(value()?),
            "--keyboard" => found.keyboard = Some(value()?),
            "--dry-run" => found.dry_run = true,
            "--write" => found.write = true,
            "--help" | "-h" => found.help = true,
            _ => return Err(format!("There is no option {name}.")),
        }
    }
    Ok(found)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn read(line: &str) -> Result<Options, String> {
        parse(line.split_whitespace().map(String::from))
    }

    #[test]
    fn each_option_is_read() {
        let found = read("--disk /dev/sda --keyboard gb --dry-run --help");
        let wanted = Options {
            disk: Some("/dev/sda".into()),
            keyboard: Some("gb".into()),
            dry_run: true,
            write: false,
            help: true,
        };
        assert_eq!(found, Ok(wanted));
        assert_eq!(read("").unwrap().disk, None);
        assert!(read("-h").unwrap().help);
        assert!(read("--write").unwrap().write && !USAGE.contains("--write"));
    }

    #[test]
    fn nothing_turns_the_protection_off() {
        for option in ["--unencrypted", "--allow-unsigned", "--force"] {
            assert_eq!(read(option), Err(format!("There is no option {option}.")));
            assert!(!USAGE.contains(option));
        }
        for option in ["--disk", "--keyboard"] {
            assert_eq!(read(option), Err(format!("{option} needs a value.")));
        }
    }
}

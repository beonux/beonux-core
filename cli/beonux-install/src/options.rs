//! What the command line asks for.

/// The options of one run.
#[derive(Debug, Clone, PartialEq, Eq, Default)]
pub struct Options {
    /// The disk to erase, such as `/dev/nvme0n1`. Asked for when not given.
    pub disk: Option<String>,
    /// The keyboard, such as `gb`. Asked for when not given.
    pub keyboard: Option<String>,
    /// The folder with the image, its list of checksums and the signature.
    pub images: String,
    /// The release key that the signature must come from.
    pub key: String,
    /// Which build of the image: `beonux-v3` runs on every supported processor.
    pub profile: String,
    /// Check everything and write nothing.
    pub dry_run: bool,
    /// Only say how the program is used.
    pub help: bool,
}

/// How the program is used.
pub const USAGE: &str = "\
Usage: beonux-install [--disk DEVICE] [--keyboard NAME] [--image-dir FOLDER] [--dry-run]

Puts Beonux on a disk and encrypts it. Everything on that disk is erased.

  --disk DEVICE       the disk to use, such as /dev/nvme0n1
  --keyboard NAME     the keyboard you type with, such as us, gb, fr or de
  --image-dir FOLDER  the folder with the image and its signed checksums
  --pubkey FILE       the release key that must have signed them
  --profile NAME      beonux-v3 (every supported computer) or beonux-znver4
  --dry-run           check everything and write nothing
  --help              show this text
";

/// Read the options.
///
/// # Errors
///
/// An option that does not exist, or one that lacks its value.
pub fn parse<I: IntoIterator<Item = String>>(args: I) -> Result<Options, String> {
    let mut found = Options {
        images: "/usr/share/beonux/offline-images".into(),
        key: "/usr/share/beonux/keys/beonux-release.pub".into(),
        profile: "beonux-v3".into(),
        ..Options::default()
    };
    let mut args = args.into_iter();
    while let Some(name) = args.next() {
        let mut value = || args.next().ok_or_else(|| format!("{name} needs a value."));
        match name.as_str() {
            "--disk" => found.disk = Some(value()?),
            "--keyboard" => found.keyboard = Some(value()?),
            "--image-dir" => found.images = value()?,
            "--pubkey" => found.key = value()?,
            "--profile" => found.profile = value()?,
            "--dry-run" => found.dry_run = true,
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
        let found = read(
            "--disk /dev/sda --keyboard gb --image-dir /i --pubkey /k --profile beonux-znver4 --dry-run --help",
        );
        let wanted = Options {
            disk: Some("/dev/sda".into()),
            keyboard: Some("gb".into()),
            images: "/i".into(),
            key: "/k".into(),
            profile: "beonux-znver4".into(),
            dry_run: true,
            help: true,
        };
        assert_eq!(found, Ok(wanted));
        assert_eq!(read("").unwrap().disk, None);
        assert!(read("-h").unwrap().help);
    }

    #[test]
    fn nothing_turns_the_protection_off() {
        for option in ["--unencrypted", "--allow-unsigned", "--force"] {
            assert_eq!(read(option), Err(format!("There is no option {option}.")));
            assert!(!USAGE.contains(option));
        }
        for option in [
            "--disk",
            "--keyboard",
            "--image-dir",
            "--pubkey",
            "--profile",
        ] {
            assert_eq!(read(option), Err(format!("{option} needs a value.")));
        }
    }
}

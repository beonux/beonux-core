//! The programs that change the disk, in their order.

use crate::keyboard;
use crate::secret::Secret;

/// The folder for this work. `/run` is in memory: nothing of it stays.
pub const WORK: &str = "/run/beonux-install";
/// The name of the opened partition while its files go in.
const OPEN: &str = "beonux-install";

/// One program to run.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Call {
    /// The program and its arguments.
    pub words: Vec<String>,
    /// What it reads.
    pub input: Option<Secret>,
}

/// A call of `line`, split at its spaces.
#[must_use]
pub fn call(line: &str) -> Call {
    Call {
        words: line.split_whitespace().map(String::from).collect(),
        input: None,
    }
}

impl Call {
    /// The same call, which reads `text`.
    #[must_use]
    pub fn reads(mut self, text: &Secret) -> Self {
        self.input = Some(text.clone());
        self
    }
}

/// Give partition `number` the rest of the disk, which the image left free.
#[must_use]
pub fn grow(disk: &str, number: u32) -> Vec<Call> {
    vec![
        call(&format!("sfdisk --quiet --relocate gpt-bak-std {disk}")),
        call(&format!(
            "sfdisk --quiet --no-reread --partno {number} {disk}"
        ))
        .reads(&Secret::new(", +\n")),
        call(&format!("partx --update {disk}")),
        call("udevadm settle"),
    ]
}

/// Write the keyboard `layout` to the partition `start`, for the question of
/// the passphrase.
#[must_use]
pub fn keyboard(start: &str, layout: &str) -> Vec<Call> {
    let (at, file) = (format!("{WORK}/start"), keyboard::FILE);
    let folder = file.rsplit_once('/').map_or("", |(folder, _)| folder);
    vec![
        call(&format!("mkdir --parents {at}")),
        call(&format!("mount {start} {at}")),
        call(&format!("mkdir --parents {at}/{folder}")),
        call(&format!("tee {at}/{file}")).reads(&Secret::new(layout)),
        call(&format!("umount {at}")),
    ]
}

/// Take the files of `root` aside, encrypt it, and put them back.
///
/// The partition keeps its type and its number, so the system finds it by
/// itself and asks for the passphrase. The desktop's keyboard `layout` goes in
/// with the files.
#[must_use]
pub fn encrypt(root: &str, pass: &Secret, layout: &str) -> Vec<Call> {
    let (from, to, files) = (
        format!("{WORK}/from"),
        format!("{WORK}/to"),
        format!("{WORK}/files.tar"),
    );
    let all = "--acls --xattrs --xattrs-include=* --numeric-owner";
    let mapped = format!("/dev/mapper/{OPEN}");
    vec![
        call(&format!("mkdir --parents {from} {to}")),
        call(&format!("mount --options ro {root} {from}")),
        call(&format!(
            "tar {all} --directory {from} --create --file {files} ."
        )),
        call(&format!("umount {from}")),
        call(&format!("wipefs --quiet --all {root}")),
        call(&format!(
            "cryptsetup luksFormat --batch-mode --type luks2 --key-file - {root}"
        ))
        .reads(pass),
        call(&format!(
            "cryptsetup open --allow-discards --persistent --key-file - {root} {OPEN}"
        ))
        .reads(pass),
        call(&format!("mkfs.btrfs --quiet {mapped}")),
        call(&format!("mount {mapped} {to}")),
        call(&format!(
            "tar {all} --directory {to} --extract --file {files}"
        )),
        call(&format!("tee {to}/etc/vconsole.conf")).reads(&Secret::new(layout)),
        call(&format!("umount {to}")),
        call(&format!("cryptsetup close {OPEN}")),
        call(&format!("rm --recursive {WORK}")),
    ]
}

/// Make the recovery key of `root` and print it.
#[must_use]
pub fn recovery(root: &str, pass: &Secret) -> Call {
    call(&format!(
        "systemd-cryptenroll --unlock-key-file=/dev/stdin --recovery-key {root}"
    ))
    .reads(pass)
}

/// Leave nothing open or in memory after a step failed. Each may fail too.
#[must_use]
pub fn tidy() -> Vec<Call> {
    vec![
        call(&format!("umount --quiet {WORK}/start")),
        call(&format!("umount --quiet {WORK}/from")),
        call(&format!("umount --quiet {WORK}/to")),
        call(&format!("cryptsetup close {OPEN}")),
        clear(),
    ]
}

/// Forget the folder for this work.
#[must_use]
pub fn clear() -> Call {
    call(&format!("rm --recursive --force --one-file-system {WORK}"))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_files_leave_before_the_partition_is_erased_and_return_after() {
        let steps = encrypt("/dev/sda8", &Secret::new("two words"), "");
        let at = |start: &str| {
            let is = |c: &Call| c.words.join(" ").starts_with(start);
            steps.iter().position(is).expect("a step")
        };
        let order = [
            at("mount --options ro /dev/sda8"),
            at("tar --acls --xattrs --xattrs-include=* --numeric-owner --directory /run/beonux-install/from --create"),
            at("wipefs --quiet --all /dev/sda8"),
            at("cryptsetup luksFormat --batch-mode --type luks2"),
            at("cryptsetup open"),
            at("mkfs.btrfs --quiet /dev/mapper/beonux-install"),
            at("tar --acls --xattrs --xattrs-include=* --numeric-owner --directory /run/beonux-install/to --extract"),
            at("tee /run/beonux-install/to/etc/vconsole.conf"),
            at("cryptsetup close"),
        ];
        assert!(order.is_sorted(), "{order:?}");
    }

    #[test]
    fn no_secret_is_an_argument_or_shows() {
        let pass = Secret::new("two-words");
        let mut steps = encrypt("/dev/sda8", &pass, "");
        steps.push(recovery("/dev/sda8", &pass));
        steps.extend(grow("/dev/sda", 8));
        steps.extend(tidy());
        assert!(!format!("{steps:?}").contains("two-words"));
        assert_eq!(
            steps
                .iter()
                .filter(|c| c.input == Some(pass.clone()))
                .count(),
            3
        );
    }
}

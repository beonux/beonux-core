//! The programs that change the disk, in their order.

use crate::secret::Secret;
use crate::source::Source;
use crate::{disk, keyboard};

/// The folder for this work. `/run` is in memory: nothing of it stays.
pub const WORK: &str = "/run/beonux-install";
/// How a disk with Beonux is divided.
const LAYOUT: &str = "/usr/share/beonux/install";
/// The files of a new system outside of `/usr`, as the image was built.
pub const FILES: &str = "/usr/share/beonux/install/files.tar.zst";
/// The unit that writes the disk.
const UNIT: &str = "beonux-writing";
/// Says until the next start that Beonux is on the disk. The window reads it.
const DONE: &str = "/run/beonux-installed";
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

/// Write the disk in a unit of the system. Nothing that happens to the window
/// reaches it: a person can close it or sign out, and the terminal can fail.
/// The computer stays awake for it, also with its lid closed.
/// `asked` has the passphrase, so it is read and never an argument.
#[must_use]
pub fn write(asked: &Secret) -> Call {
    call(&format!(
        "systemd-run --quiet --collect --pipe --wait --unit={UNIT} \
         systemd-inhibit --what=sleep:handle-lid-switch --who=Beonux --why=Installing \
         beonux-install --write"
    ))
    .reads(asked)
}

/// Ends well while that unit is at work.
#[must_use]
pub fn writes_now() -> Call {
    call(&format!("systemctl is-active --quiet {UNIT}"))
}

/// Say that Beonux is on the disk and its recovery key on no paper, or forget it.
#[must_use]
pub fn mark(done: bool) -> Call {
    let how = if done { "touch" } else { "rm --force" };
    call(&format!("{how} {DONE}"))
}

/// Let programs write to the start files of the key, or not. systemd takes
/// them away when nobody has looked at them for two minutes, and a look brings
/// them back.
#[must_use]
pub fn writable(system: &Source, yes: bool) -> [Call; 2] {
    let (at, how) = (&system.start, if yes { "rw" } else { "ro" });
    [
        call(&format!("ls {at}/EFI")),
        call(&format!("mount --options remount,{how} {at}")),
    ]
}

/// Lay the letters of the running system as `layout` says. The desktop reads
/// this file as soon as it changes. Without it a person would type the
/// passphrase on other keys than the start screen reads.
#[must_use]
pub fn type_with(layout: &str) -> Call {
    call("tee /etc/vconsole.conf").reads(&Secret::new(layout))
}

/// Divide `disk` as the image is divided, and copy the running system to it.
///
/// `systemd-repart` finds the system, its hashes, the signature and the start
/// files by itself. The part for files gets a number of its own for every
/// disk; without the seed it would come from the key.
#[must_use]
pub fn divide(disk: &str) -> Call {
    call(&format!(
        "systemd-repart --dry-run=no --empty=force --seed=random --definitions={LAYOUT} {disk}"
    ))
}

/// Look at the parts of `disk` again. The kernel refuses it while anything
/// holds one of them, also what `lsblk` tells of another disk only, such as
/// files that lie on two disks. It writes nothing.
#[must_use]
pub fn look(disk: &str) -> [Call; 2] {
    [
        call(&format!("blockdev --rereadpt {disk}")),
        call("udevadm settle"),
    ]
}

/// Give the start partition a `fresh` number, for it was copied with that of
/// the key. A computer with the key and the disk must tell them apart.
#[must_use]
pub fn number(disk: &str, fresh: &str) -> [Call; 2] {
    let fresh = fresh.trim();
    [
        call(&format!("sfdisk --quiet --part-uuid {disk} 1 {fresh}")),
        call("udevadm settle"),
    ]
}

/// Read the whole running system once. The kernel compares every block with
/// its hash and gives an error for a wrong one.
#[must_use]
pub fn read_all() -> Call {
    call("dd if=/dev/mapper/usr of=/dev/null bs=4M status=none")
}

/// Compare the system on the disk with the hash that was signed.
#[must_use]
pub fn compare(system: &Source, table: &str, disk: &str) -> Option<Call> {
    let part = |uuid: &str| disk::part(table, disk, "uuid", uuid);
    let (data, hashes) = system.parts();
    let (data, hashes) = part(&data).zip(part(&hashes))?;
    let root = &system.hash;
    Some(call(&format!("veritysetup verify {data} {hashes} {root}")))
}

/// Leave on the partition `start` only what this disk starts from, and add
/// the keyboard `layout` for the question of the passphrase.
#[must_use]
pub fn start(start: &str, system: &Source, layout: &str) -> Vec<Call> {
    let (at, file) = (format!("{WORK}/start"), keyboard::FILE);
    let folder = file.rsplit_once('/').map_or("", |(folder, _)| folder);
    let (name, from) = (&system.name, &system.start);
    vec![
        call(&format!("mkdir --parents {at}")),
        call(&format!("mount {start} {at}")),
        // Another version on the key has no system on this disk.
        call(&format!(
            "find {at}/EFI/Linux -iname *.efi ! -name {name}.efi ! -name {name}+*.efi -delete"
        )),
        // What somebody put beside the system of the key stays on the key: it
        // would be given to the system of this disk at every start.
        call(&format!("find {at}/EFI/Linux -ipath *.extra.d* -delete")),
        call(&format!(
            "rm --recursive --force {at}/loader/credentials {at}/loader/addons {at}/loader/entries {at}/EFI/systemd/drivers"
        )),
        // Every computer makes its own.
        call(&format!(
            "rm --force {at}/loader/random-seed {at}/loader/boot-secret-mixin"
        )),
        call(&format!("mkdir --parents {at}/{folder}")),
        call(&format!("tee {at}/{file}")).reads(&Secret::new(layout)),
        // Puts the disk first in the list of the firmware. A new disk can
        // come last there, after every start over the network. A firmware that
        // keeps no list looks for the start file by itself, so that is no
        // reason to fail.
        call(&format!(
            "bootctl install --graceful --esp-path={at} --random-seed=no --make-entry-directory=no"
        )),
        // That step also put its own copy of the start menu there, which nobody
        // signed. The one on the key is what this computer started from.
        call(&format!(
            "cp --recursive {from}/EFI/BOOT {from}/EFI/systemd {at}/EFI"
        )),
        call(&format!("umount {at}")),
    ]
}

/// Encrypt the partition `root` and put the files of a new system in it.
///
/// The partition keeps its type and its number, so the system finds it by
/// itself and asks for the passphrase. The desktop's keyboard `layout` and the
/// language in `locale`, if one was chosen, go in with the files.
#[must_use]
pub fn encrypt(root: &str, pass: &Secret, layout: &str, locale: Option<&str>) -> Vec<Call> {
    let to = format!("{WORK}/to");
    let mapped = format!("/dev/mapper/{OPEN}");
    let put = |file: &str, text| call(&format!("tee {to}/etc/{file}")).reads(&Secret::new(text));
    let mut steps = vec![
        call(&format!("mkdir --parents {to}")),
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
            "tar --acls --xattrs --xattrs-include=* --numeric-owner --directory {to} --extract --file {FILES}"
        )),
        put("vconsole.conf", layout),
    ];
    steps.extend(locale.map(|text| put("locale.conf", text)));
    steps.extend([
        call(&format!("umount {to}")),
        call(&format!("cryptsetup close {OPEN}")),
        call(&format!("rm --recursive {WORK}")),
    ]);
    steps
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

    fn system() -> Source {
        Source {
            hash: "0123456789abcdef0123456789abcdeffedcba9876543210fedcba9876543210".into(),
            start: "/efi".into(),
            name: "beonux-v3_0.0.1".into(),
        }
    }

    #[test]
    fn the_partition_is_encrypted_before_a_file_goes_in() {
        let steps = encrypt(
            "/dev/sda8",
            &Secret::new("two words"),
            "",
            Some("LANG=fr_FR.UTF-8\n"),
        );
        let at = |start: &str| {
            let is = |c: &Call| c.words.join(" ").starts_with(start);
            steps.iter().position(is).expect("a step")
        };
        let order = [
            at("cryptsetup luksFormat --batch-mode --type luks2"),
            at("cryptsetup open"),
            at("mkfs.btrfs --quiet /dev/mapper/beonux-install"),
            at("tar --acls --xattrs --xattrs-include=* --numeric-owner --directory /run/beonux-install/to --extract"),
            at("tee /run/beonux-install/to/etc/vconsole.conf"),
            at("tee /run/beonux-install/to/etc/locale.conf"),
            at("cryptsetup close"),
        ];
        assert!(order.is_sorted(), "{order:?}");
    }

    #[test]
    fn the_computer_stays_awake_while_it_writes() {
        let line = write(&Secret::new("asked")).words.join(" ");
        let (unit, work) = line.split_once(" systemd-inhibit ").expect("no sleep");
        assert!(unit.starts_with("systemd-run "), "{line}");
        assert!(
            work.starts_with("--what=sleep:handle-lid-switch "),
            "{line}"
        );
        assert!(work.ends_with(" beonux-install --write"), "{line}");
    }

    #[test]
    fn the_copy_is_compared_with_the_signed_hash() {
        let table = "/dev/sda2 : start= 1, uuid=FEDCBA98-7654-3210-FEDC-BA9876543210\n\
                     /dev/sda4 : start= 9, uuid=01234567-89AB-CDEF-0123-456789ABCDEF\n";
        let step = compare(&system(), table, "/dev/sda").unwrap();
        let hash = system().hash;
        assert_eq!(
            step.words.join(" "),
            format!("veritysetup verify /dev/sda4 /dev/sda2 {hash}")
        );
        assert_eq!(compare(&system(), &table[..60], "/dev/sda"), None);
    }

    #[test]
    fn only_the_running_version_can_start() {
        let steps = start("/dev/sda1", &system(), "XKBLAYOUT=de\n");
        let find = steps.iter().find(|c| c.words[0] == "find").unwrap();
        assert_eq!(find.words[1], "/run/beonux-install/start/EFI/Linux");
        assert_eq!(find.words[6], "beonux-v3_0.0.1.efi");
        assert_eq!(find.words[9], "beonux-v3_0.0.1+*.efi");
    }

    #[test]
    fn the_signed_start_menu_stays_when_the_firmware_is_told_of_the_disk() {
        let steps = start("/dev/sda1", &system(), "");
        let menu = steps[steps.len() - 2].words.join(" ");
        assert_eq!(
            menu,
            "cp --recursive /efi/EFI/BOOT /efi/EFI/systemd /run/beonux-install/start/EFI"
        );
        let list = steps[steps.len() - 3].words.join(" ");
        assert!(
            list.starts_with("bootctl install --graceful --esp-path=/run/beonux-install/start ")
        );
        assert!(
            list.contains(" --random-seed=no"),
            "every computer makes its own"
        );
        assert_eq!(steps[steps.len() - 1].words[0], "umount");
    }

    #[test]
    fn no_secret_is_an_argument_or_shows() {
        let pass = Secret::new("two-words");
        let mut steps = encrypt("/dev/sda8", &pass, "", None);
        steps.push(recovery("/dev/sda8", &pass));
        steps.push(divide("/dev/sda"));
        steps.extend(number("/dev/sda", "1-2\n"));
        steps.extend(tidy());
        assert!(!format!("{steps:?}").contains("two-words"));
        let told = steps.iter().filter(|c| c.input == Some(pass.clone()));
        assert_eq!(told.count(), 3);
    }
}

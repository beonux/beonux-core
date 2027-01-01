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

/// Lay the letters of the running system as `layout` says. The desktop reads
/// this file as soon as it changes. Without it a person would type the
/// passphrase on other keys than the start screen reads.
#[must_use]
pub fn type_with(layout: &str) -> Call {
    call("tee /etc/vconsole.conf").reads(&Secret::new(layout))
}

/// Divide `disk` as the image is divided, and copy the running system to it.
///
/// `systemd-repart` finds the system, its hashes and the signature by itself.
/// The parts for the start and for files get numbers of their own for every
/// disk; without the seed they would come from the key.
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

/// Copy the start files of the key to the partition `start`, leave there only
/// what this disk starts from (see [`only`]), and add the keyboard `layout` for the question
/// of the passphrase.
#[must_use]
pub fn start(start: &str, system: &Source, layout: &str) -> Vec<Call> {
    let (at, file) = (format!("{WORK}/start"), keyboard::FILE);
    let folder = file.rsplit_once('/').map_or("", |(folder, _)| folder);
    let (name, from) = (&system.name, &system.start);
    vec![
        call(&format!("mkdir --parents {at}")),
        call(&format!("mount {start} {at}")),
        // systemd takes the start files of the key away when nobody has looked
        // at them for two minutes, and a look brings them back.
        call(&format!("ls {from}/EFI")),
        call(&format!("cp --recursive --no-target-directory {from} {at}")),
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
        only(&at, name),
        call(&format!("umount {at}")),
    ]
}

/// Take away every file below `at` that is not one of ours by its name.
///
/// What somebody put on the key beside the system stays on the key: this disk
/// would load it at every start. Another version on the key has no system on
/// this disk, and every computer makes its own random seed. So this names what
/// may stay, and comes after the last copy. `name` is the start file, which
/// can carry the count of its tries.
fn only(at: &str, name: &str) -> Call {
    let name = name.replace('.', r"\.");
    let ours = [
        r"EFI/BOOT/BOOT(X64|IA32|AA64)\.EFI".to_owned(),
        r"EFI/systemd/systemd-boot(x64|ia32|aa64)\.efi".to_owned(),
        format!(r"EFI/Linux/{name}(\+[0-9]+(-[0-9]+)?)?\.efi"),
        r"loader/(loader\.conf|entries\.srel)".to_owned(),
        keyboard::FILE.replace('.', r"\."),
        // What the Wi-Fi of a Mac needs, which its person fetched.
        "beonux/mac-files/[^/]+".to_owned(),
    ]
    .join("|");
    call(&format!(
        "find {at} -regextype posix-extended ! -type d ! -iregex {at}/({ours}) -delete"
    ))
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
    fn a_file_that_is_not_ours_by_name_never_stays_on_the_disk() {
        let ours = [
            "EFI/BOOT/BOOTX64.EFI",
            "EFI/BOOT/BOOTIA32.EFI",
            "EFI/systemd/systemd-bootx64.efi",
            "EFI/Linux/beonux-v3_0.0.1.efi",
            "EFI/Linux/beonux-v3_0.0.1+3-0.efi",
            "loader/loader.conf",
            "loader/entries.srel",
            "loader/credentials/beonux-keyboard.cred",
            "beonux/mac-files/brcmfmac4355c1-pcie.apple,borneo.bin",
        ];
        let others = [
            "EFI/systemd/drivers/evilx64.efi",
            "EFI/BOOT/evil.efi",
            "EFI/BOOT/BOOTX64.EFI.d/evil.efi",
            "EFI/other/evil.efi",
            "evil.txt",
            "loader/addons/evil.addon.efi",
            "loader/credentials/other.cred",
            "loader/entries/other.conf",
            "loader/random-seed",
            "loader/boot-secret-mixin",
            "EFI/Linux/evil.efi",
            "EFI/Linux/beonux-v3_0.0.2.efi",
            "EFI/Linux/beonux-v3_0x0.1.efi",
            "EFI/Linux/beonux-v3_0.0.1+3/evil.efi",
            "EFI/Linux/beonux-v3_0.0.1.efi.extra.d/evil.addon.efi",
            "beonux/mac-files/more/evil.bin",
        ];
        let at = std::env::temp_dir().join(format!("beonux-only-{}", std::process::id()));
        for file in ours.iter().chain(&others) {
            let file = at.join(file);
            std::fs::create_dir_all(file.parent().unwrap()).unwrap();
            std::fs::write(file, "x").unwrap();
        }
        let step = only(at.to_str().unwrap(), "beonux-v3_0.0.1");
        let done = std::process::Command::new(&step.words[0])
            .args(&step.words[1..])
            .status()
            .unwrap();
        let there = |file: &&&str| at.join(file).exists();
        let (kept, left) = (
            ours.iter().filter(there).count(),
            others.iter().filter(there).collect::<Vec<_>>(),
        );
        std::fs::remove_dir_all(&at).unwrap();
        assert!(done.success());
        assert_eq!((kept, left), (ours.len(), vec![]));
    }

    #[test]
    fn the_last_step_before_the_disk_is_closed_keeps_only_our_files() {
        let steps = start("/dev/sda1", &system(), "XKBLAYOUT=de\n");
        let last = &steps[steps.len() - 2];
        assert_eq!(last, &only("/run/beonux-install/start", "beonux-v3_0.0.1"));
    }

    #[test]
    fn the_signed_start_menu_stays_when_the_firmware_is_told_of_the_disk() {
        let steps = start("/dev/sda1", &system(), "");
        let menu = steps[steps.len() - 3].words.join(" ");
        assert_eq!(
            menu,
            "cp --recursive /efi/EFI/BOOT /efi/EFI/systemd /run/beonux-install/start/EFI"
        );
        let list = steps[steps.len() - 4].words.join(" ");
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
        steps.extend(tidy());
        assert!(!format!("{steps:?}").contains("two-words"));
        let told = steps.iter().filter(|c| c.input == Some(pass.clone()));
        assert_eq!(told.count(), 3);
    }
}

//! The whole installation on a computer that is not there.

use super::*;
use crate::plan::Call;
use std::collections::VecDeque;

const KEY: &str = "vlhkbvtu-cdefghij";
const HASH: &str = "0123456789abcdef0123456789abcdeffedcba9876543210fedcba9876543210";
const EMPTY: &str = r#"PATH="/dev/sda" TYPE="disk" SIZE="64000000000" RO="0" MODEL="Fast""#;
const TWO: &str = "PATH=\"/dev/sda\" TYPE=\"disk\" SIZE=\"64000000000\" RO=\"0\" MODEL=\"Fast\"\n\
    PATH=\"/dev/vda\" TYPE=\"disk\" SIZE=\"42000000000\" RO=\"0\" MODEL=\"\"";
const TABLE: &str = "label: gpt\n\n\
    /dev/sda1 : start= 1, size= 2, type=C12A7328-F81F-11D2-BA4B-00A0C93EC93B, uuid=1\n\
    /dev/sda2 : start= 1, size= 2, type=77FF5F63-E7B6-4633-ACF4-1565B864C0E6, uuid=FEDCBA98-7654-3210-FEDC-BA9876543210\n\
    /dev/sda4 : start= 1, size= 2, type=8484680C-9521-48C6-9C11-B0720656F69E, uuid=01234567-89AB-CDEF-0123-456789ABCDEF\n\
    /dev/sda8 : start= 1, size= 2, type=4F68BCE3-E8CD-4DB1-96E7-FBCAF984B709, uuid=2\n";

/// A computer with one disk and a person who answers.
struct Fake {
    answers: VecDeque<&'static str>,
    said: Vec<String>,
    ran: Vec<Call>,
    /// The program that fails.
    fails: &'static str,
    /// What it says of that.
    why: &'static str,
    /// What `lsblk` says each time, the last one from then on.
    disks: VecDeque<&'static str>,
    efi: &'static str,
    user: &'static str,
    table: &'static str,
    /// The file that cannot be read.
    unread: &'static str,
    /// The words that the kernel was started with.
    words: String,
    file: &'static str,
    /// The unit of an earlier start is at work.
    writing: bool,
}

impl Fake {
    fn new(answers: &[&'static str]) -> Self {
        Self {
            answers: answers.iter().copied().collect(),
            said: Vec::new(),
            ran: Vec::new(),
            fails: "nothing",
            why: "",
            disks: [EMPTY].into(),
            table: TABLE,
            unread: "",
            efi: "64\n",
            user: "0\n",
            words: format!("root=gpt-auto usrhash={HASH}"),
            file: "/efi/EFI/Linux/beonux-v3_0.0.1.efi\n",
            writing: false,
        }
    }

    /// Whether the disk was touched.
    fn written(&self) -> bool {
        self.ran("systemd-repart") || self.ran("cryptsetup luksFormat")
    }

    fn ran(&self, start: &str) -> bool {
        self.ran
            .iter()
            .any(|c| c.words.join(" ").starts_with(start))
    }
}

impl System for Fake {
    fn run(&mut self, call: &Call) -> Result<String, String> {
        self.ran.push(call.clone());
        let line = call.words.join(" ");
        if line.starts_with(self.fails) {
            return Err(format!("{} failed{}", call.words[0], self.why));
        }
        Ok(match call.words[0].as_str() {
            "lsblk" if self.disks[0] == "gone" => return Err("lsblk failed".into()),
            "lsblk" if self.disks.len() > 1 => self.disks.pop_front().unwrap().into(),
            "lsblk" => self.disks[0].into(),
            "sfdisk" => self.table.into(),
            "id" => self.user.into(),
            "systemctl" if !self.writing => return Err("systemctl: exit status: 3".into()),
            "bootctl" if line.ends_with("esp-path") => "/efi\n".into(),
            "bootctl" => self.file.into(),
            "systemd-cryptenroll" => format!("{KEY}\n"),
            _ => String::new(),
        })
    }

    /// The unit runs this same program, so here it does its part at once.
    fn watch(&mut self, call: &Call, secret: &str) -> Result<String, String> {
        self.run(call)?;
        assert_eq!(call.words.last().map(String::as_str), Some("--write"));
        write(self, call.input.as_ref().unwrap().reveal())?;
        let told = self.said.pop().unwrap();
        Ok(told.strip_prefix(secret).unwrap().into())
    }

    fn read(&mut self, path: &str) -> Result<String, String> {
        match path {
            _ if path == self.unread => Err(format!("{path} cannot be read")),
            "/proc/cmdline" => Ok(self.words.clone()),
            "/proc/sys/kernel/random/uuid" => Ok("0f-new\n".into()),
            "/etc/locale.conf" => Ok("LANG=fr_FR.UTF-8\n".into()),
            _ => Ok(self.efi.into()),
        }
    }

    fn say(&mut self, line: &str) {
        self.said.push(line.into());
    }

    fn ask(&mut self, question: &str) -> Result<String, String> {
        self.said.push(question.into());
        self.answers
            .pop_front()
            .map(String::from)
            .ok_or_else(|| "Nobody answers.".into())
    }
}

fn want(disk: Option<&str>) -> Options {
    Options {
        disk: disk.map(String::from),
        keyboard: Some("us".into()),
        ..Options::default()
    }
}

#[test]
fn a_disk_gets_beonux_and_a_recovery_key() {
    let mut sys = Fake::new(&[
        "sda",
        " 1 ",
        "german",
        "us",
        "yz",
        "no",
        " de ",
        "yz",
        "",
        "two words",
        "two words",
        "ERASE",
        "wrong",
        "VLHKBVTU cdefghij",
    ]);
    sys.disks = [TWO].into();
    let mut asks = want(None);
    asks.keyboard = None;
    assert_eq!(install(&mut sys, &asks), Ok(()));
    assert!(sys.ran("systemd-repart --dry-run=no --empty=force --seed=random --definitions=/usr/share/beonux/install /dev/sda"));
    assert!(sys.ran(&format!("veritysetup verify /dev/sda4 /dev/sda2 {HASH}")));
    assert!(sys.ran("mount /dev/sda1 /run/beonux-install/start"));
    assert!(sys.ran("sfdisk --quiet --part-uuid /dev/sda 1 0f-new"));
    assert!(
        sys.ran("mount --options remount,rw /efi"),
        "the key can still count its starts"
    );
    let mut tees = sys.ran.iter().filter(|c| c.words[0] == "tee");
    for layout in ["us", "de"] {
        let session = tees.next().unwrap();
        assert_eq!(session.words[1], "/etc/vconsole.conf");
        let wanted = Secret::new(&format!("XKBLAYOUT={layout}\n"));
        assert_eq!(session.input, Some(wanted), "before the passphrase");
    }
    let tee = tees.next().unwrap();
    assert!(tee.words[1].ends_with("/start/loader/credentials/beonux-keyboard.cred"));
    let asks = "XKBLAYOUT=de\nLANG=fr_FR.UTF-8\n";
    assert_eq!(tee.input, Some(Secret::new(asks)));
    assert!(sys.ran("cryptsetup luksFormat --batch-mode --type luks2 --key-file - /dev/sda8"));
    assert!(sys.ran("tee /run/beonux-install/to/etc/vconsole.conf"));
    let last = sys.ran.iter().rfind(|c| c.words[0] == "tee").unwrap();
    assert!(last.words[1].ends_with("/to/etc/locale.conf"));
    assert_eq!(last.input, Some(Secret::new("LANG=fr_FR.UTF-8\n")));
    let said = sys.said.join("\n");
    assert!(said.contains(KEY) && !said.contains("two words"));
    assert!(sys.said.last().unwrap().starts_with("Beonux is installed."));
}

#[test]
fn a_trial_writes_nothing() {
    let mut sys = Fake::new(&[]);
    let want = Options {
        dry_run: true,
        ..want(Some("/dev/sda"))
    };
    assert_eq!(install(&mut sys, &want), Ok(()));
    assert!(sys.ran("dd if=/dev/mapper/usr") && !sys.written());
    assert!(sys.ran("rm --recursive --force"));
    let mut sys = Fake::new(&[]);
    sys.fails = "rm --recursive";
    assert_eq!(install(&mut sys, &want), Err("rm failed".into()));
}

#[test]
fn nothing_is_written_unless_all_is_right() {
    let good = ["two words", "two words", "ERASE"];
    let refused = |change: &dyn Fn(&mut Fake), answers: &[&'static str], disk: Option<&str>| {
        let mut sys = Fake::new(answers);
        change(&mut sys);
        let why = install(&mut sys, &want(disk)).unwrap_err();
        assert!(!sys.written(), "{why}");
        why
    };
    let disk = Some("/dev/sda");
    let same = |_: &mut Fake| {};
    assert!(refused(&|s| s.user = "1000\n", &good, disk).starts_with("Only an administrator"));
    assert!(refused(&|s| s.fails = "id", &good, disk).contains("id"));
    assert!(refused(&|s| s.unread = "/proc/cmdline", &good, disk).contains("cmdline"));
    assert!(refused(&|s| s.words = "quiet".into(), &good, disk).contains("Start the USB stick"));
    assert!(refused(&|s| s.file = "/efi/other.efi", &good, disk).contains("not one of Beonux"));
    assert!(refused(&|s| s.disks = [EMPTY, "gone"].into(), &good, disk).contains("lsblk"));
    assert!(refused(&|s| s.efi = "32", &good, disk).contains("UEFI"));
    assert!(refused(&|s| s.fails = "dd if=", &good, disk).contains("damaged"));
    assert!(refused(&|s| s.fails = "bootctl --print-esp", &good, disk).contains("bootctl"));
    assert!(refused(&|s| s.fails = "bootctl --print-stub", &good, disk).contains("bootctl"));
    assert!(refused(&|s| s.fails = "lsblk", &good, disk).contains("lsblk"));
    assert!(refused(&|s| s.fails = "stty --file=/dev/tty -echo", &good, disk).contains("stty"));
    assert!(refused(&|s| s.fails = "stty --file=/dev/tty echo", &good, disk).contains("stty"));
    assert!(refused(&|s| s.disks = [""].into(), &good, None).contains("No disk here"));
    assert!(refused(&same, &good, Some("/dev/sdb")).contains("not a disk"));
    let two = |s: &mut Fake| s.disks = [TWO].into();
    assert!(refused(&two, &["3", "0", "", "/dev/sdb", "x"], None).contains("No disk was chosen"));
    assert!(refused(&two, &[], None).contains("Nobody"));
    assert!(refused(&same, &["two words"], disk).contains("Nobody"));
    assert!(refused(&same, &[], disk).contains("Nobody"));
    assert!(refused(&same, &["short"; 10], disk).contains("No passphrase"));
    assert!(
        refused(&same, &["two words", "two words", "yes"], disk).contains("Nothing was changed")
    );
    assert!(refused(&same, &["two words", "two words"], disk).contains("Nobody"));
    let swapped = r#"PATH="/dev/sda" TYPE="disk" SIZE="99000000000" RO="0" MODEL="Photos""#;
    let swap = |s: &mut Fake| s.disks = VecDeque::from([EMPTY, swapped]);
    assert!(refused(&swap, &good, disk).contains("have changed"));
    assert!(refused(&|s| s.disks = [EMPTY, ""].into(), &good, disk).contains("not a disk"));
}

#[test]
fn a_disk_that_the_kernel_holds_is_not_erased() {
    // Two disks can carry one set of files, and only the first is told as used.
    let answers = ["two words", "two words", "ERASE", KEY];
    let mut sys = Fake::new(&answers);
    (sys.fails, sys.why) = ("blockdev --rereadpt /dev/sda", ": Device or resource busy");
    let why = install(&mut sys, &want(Some("/dev/sda"))).unwrap_err();
    assert_eq!(why, "/dev/sda is in use now. Nothing was changed.");
    assert!(!sys.written());
    // One that cannot be asked is no reason to stop.
    let mut sys = Fake::new(&answers);
    (sys.fails, sys.why) = ("blockdev --rereadpt /dev/sda", ": Invalid argument");
    assert_eq!(install(&mut sys, &want(Some("/dev/sda"))), Ok(()));
}

#[test]
fn a_keyboard_must_be_known() {
    let why = |name: Option<&str>, answers: &[&'static str]| {
        let mut sys = Fake::new(answers);
        let mut want = want(Some("/dev/sda"));
        want.keyboard = name.map(String::from);
        let why = install(&mut sys, &want).unwrap_err();
        assert!(!sys.written(), "{why}");
        why
    };
    assert!(why(Some("german"), &[]).contains("There is no keyboard german."));
    assert!(why(None, &["german"; 5]).contains("No keyboard was chosen"));
    assert!(why(None, &[]).contains("Nobody"));
    assert!(why(None, &["de"]).contains("Nobody"));
    assert!(why(None, &["de", "yz"]).contains("Nobody"));
    for name in [Some("de"), None] {
        let mut sys = Fake::new(&["de"]);
        sys.fails = "tee /etc/vconsole.conf";
        let mut want = want(Some("/dev/sda"));
        want.keyboard = name.map(String::from);
        assert!(install(&mut sys, &want).is_err() && !sys.written());
    }
}

#[test]
fn the_only_disk_is_not_asked_about_but_named_before_the_erase() {
    let one = TWO.lines().next().unwrap();
    for (word, written) in [("no", false), ("ERASE", true)] {
        let mut sys = Fake::new(&["two words", "two words", word, KEY]);
        sys.disks = [one].into();
        assert_eq!(install(&mut sys, &want(None)).is_ok(), written);
        assert_eq!(sys.written(), written);
        let said = sys.said.join("\n");
        assert!(said.contains(" for /dev/sda (Fast, 64 GB)."), "{said}");
        assert!(!said.contains("These disks"), "{said}");
    }
}

#[test]
fn a_disk_without_a_name_is_shown_by_its_size() {
    let mut sys = Fake::new(&["2", "two words", "two words", "EFFACER", KEY]);
    sys.disks = [TWO].into();
    let table = TABLE.replace("sda", "vda");
    sys.table = table.leak();
    assert_eq!(install(&mut sys, &want(None)), Ok(()));
    let said = sys.said.join("\n");
    assert!(said.contains("\n  2  /dev/vda  42 GB\n"), "{said}");
    assert!(said.contains(" for /dev/vda (42 GB)."), "{said}");
}

#[test]
fn a_key_that_stays_read_only_does_not_stop_the_disk() {
    let mut sys = Fake::new(&["two words", "two words", "ERASE", KEY]);
    sys.fails = "mount --options remount,rw";
    assert_eq!(install(&mut sys, &want(Some("/dev/sda"))), Ok(()));
    assert!(sys.ran("mount --options remount,rw /efi"));
}

#[test]
fn a_disk_that_is_half_done_is_said_to_be_so_and_closed() {
    for fails in [
        "sfdisk --dump",
        "mount /dev/sda1",
        "systemd-repart",
        "veritysetup",
        "udevadm",
        "mount --options remount,ro",
        "cryptsetup luksFormat",
        "systemd-cryptenroll",
        "sync",
        "touch /run/beonux-installed",
    ] {
        let mut sys = Fake::new(&["two words", "two words", "ERASE", KEY]);
        sys.fails = fails;
        let why = install(&mut sys, &want(Some("/dev/sda"))).unwrap_err();
        assert!(
            why.ends_with("Please start the installation again."),
            "{fails}: {why}"
        );
        assert!(sys.ran("cryptsetup close"), "{fails}");
    }
    let mut sys = Fake::new(&["two words", "two words", "ERASE"]);
    sys.unread = "/proc/sys/kernel/random/uuid";
    assert!(install(&mut sys, &want(Some("/dev/sda"))).is_err() && !sys.written());
    let mut sys = Fake::new(&["two words", "two words", "ERASE"]);
    sys.fails = "systemd-repart";
    assert!(install(&mut sys, &want(Some("/dev/sda"))).is_err());
    assert!(
        sys.ran("mount --options remount,rw /efi"),
        "also when the copy failed"
    );
    let mut sys = Fake::new(&["two words", "two words", "ERASE"]);
    sys.table = "";
    assert!(install(&mut sys, &want(Some("/dev/sda")))
        .unwrap_err()
        .contains("no single partition for"));
    let mut sys = Fake::new(&["two words", "two words", "ERASE"]);
    sys.table = &TABLE[TABLE.rfind("/dev/sda2").unwrap()..];
    assert!(install(&mut sys, &want(Some("/dev/sda")))
        .unwrap_err()
        .contains("no single partition to start"));
    let mut sys = Fake::new(&["two words", "two words", "ERASE"]);
    let other = TABLE.replace("uuid=0123", "uuid=9999");
    sys.table = other.leak();
    assert!(install(&mut sys, &want(Some("/dev/sda")))
        .unwrap_err()
        .contains("does not hold the system"));
}

#[test]
fn nobody_stops_it_while_the_disk_is_written() {
    for fails in ["nothing", "systemd-repart", "stty --file=/dev/tty -isig"] {
        let mut sys = Fake::new(&["two words", "two words", "ERASE", KEY]);
        sys.fails = fails;
        let done = install(&mut sys, &want(Some("/dev/sda")));
        assert_eq!(done.is_err(), fails == "systemd-repart", "{fails}");
        let at = |start: &str| {
            let mut ran = sys.ran.iter().map(|c| c.words.join(" "));
            ran.position(|line| line.starts_with(start)).unwrap()
        };
        let [deaf, writes, hears] = [
            "stty --file=/dev/tty -isig -echo",
            "systemd-repart",
            "stty --file=/dev/tty isig echo",
        ]
        .map(at);
        assert!(deaf < writes && writes < hears, "{fails}");
    }
}

#[test]
fn a_keyboard_is_right_with_return_or_a_yes() {
    for (word, right) in [
        ("", true),
        ("yes", true),
        (" Oui ", true),
        ("y", true),
        ("o", true),
        ("no", false),
        ("zes", false),
    ] {
        let mut sys = Fake::new(&["us", "yz", word]);
        sys.disks = [TWO].into();
        let mut asks = want(Some("/dev/sda"));
        asks.keyboard = None;
        assert!(
            install(&mut sys, &asks).is_err(),
            "nobody types a passphrase"
        );
        let told = sys
            .said
            .iter()
            .any(|line| line == "Then choose another keyboard.");
        assert_eq!(told, !right, "{word}");
    }
}

#[test]
fn a_recovery_key_that_nobody_wrote_down_is_said_to_be_so() {
    let start = ["two words", "two words", "ERASE"];
    let mut sys = Fake::new(&[&start[..], &["no"; 5]].concat());
    assert!(install(&mut sys, &want(Some("/dev/sda")))
        .unwrap_err()
        .contains("not confirmed"));
    let mut sys = Fake::new(&start);
    assert!(install(&mut sys, &want(Some("/dev/sda")))
        .unwrap_err()
        .contains("not confirmed"));
    let marks = |sys: &Fake| sys.ran("touch /run/beonux-installed");
    assert!(
        marks(&sys),
        "the window knows it, whatever ends the question"
    );
    let forgets = |sys: &Fake| {
        let mut ran = sys.ran.iter().map(|c| c.words.join(" "));
        ran.rfind(|line| line.ends_with("/run/beonux-installed"))
            .is_some_and(|line| line.starts_with("rm"))
    };
    assert!(!forgets(&sys));
    let mut sys = Fake::new(&[&start[..], &[KEY]].concat());
    assert_eq!(install(&mut sys, &want(Some("/dev/sda"))), Ok(()));
    assert!(forgets(&sys), "the key is on paper");
    let mut sys = Fake::new(&start);
    sys.fails = "cryptsetup luksFormat";
    assert!(install(&mut sys, &want(Some("/dev/sda"))).is_err() && !marks(&sys));
    assert!(sys.ran("rm --force /run/beonux-installed"));
}

#[test]
fn a_disk_that_is_still_written_is_left_alone() {
    let mut sys = Fake::new(&["two words", "two words", "ERASE"]);
    sys.writing = true;
    let why = install(&mut sys, &want(Some("/dev/sda"))).unwrap_err();
    assert!(why.starts_with("Beonux is still being written"));
    assert!(!sys.written() && !sys.ran("rm") && !sys.ran("cryptsetup close"));
    assert_eq!(
        write(&mut sys, ""),
        Err("There is nothing to write.".into())
    );
    assert!(!sys.written());
    let mut sys = Fake::new(&["two words", "two words", "ERASE"]);
    sys.fails = "rm --force /run/beonux-installed";
    assert!(install(&mut sys, &want(None)).is_err() && !sys.written());
    let mut sys = Fake::new(&[]);
    sys.unread = "/proc/cmdline";
    assert!(
        write(&mut sys, "/dev/sda\n64000000000  Fast\nus\ntwo words").is_err() && !sys.written()
    );
}

#[path = "disks_tests.rs"]
mod disks_tests;

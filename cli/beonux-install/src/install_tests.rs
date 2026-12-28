//! The whole installation on a computer that is not there.

use super::*;
use std::collections::VecDeque;

const KEY: &str = "vlhkbvtu-cdefghij";
const IMAGE: &str = "beonux-v3_0.0.1.raw.zst";
const EMPTY: &str = r#"PATH="/dev/sda" TYPE="disk" SIZE="64000000000" RO="0" MODEL="Fast""#;
const TABLE: &str = "label: gpt\n\n/dev/sda1 : start= 1, size= 2, type=C12A7328-F81F-11D2-BA4B-00A0C93EC93B, uuid=1\n/dev/sda8 : start= 1, size= 2, type=4F68BCE3-E8CD-4DB1-96E7-FBCAF984B709, uuid=2\n";

/// A computer with one disk and a person who answers.
struct Fake {
    answers: VecDeque<&'static str>,
    said: Vec<String>,
    ran: Vec<Call>,
    written: bool,
    /// The program that fails.
    fails: &'static str,
    /// What `lsblk` says each time, the last one from then on.
    disks: VecDeque<&'static str>,
    efi: &'static str,
    table: &'static str,
    /// The file that cannot be read.
    unread: &'static str,
    sum: String,
    /// Another line of the list.
    more: String,
}

impl Fake {
    fn new(answers: &[&'static str]) -> Self {
        Self {
            answers: answers.iter().copied().collect(),
            said: Vec::new(),
            ran: Vec::new(),
            written: false,
            fails: "nothing",
            disks: [EMPTY].into(),
            table: TABLE,
            unread: "",
            efi: "64\n",
            sum: "ab".repeat(32),
            more: String::new(),
        }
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
            return Err(format!("{} failed", call.words[0]));
        }
        Ok(match call.words[0].as_str() {
            "lsblk" if self.disks[0] == "gone" => return Err("lsblk failed".into()),
            "lsblk" if self.disks.len() > 1 => self.disks.pop_front().unwrap().into(),
            "lsblk" => self.disks[0].into(),
            "sfdisk" => self.table.into(),
            "sha256sum" => format!("{}  {IMAGE}\n", self.sum),
            "systemd-cryptenroll" => format!("{KEY}\n"),
            _ => String::new(),
        })
    }

    fn write(&mut self, image: &str, disk: &str) -> Result<(), String> {
        assert_eq!((image, disk), (format!("/i/{IMAGE}").as_str(), "/dev/sda"));
        self.written = true;
        if self.fails == "write" {
            return Err("Writing failed.".into());
        }
        Ok(())
    }

    fn read(&mut self, path: &str) -> Result<String, String> {
        match path {
            _ if path == self.unread => Err(format!("{path} cannot be read")),
            "/proc/cpuinfo" => Ok("flags : avx avx2 bmi1 bmi2 f16c fma movbe xsave abm".into()),
            "/i/SHA256SUMS" => Ok(format!("{}  {IMAGE}\n{}", "ab".repeat(32), self.more)),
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
        images: "/i".into(),
        key: "/k".into(),
        profile: "beonux-v3".into(),
        ..Options::default()
    }
}

#[test]
fn a_disk_gets_beonux_and_a_recovery_key() {
    let mut sys = Fake::new(&[
        "/dev/sda",
        "german",
        " de ",
        "asdf",
        "two words",
        "two words",
        "ERASE",
        "wrong",
        "VLHKBVTU cdefghij",
    ]);
    let mut asks = want(None);
    asks.keyboard = None;
    assert_eq!(install(&mut sys, &asks), Ok(()));
    assert!(sys.written);
    assert!(sys.ran("mount /dev/sda1 /run/beonux-install/start"));
    let tee = sys.ran.iter().find(|c| c.words[0] == "tee").unwrap();
    assert!(tee.words[1].ends_with("/start/loader/credentials/beonux-keyboard.cred"));
    assert_eq!(tee.input, Some(Secret::new("XKBLAYOUT=de\n")));
    assert!(sys.ran("sfdisk --quiet --no-reread --partno 8 /dev/sda"));
    assert!(sys.ran("cryptsetup luksFormat --batch-mode --type luks2 --key-file - /dev/sda8"));
    assert!(sys.ran("tee /run/beonux-install/to/etc/vconsole.conf"));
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
    assert!(!sys.written && !sys.ran("sfdisk --quiet") && !sys.ran("cryptsetup"));
    assert!(sys.ran("rm --recursive --force"));
    let mut sys = Fake::new(&[]);
    sys.fails = "rm";
    assert_eq!(install(&mut sys, &want), Err("rm failed".into()));
}

#[test]
fn nothing_is_written_unless_all_is_right() {
    let good = ["two words", "two words", "ERASE"];
    let refused = |change: &dyn Fn(&mut Fake), answers: &[&'static str], disk: Option<&str>| {
        let mut sys = Fake::new(answers);
        change(&mut sys);
        let why = install(&mut sys, &want(disk)).unwrap_err();
        assert!(!sys.written && !sys.ran("sfdisk --quiet"), "{why}");
        why
    };
    let disk = Some("/dev/sda");
    let same = |_: &mut Fake| {};
    assert!(refused(&|s| s.unread = "/proc/cpuinfo", &good, disk).contains("cpuinfo"));
    assert!(refused(&|s| s.unread = "/i/SHA256SUMS", &good, disk).contains("SUMS"));
    assert!(refused(&|s| s.disks = [EMPTY, "gone"].into(), &good, disk).contains("lsblk"));
    assert!(refused(&|s| s.efi = "32", &good, disk).contains("UEFI"));
    assert!(refused(&|s| s.fails = "gpgv", &good, disk).contains("not signed"));
    assert!(refused(&|s| s.fails = "gpg --batch", &good, disk).contains("release key"));
    assert!(refused(&|s| s.fails = "mkdir", &good, disk).contains("mkdir"));
    assert!(refused(&|s| s.fails = "sha256sum", &good, disk).contains("sha256sum"));
    assert!(refused(&|s| s.fails = "lsblk", &good, disk).contains("lsblk"));
    assert!(refused(&|s| s.fails = "stty --file=/dev/tty -echo", &good, disk).contains("stty"));
    assert!(refused(&|s| s.fails = "stty --file=/dev/tty echo", &good, disk).contains("stty"));
    assert!(refused(&|s| s.sum = "cd".repeat(32), &good, disk).contains("damaged"));
    assert!(refused(&|s| s.sum = "no".into(), &good, disk).contains("damaged"));
    let two = |s: &mut Fake| s.more = format!("{}  beonux-v3_0.0.2.raw.zst\n", "ab".repeat(32));
    assert!(refused(&two, &good, disk).contains("more than one image"));
    assert!(refused(&|s| s.disks = [""].into(), &good, None).contains("No disk here"));
    assert!(refused(&same, &good, Some("/dev/sdb")).contains("not a disk"));
    assert!(refused(&same, &["/dev/sdb"], None).contains("not a disk"));
    assert!(refused(&same, &[], None).contains("Nobody"));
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
    let mut strange = want(disk);
    strange.profile = "beonux-v9".into();
    assert!(install(&mut Fake::new(&good), &strange)
        .unwrap_err()
        .contains("no image"));
}

#[test]
fn a_keyboard_must_be_known() {
    let why = |name: Option<&str>, answers: &[&'static str]| {
        let mut sys = Fake::new(answers);
        let mut want = want(Some("/dev/sda"));
        want.keyboard = name.map(String::from);
        let why = install(&mut sys, &want).unwrap_err();
        assert!(!sys.written, "{why}");
        why
    };
    assert!(why(Some("german"), &[]).contains("There is no keyboard german."));
    assert!(why(None, &["german"; 5]).contains("No keyboard was chosen"));
    assert!(why(None, &[]).contains("Nobody"));
    assert!(why(None, &["de"]).contains("Nobody"));
}

#[test]
fn a_signed_list_without_our_image_is_refused() {
    let mut sys = Fake::new(&[]);
    let want = Options {
        images: "/other".into(),
        ..want(Some("/dev/sda"))
    };
    assert!(install(&mut sys, &want)
        .unwrap_err()
        .contains("names no image"));
}

#[test]
fn a_disk_that_is_half_done_is_said_to_be_so_and_closed() {
    for fails in [
        "sfdisk --dump",
        "mount /dev/sda1",
        "write",
        "partx",
        "udevadm",
        "cryptsetup luksFormat",
        "systemd-cryptenroll",
        "sync",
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
    sys.table = "";
    assert!(install(&mut sys, &want(Some("/dev/sda")))
        .unwrap_err()
        .contains("no single partition for"));
    let mut sys = Fake::new(&["two words", "two words", "ERASE"]);
    sys.table = &TABLE[TABLE.rfind("/dev/sda8").unwrap()..];
    assert!(install(&mut sys, &want(Some("/dev/sda")))
        .unwrap_err()
        .contains("no single partition to start"));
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
        .contains("Nobody"));
}

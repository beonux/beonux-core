//! The program itself, with stand-ins for the programs that it asks, and the answers of the shell script before it.

#![forbid(unsafe_code)]
#![warn(missing_docs)]

use beonux_ctl::cli::{execute, Doctor, Options, State, Status};
use beonux_ctl::i18n::Locale;
use beonux_ctl::probe::{Answer, Probe};
use std::cell::RefCell;
use std::process::Command;

const STATUS: &str = include_str!("recorded/status.txt");
const DOCTOR: &str = include_str!("recorded/doctor.txt");
const RELEASE: &str = include_str!("recorded/os-release");

/// The computer on which the answers were recorded, less what is broken on it.
#[derive(Default)]
struct Computer {
    broken: Vec<&'static str>,
    ended: Option<i32>,
    ran: RefCell<Vec<String>>,
}

impl Computer {
    fn without(broken: &[&'static str]) -> Self {
        Self {
            broken: broken.to_vec(),
            ..Self::default()
        }
    }
}

impl Probe for Computer {
    fn read(&self, path: &str) -> Option<String> {
        let text = if path.ends_with("os-release") {
            RELEASE
        } else {
            "amd-pstate-epp\n"
        };
        (!self.broken.contains(&"files")).then(|| text.to_string())
    }

    fn exists(&self, _: &str) -> bool {
        self.broken.contains(&"lsblk is not asked")
    }

    fn ask(&self, program: &str, words: &[&str]) -> Answer {
        if self.broken.contains(&program) {
            return Answer::default();
        }
        // The tables of the old answers are what these programs printed.
        let part = |from: &str, to: &str| {
            let rest = DOCTOR.split_once(from).unwrap().1;
            rest.split_once(to)
                .map_or(rest, |(part, _)| part)
                .trim_end()
                .to_string()
        };
        let (status, text) = match program {
            "uname" => (0, "6.19.0-cachyos".to_string()),
            "lsblk" if self.broken.contains(&"no verity") => (0, "vda disk".to_string()),
            "lsblk" => (0, "usr-verity verity".to_string()),
            "aa-enabled" => (0, "Yes".to_string()),
            "systemctl" => (if words[2] == "nftables" { 0 } else { 3 }, String::new()),
            "ss" => (0, part("(expected: none):\n", "[2]")),
            "sbctl" => (0, part("Secure Boot status:\n", "[3]")),
            "mise" => (0, part("mise toolchain:\n", "[4]")),
            _ => (0, part("sudo-rs verification:\n", "\n\n")),
        };
        Answer {
            status: Some(status),
            text,
        }
    }

    fn run(&self, program: &str, words: &[&str]) -> Option<i32> {
        self.ran
            .borrow_mut()
            .push(format!("{program} {}", words.join(" ")));
        self.ended
    }
}

/// How it ended, what it said, and what it complained about.
fn say(computer: &Computer, words: &str) -> (u8, String, String) {
    let words: Vec<&str> = words.split_whitespace().collect();
    let reply = execute(&words, Locale::EnGb, computer);
    let line = |text: String| if text.is_empty() { text } else { text + "\n" };
    (reply.status, line(reply.said), line(reply.wrong))
}

#[test]
fn it_answers_as_the_script_before_it() {
    let computer = Computer::default();
    assert_eq!(
        say(&computer, "status"),
        (0, STATUS.to_string(), String::new())
    );
    assert_eq!(
        say(&computer, "doctor"),
        (0, DOCTOR.to_string(), String::new())
    );
}

#[test]
fn what_the_computer_does_not_say_is_unknown() {
    let programs = ["uname", "lsblk", "aa-enabled", "systemctl", "files"];
    let (status, said, _) = say(&Computer::without(&programs), "status");
    assert_eq!((status, said.matches("unknown").count()), (0, 6), "{said}");
    assert!(!said.contains("inactive"));

    let (_, said, _) = say(&Computer::without(&["sbctl", "mise", "readlink"]), "doctor");
    assert_eq!(said.matches("\nunknown\n").count(), 3, "{said}");
}

#[test]
fn ports_that_cannot_be_read_are_never_none() {
    let blind = Computer::without(&["ss"]);
    let (status, said, wrong) = say(&blind, "doctor");
    assert_eq!(status, 1);
    assert!(said.ends_with("(expected: none):\n"));
    assert!(wrong.contains("unavailable"));
    let (status, said, _) = say(&blind, "doctor --json");
    assert_eq!(status, 1);
    assert!(said.contains("\"open_ports\":null"));
}

#[test]
fn verity_is_seen_in_both_ways() {
    let verity = |broken| Status::of(&Computer::without(broken)).verity;
    assert_eq!(verity(&["lsblk is not asked", "lsblk"]), State::Active);
    assert_eq!(verity(&["no verity"]), State::Inactive);
    assert_eq!(verity(&["lsblk"]), State::Unknown);
}

#[test]
fn an_open_port_and_another_sudo_are_findings() {
    assert_eq!(say(&Computer::default(), "doctor --strict").0, 0);
    let mut found = Doctor::of(&Computer::default());
    assert_eq!((found.open_ports(), found.findings()), (Some(0), 0));
    found.ports = Some("head\ntcp LISTEN 0 9 [::1]:1 a\ntcp LISTEN 0 9 0.0.0.0:22 a\nshort".into());
    found.sudo = Some("/usr/bin/sudo".into());
    assert_eq!((found.open_ports(), found.findings()), (Some(2), 2));

    let (status, _, wrong) = say(&Computer::without(&["readlink"]), "doctor --strict");
    assert_eq!(status, 1);
    assert_eq!(wrong, "doctor found 1 thing(s) to look at\n");
}

#[test]
fn programs_get_json_with_null_for_the_unknown() {
    let computer = Computer::default();
    let (_, said, _) = say(&computer, "status --json --lang fr");
    assert_eq!(said, "{\"schema\":\"beonux.status.v1\",\"locale\":\"fr-FR\",\"pretty_name\":\"Beonux 0.0.1 (Prodigy)\",\
\"image_id\":\"beonux-x86-64-v3\",\"image_version\":\"0.0.1\",\"kernel\":\"6.19.0-cachyos\",\"dm_verity_active\":true,\
\"apparmor\":\"Yes\",\"firewall_active\":true,\"nts_active\":false,\"scaling_driver\":\"amd-pstate-epp\"}\n");
    let (_, said, _) = say(&Computer::without(&["lsblk", "files"]), "status --json");
    assert!(said.contains("\"dm_verity_active\":null"));
    assert!(said.contains("\"image_version\":null"));
    let (_, said, _) = say(&computer, "doctor --json");
    assert!(said.contains("\"open_ports\":0,"));
    assert!(said.contains("\"sudo\":\"/usr/bin/sudo-rs\",\"findings\":0}"));
}

#[test]
fn an_update_and_dotfiles_start_the_program_that_does_it() {
    let computer = Computer {
        ended: Some(0),
        ..Computer::default()
    };
    for words in ["check-update", "update", "dotfiles me/dots"] {
        assert_eq!(say(&computer, words).0, 0);
    }
    let ran = computer.ran.borrow().join("\n");
    assert_eq!(
        ran,
        "beonux-upgrade check\nsudo beonux-upgrade apply\nchezmoi init --apply -- me/dots"
    );
    for (ended, status) in [(None, 1), (Some(3), 3), (Some(-1), 1)] {
        let computer = Computer {
            ended,
            ..Computer::default()
        };
        assert_eq!(say(&computer, "update").0, status);
    }
}

#[test]
fn a_mistake_is_explained_in_the_language_of_the_person() {
    let computer = Computer::default();
    for (words, answer) in [
        ("nope", "unknown command: nope\n"),
        ("power-mode saver", "unknown command: power-mode\n"),
        (
            "--lang fr dotfiles",
            "Utilisation : beonux-ctl dotfiles <dépôt>\n",
        ),
        ("status --lang", "this option needs a value: --lang\n"),
        ("status --lang xx", "this language is not here: xx\n"),
        ("status --lang=xx", "this language is not here: xx\n"),
    ] {
        assert_eq!(
            say(&computer, words),
            (2, String::new(), answer.to_string())
        );
    }
    assert!(computer.ran.borrow().is_empty());
    let read =
        Options::parse(&["--strict", "doctor", "--lang=ja", "--json"], Locale::EnGb).unwrap();
    assert_eq!(
        (read.locale, read.json, read.strict),
        (Locale::JaJp, true, true)
    );
}

#[test]
fn it_tells_its_languages() {
    let computer = Computer::default();
    assert_eq!(
        say(&computer, "locale --lang de").1,
        "Benutzte Sprache: de-DE (Deutsch (Deutschland))\n"
    );
    assert_eq!(say(&computer, "locale list").1.lines().count(), 7);
    let (_, said, _) = say(&computer, "locale --json");
    assert!(said.contains(
        "\"active\":\"en-GB\",\"supported\":[{\"code\":\"en-GB\",\"posix\":\"en_GB.UTF-8\""
    ));
}

#[test]
fn the_program_itself_answers() {
    let ask = |words: &[&str], language: &str| {
        let mut program = Command::new(env!("CARGO_BIN_EXE_beonux-ctl"));
        program
            .args(words)
            .env("BEONUX_LANG", language)
            .output()
            .unwrap()
    };
    let said = ask(&["version"], "C");
    assert_eq!(said.stdout, b"beonux-ctl 0.0.1\n");
    let said = ask(&[], "fr_FR.UTF-8");
    assert!(String::from_utf8_lossy(&said.stdout).contains("Utilisation :"));
    assert_eq!(ask(&["nope"], "C").status.code(), Some(2));
}

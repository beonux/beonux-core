//! The program as a person starts it.

#![forbid(unsafe_code)]
#![warn(missing_docs)]

use std::process::{Command, Output, Stdio};

fn start(args: &[&str]) -> Output {
    let mut program = Command::new(env!("CARGO_BIN_EXE_beonux-install"));
    program
        .env("LC_ALL", "C")
        .args(args)
        .stdin(Stdio::null())
        .output()
        .unwrap()
}

#[test]
fn it_explains_itself_and_refuses_what_it_does_not_know() {
    let help = start(&["--help"]);
    assert!(help.status.success());
    assert!(String::from_utf8_lossy(&help.stdout).starts_with("Usage: beonux-install"));
    let wrong = start(&["--unencrypted"]);
    assert!(!wrong.status.success());
    assert!(String::from_utf8_lossy(&wrong.stderr).contains("There is no option --unencrypted."));
}

#[test]
fn a_trial_on_another_system_ends_with_a_reason() {
    let done = start(&["--dry-run"]);
    assert!(!done.status.success());
    assert!(!done.stderr.is_empty());
}

#[test]
fn it_speaks_the_language_of_the_person() {
    let mut program = Command::new(env!("CARGO_BIN_EXE_beonux-install"));
    let done = program
        .env("LC_ALL", "fr_FR.UTF-8")
        .arg("--force")
        .output()
        .unwrap();
    assert_eq!(
        String::from_utf8_lossy(&done.stderr),
        "L’option --force n’existe pas.\n"
    );
}

#[test]
fn the_unit_writes_nothing_that_it_was_not_asked() {
    let done = start(&["--write"]);
    assert!(!done.status.success());
    let said = String::from_utf8_lossy(&done.stderr);
    assert_eq!(said, "There is nothing to write.\n");
}

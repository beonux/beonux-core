//! The program as a person starts it.

use std::process::{Command, Output, Stdio};

fn start(args: &[&str]) -> Output {
    let mut program = Command::new(env!("CARGO_BIN_EXE_beonux-install"));
    program.args(args).stdin(Stdio::null()).output().unwrap()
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
fn a_trial_without_an_image_ends_with_a_reason() {
    let done = start(&[
        "--dry-run",
        "--image-dir",
        "/no/such/folder",
        "--pubkey",
        "/no/key",
    ]);
    assert!(!done.status.success());
    assert!(!done.stderr.is_empty());
}

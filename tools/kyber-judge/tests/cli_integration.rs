// SPDX-License-Identifier: MIT OR Apache-2.0
//! The judge agrees with itself, notices a change, and refuses what it cannot read.

#![forbid(unsafe_code)]
#![warn(missing_docs)]

use std::process::Command;

fn ask(words: &[&str]) -> Result<String, String> {
    let done = Command::new(env!("CARGO_BIN_EXE_kyber-judge"))
        .args(words)
        .output()
        .unwrap();
    if done.status.success() {
        Ok(String::from_utf8(done.stdout).unwrap().trim().to_owned())
    } else {
        Err(String::from_utf8(done.stderr).unwrap().trim().to_owned())
    }
}

#[test]
fn both_sides_have_the_same_secret() {
    let key = "0f".repeat(64);
    let public = ask(&["key", &key]).unwrap();
    assert_eq!(public.len(), 2 * 1184);
    let answer = ask(&["seal", &public, &"a5".repeat(32)]).unwrap();
    let (sealed, secret) = answer.split_once(' ').unwrap();
    assert_eq!((sealed.len(), secret.len()), (2 * 1088, 64));
    assert_eq!(ask(&["open", &key, sealed]).unwrap(), secret);

    // One changed digit gives another secret, and no error (FIPS 203, 6.3).
    let last = if sealed.ends_with('0') { "1" } else { "0" };
    let changed = format!("{}{last}", &sealed[..sealed.len() - 1]);
    assert_ne!(ask(&["open", &key, &changed]).unwrap(), secret);
}

#[test]
fn what_cannot_be_read_is_refused() {
    let short = "00".repeat(31);
    for (words, reason) in [
        (vec![], "usage"),
        (vec!["key", "xy"], "hexadecimal"),
        (vec!["key", "0"], "hexadecimal"),
        (vec!["key", &short], "64 bytes"),
        (vec!["seal", "00", &short], "InvalidLength"),
        (vec!["seal", &"00".repeat(1184), &short], "32 bytes"),
        (
            vec!["seal", &"ff".repeat(1184), &"00".repeat(32)],
            "InvalidKey",
        ),
        (vec!["seal", "zz", "00"], "hexadecimal"),
        (vec!["open", "00", "00"], "InvalidLength"),
        (vec!["open", "00", "zz"], "hexadecimal"),
        (vec!["open", "00", &"00".repeat(1088)], "64 bytes"),
    ] {
        let said = ask(&words).unwrap_err();
        assert!(said.contains(reason), "{words:?}: {said}");
    }
}

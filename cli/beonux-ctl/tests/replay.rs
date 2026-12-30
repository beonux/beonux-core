//! The inputs that the fuzzers start from, and each one that ever found a fault, without a fuzzer.

#![forbid(unsafe_code)]
#![warn(missing_docs)]

use std::fs;
use std::path::Path;

#[path = "../../../fuzz/properties/account_name.rs"]
mod account_name;
#[path = "../../../fuzz/properties/cli_args.rs"]
mod cli_args;
#[path = "../../../fuzz/properties/compare_versions.rs"]
mod compare_versions;
#[path = "../../../fuzz/properties/os_release.rs"]
mod os_release;
#[path = "../../../fuzz/properties/sha256sums.rs"]
mod sha256sums;
#[path = "../../../fuzz/properties/sysupdate_transfer.rs"]
mod sysupdate_transfer;

fn replay(target: &str, holds: fn(&str)) {
    let folder = Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("../../fuzz/corpus")
        .join(format!("fuzz_{target}"));
    let mut inputs = 0;
    for file in fs::read_dir(&folder).expect("a folder of inputs") {
        let file = file.expect("a readable folder").path();
        println!("{}", file.display());
        // The fuzzer passes over what is not text, and so does this.
        if let Ok(text) = String::from_utf8(fs::read(&file).expect("a readable input")) {
            holds(&text);
        }
        inputs += 1;
    }
    assert!(inputs >= 3, "{target} has only {inputs} inputs");
}

#[test]
fn kept_inputs_of_account_name_still_hold() {
    replay("account_name", account_name::holds);
}

#[test]
fn kept_inputs_of_cli_args_still_hold() {
    replay("cli_args", cli_args::holds);
}

#[test]
fn kept_inputs_of_compare_versions_still_hold() {
    replay("compare_versions", compare_versions::holds);
}

#[test]
fn kept_inputs_of_os_release_still_hold() {
    replay("os_release", os_release::holds);
}

#[test]
fn kept_inputs_of_sha256sums_still_hold() {
    replay("sha256sums", sha256sums::holds);
}

#[test]
fn kept_inputs_of_sysupdate_transfer_still_hold() {
    replay("sysupdate_transfer", sysupdate_transfer::holds);
}

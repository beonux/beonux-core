//! The inputs that the fuzzers start from, and each one that ever found a fault, without a fuzzer.

#![forbid(unsafe_code)]
#![warn(missing_docs)]

use std::fs;
use std::path::Path;

#[path = "../../../fuzz/properties/installer_disks.rs"]
mod installer_disks;
#[path = "../../../fuzz/properties/installer_source.rs"]
mod installer_source;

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
fn kept_inputs_of_installer_disks_still_hold() {
    replay("installer_disks", installer_disks::holds);
}

#[test]
fn kept_inputs_of_installer_source_still_hold() {
    replay("installer_source", installer_source::holds);
}

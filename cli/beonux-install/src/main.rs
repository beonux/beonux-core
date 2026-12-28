//! `beonux-install`: put Beonux on a disk, encrypted.

#![forbid(unsafe_code)]

use beonux_install::options::{parse, USAGE};
use beonux_install::{install, system::Host, words};
use beonux_settings_core::texts::chosen;
use std::process::ExitCode;

fn main() -> ExitCode {
    let words = words::of(&chosen(|name| std::env::var(name).ok()));
    let done = parse(std::env::args().skip(1)).and_then(|want| {
        if want.help {
            print!("{USAGE}");
            return Ok(());
        }
        let mut host = Host {
            answers: &mut std::io::stdin().lock(),
            words: &words,
        };
        install(&mut host, &want)
    });
    match done {
        Ok(()) => ExitCode::SUCCESS,
        Err(why) => {
            eprintln!("{}", words::said(&words, &why));
            ExitCode::FAILURE
        }
    }
}

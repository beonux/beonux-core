//! `beonux-install`: put Beonux on a disk, encrypted.

#![forbid(unsafe_code)]

use beonux_install::install::{install, write};
use beonux_install::options::{parse, USAGE};
use beonux_install::system::{width, Host};
use beonux_install::words;
use beonux_settings_core::texts::chosen;
use std::process::ExitCode;

fn main() -> ExitCode {
    let words = words::of(&chosen(|name| std::env::var(name).ok()));
    let width = width();
    let done = parse(std::env::args().skip(1)).and_then(|want| {
        if want.help {
            print!("{USAGE}");
            return Ok(());
        }
        let mut host = Host {
            answers: &mut std::io::stdin().lock(),
            words: &words,
            width,
        };
        if want.write {
            // Read before the first word: whoever asked may be gone soon.
            let asked = std::io::read_to_string(&mut *host.answers).map_err(|e| e.to_string())?;
            return write(&mut host, &asked);
        }
        install(&mut host, &want)
    });
    match done {
        Ok(()) => ExitCode::SUCCESS,
        Err(why) => {
            eprintln!("{}", words::folded(&words::said(&words, &why), width));
            ExitCode::FAILURE
        }
    }
}

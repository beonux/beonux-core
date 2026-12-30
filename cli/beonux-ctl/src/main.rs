//! The program `beonux-ctl`.

#![forbid(unsafe_code)]
#![deny(clippy::all)]
#![deny(missing_docs)]

use beonux_ctl::cli::execute;
use beonux_ctl::i18n::Locale;
use beonux_ctl::probe::Host;
use std::env;
use std::io::{self, Write};
use std::process::ExitCode;

fn main() -> ExitCode {
    let words: Vec<String> = env::args().skip(1).collect();
    let words: Vec<&str> = words.iter().map(String::as_str).collect();
    let asked = ["BEONUX_LANG", "LC_ALL", "LC_MESSAGES", "LANG"].map(|name| env::var(name).ok());
    let locale = Locale::from_env_vars(&asked.each_ref().map(Option::as_deref));
    let reply = execute(&words, locale, &Host);
    // Nobody may read any more, as in `beonux-ctl status | head -1`. That is not worth a message.
    if !reply.said.is_empty() {
        let _ = writeln!(io::stdout(), "{}", reply.said);
    }
    if !reply.wrong.is_empty() {
        let _ = writeln!(io::stderr(), "{}", reply.wrong);
    }
    ExitCode::from(reply.status)
}

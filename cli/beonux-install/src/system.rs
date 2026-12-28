//! The computer this runs on: its programs, its disks and the person.

use crate::plan::Call;
use crate::words::{folded, said};
use beonux_settings_core::texts::Language;
use std::io::{self, BufRead, Write};
use std::process::{Command, Stdio};

/// What an installation needs from the computer.
pub trait System {
    /// Run a program and give what it prints.
    ///
    /// # Errors
    ///
    /// When it cannot start or does not end well: its name and what it said.
    fn run(&mut self, call: &Call) -> Result<String, String>;

    /// The text of a file.
    ///
    /// # Errors
    ///
    /// When it cannot be read.
    fn read(&mut self, path: &str) -> Result<String, String>;

    /// Show a line to the person.
    fn say(&mut self, line: &str);

    /// Ask the person for a line.
    ///
    /// # Errors
    ///
    /// When nobody can answer. So a question is never asked forever.
    fn ask(&mut self, question: &str) -> Result<String, String>;
}

/// This computer, and where the answers come from.
pub struct Host<'a> {
    /// What the person types.
    pub answers: &'a mut dyn BufRead,
    /// What the person reads.
    pub words: &'a Language,
    /// How many letters a line of the terminal has; 0 when there is none.
    pub width: usize,
}

/// How many letters a line of this terminal has; 0 when there is none.
#[must_use]
pub fn width() -> usize {
    let told = Command::new("stty")
        .arg("size")
        .stdin(Stdio::inherit())
        .output();
    told.map_or(0, |told| columns(&String::from_utf8_lossy(&told.stdout)))
}

/// The second of the two numbers that `stty size` prints.
fn columns(size: &str) -> usize {
    let wide = size.split_whitespace().nth(1);
    wide.and_then(|n| n.parse().ok()).unwrap_or(0)
}

/// Give `call` to a program, and what it said if it failed.
fn start(call: &Call) -> Result<String, String> {
    let name = &call.words[0];
    let failed = |e: io::Error| format!("{name}: {e}");
    let mut child = Command::new(name)
        .args(&call.words[1..])
        .env("LC_ALL", "C")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .map_err(failed)?;
    let text = call.input.as_ref().map_or("", |s| s.reveal());
    // A program that needs no input may be gone already; its result tells.
    let _ = child
        .stdin
        .take()
        .map(|mut pipe| pipe.write_all(text.as_bytes()));
    child.wait_with_output().map_err(failed).and_then(|done| {
        let text = |bytes: &[u8]| String::from_utf8_lossy(bytes).into_owned();
        match done.status.success() {
            true => Ok(text(&done.stdout)),
            false => {
                // One that was ended by a signal has said nothing.
                let said = text(&done.stderr);
                let how = done.status.to_string();
                let said = Some(said.trim()).filter(|said| !said.is_empty());
                Err(format!("{name}: {}", said.unwrap_or(&how)))
            }
        }
    })
}

/// The next line of `input`, without its end.
fn line(input: &mut dyn BufRead) -> Result<String, String> {
    let mut text = String::new();
    match input.read_line(&mut text) {
        Ok(count) if count > 0 => Ok(text.trim_end_matches(['\r', '\n']).into()),
        _ => Err("Nobody answers, so nothing more is done.".into()),
    }
}

impl System for Host<'_> {
    fn run(&mut self, call: &Call) -> Result<String, String> {
        start(call)
    }

    fn read(&mut self, path: &str) -> Result<String, String> {
        std::fs::read_to_string(path).map_err(|e| format!("{path}: {e}"))
    }

    fn say(&mut self, line: &str) {
        println!("{}", folded(&said(self.words, line), self.width));
    }

    fn ask(&mut self, question: &str) -> Result<String, String> {
        print!("{} ", folded(&said(self.words, question), self.width));
        let _ = io::stdout().flush();
        line(self.answers)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::plan::call;
    use crate::secret::Secret;

    #[test]
    fn a_program_reads_its_input_and_says_what_went_wrong() {
        let mut nobody = io::empty();
        let mut host = Host {
            answers: &mut nobody,
            words: &Language::default(),
            width: 80,
        };
        assert_eq!(
            host.run(&call("cat").reads(&Secret::new("two words"))),
            Ok("two words".into())
        );
        assert!(host
            .run(&call("cat /no/such/file"))
            .unwrap_err()
            .starts_with("cat: "));
        assert!(host
            .run(&call("false"))
            .unwrap_err()
            .ends_with(": exit status: 1"));
        assert!(host
            .run(&call("no-such-program"))
            .unwrap_err()
            .starts_with("no-such-program: "));
    }

    #[test]
    fn the_terminal_says_how_wide_it_is() {
        assert_eq!(columns("24 80\n"), 80);
        for none in ["", "24", "24 wide"] {
            assert_eq!(columns(none), 0);
        }
        assert!(width() < 10_000);
    }

    #[test]
    fn a_question_ends_when_nobody_answers() {
        let mut host = Host {
            answers: &mut "yes\n".as_bytes(),
            words: &Language::default(),
            width: 80,
        };
        host.say("A question comes.");
        assert_eq!(host.ask("Well?"), Ok("yes".into()));
        assert!(host.ask("And now?").is_err());
        assert_eq!(line(&mut "yes\r\n".as_bytes()), Ok("yes".into()));
        assert_eq!(line(&mut "\n".as_bytes()), Ok(String::new()));
        assert!(line(&mut "".as_bytes()).is_err());
    }

    #[test]
    fn a_file_is_read_or_named() {
        let mut nobody = io::empty();
        let mut host = Host {
            answers: &mut nobody,
            words: &Language::default(),
            width: 80,
        };
        assert!(host.read("/etc/hosts").is_ok());
        assert!(host.read("/no/such").unwrap_err().starts_with("/no/such: "));
    }
}

//! The computer this runs on: its programs, its disks and the person.

use crate::plan::Call;
use crate::words::{folded, said};
use beonux_settings_core::texts::Language;
use std::io::{self, BufRead, Write};
use std::process::{Child, Command, Stdio};
use std::sync::mpsc::{channel, RecvTimeoutError};
use std::time::Duration;

/// How long a program may be silent before a person sees that it still works.
const SILENT: Duration = Duration::from_secs(3);

/// What an installation needs from the computer.
pub trait System {
    /// Run a program and give what it prints.
    ///
    /// # Errors
    ///
    /// When it cannot start or does not end well: its name and what it said.
    fn run(&mut self, call: &Call) -> Result<String, String>;

    /// Run a program that takes minutes: each line it prints is shown at once,
    /// but the one that starts with `secret` is given back, without that word.
    ///
    /// # Errors
    ///
    /// When it cannot start or does not end well: what it said.
    fn watch(&mut self, call: &Call, secret: &str) -> Result<String, String>;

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

/// An error of the system in its own words.
fn in_words(error: io::Error) -> String {
    error.to_string()
}

/// Start a program and give it what it reads.
fn begin(call: &Call) -> Result<Child, String> {
    let mut child = Command::new(&call.words[0])
        .args(&call.words[1..])
        .env("LC_ALL", "C")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .map_err(in_words)?;
    let text = call.input.as_ref().map_or("", |s| s.reveal());
    // A program that needs no input may be gone already; its result tells.
    let _ = child
        .stdin
        .take()
        .map(|mut pipe| pipe.write_all(text.as_bytes()));
    Ok(child)
}

/// What a program printed, or what it said if it did not end well.
fn end(child: Child) -> Result<String, String> {
    let done = child.wait_with_output().map_err(in_words);
    done.and_then(|done| {
        let text = |bytes: &[u8]| String::from_utf8_lossy(bytes).into_owned();
        if done.status.success() {
            return Ok(text(&done.stdout));
        }
        // One that was ended by a signal has said nothing.
        let said = text(&done.stderr);
        let said = Some(said.trim()).filter(|said| !said.is_empty());
        Err(said.map_or_else(|| done.status.to_string(), String::from))
    })
}

/// Show something. A window that is gone shows nothing, which stops no work.
fn show(text: &str) {
    let mut out = io::stdout();
    drop(out.write_all(text.as_bytes()).and_then(|()| out.flush()));
}

impl Host<'_> {
    /// Watch a program, with a dot for each time that it was `silent` so long.
    fn follow(&mut self, call: &Call, secret: &str, silent: Duration) -> Result<String, String> {
        let mut child = begin(call).map_err(|e| format!("{}: {e}", call.words[0]))?;
        let (tell, told) = channel();
        let lines = child.stdout.take().map(io::BufReader::new);
        std::thread::spawn(move || {
            let lines = lines.into_iter().flat_map(BufRead::lines);
            lines
                .map_while(Result::ok)
                .try_for_each(|line| tell.send(line))
        });
        let (mut kept, mut dots) = (String::new(), false);
        loop {
            let next = told.recv_timeout(silent);
            if next == Err(RecvTimeoutError::Timeout) {
                show(".");
                dots = true;
                continue;
            }
            if std::mem::take(&mut dots) {
                show("\n");
            }
            let Ok(line) = next else { break };
            match line.strip_prefix(secret) {
                Some(rest) => kept = rest.into(),
                None => self.say(&line),
            }
        }
        end(child).map(|_| kept)
    }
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
        let name = &call.words[0];
        let child = begin(call).map_err(|e| format!("{name}: {e}"))?;
        end(child).map_err(|e| format!("{name}: {e}"))
    }

    fn watch(&mut self, call: &Call, secret: &str) -> Result<String, String> {
        self.follow(call, secret, SILENT)
    }

    fn read(&mut self, path: &str) -> Result<String, String> {
        std::fs::read_to_string(path).map_err(|e| format!("{path}: {e}"))
    }

    fn say(&mut self, line: &str) {
        show(&(folded(&said(self.words, line), self.width) + "\n"));
    }

    fn ask(&mut self, question: &str) -> Result<String, String> {
        show(&(folded(&said(self.words, question), self.width) + " "));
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
    fn a_long_work_is_shown_and_its_secret_is_not() {
        let mut nobody = io::empty();
        let mut host = Host {
            answers: &mut nobody,
            words: &Language::default(),
            width: 80,
        };
        let shell = |script: &str| Call {
            words: ["sh", "-c", script].map(String::from).into(),
            input: Some(Secret::new("abc")),
        };
        let long = shell("echo Checking; sleep 0.2; echo key $(cat); echo Done");
        let quick = Duration::from_millis(20);
        assert_eq!(host.follow(&long, "key ", quick), Ok("abc".into()));
        assert_eq!(host.watch(&shell("echo Well"), "key "), Ok(String::new()));
        let why = |script: &str, host: &mut Host| host.watch(&shell(script), "key ").unwrap_err();
        assert_eq!(why("echo It broke. >&2; exit 1", &mut host), "It broke.");
        assert!(why("kill -9 $$", &mut host).contains("signal: 9"));
        let none = host.watch(&call("no-such-program"), "key ").unwrap_err();
        assert!(none.starts_with("no-such-program: "));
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

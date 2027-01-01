//! The computer this runs on: its programs, its disks and the person.

use crate::plan::{call, Call};
use crate::words::{folded, said};
use beonux_settings_core::texts::Language;
use std::fs::File;
use std::io::{self, BufRead, Write};
use std::process::{Child, Command, Stdio};
use std::sync::mpsc::{channel, RecvTimeoutError};
use std::time::Duration;

/// How long a program may be silent before a person sees that it still works.
const SILENT: Duration = Duration::from_secs(3);

/// What an installation needs from the computer.
pub trait System {
    /// Select the running system's files before the destination disk is changed.
    ///
    /// # Errors
    ///
    /// When the running image or one of its bootloaders is missing.
    fn start_files(&mut self, source: &crate::source::Source) -> Result<Vec<String>, String> {
        crate::start_files::selected(source, std::env::consts::ARCH).map_err(in_words)
    }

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
    /// Whether a person types the answers, and no file or program gives them.
    pub typed: bool,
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
    /// Throw away what was typed before a question is on the screen: nobody can have meant it as the answer.
    fn forget_early_keys(&mut self) -> Result<(), String> {
        self.run(&terminal("-g")).and_then(|before| {
            // Now also half a line can be read, and a read ends when nothing is left.
            let ready = self.run(&terminal("-icanon min 0 time 0"));
            let gone = ready.and_then(|_| {
                let keys = File::open("/dev/tty");
                keys.and_then(|mut keys| io::copy(&mut keys, &mut io::sink()))
                    .map_err(in_words)
            });
            // The terminal gets its ways back, whatever happened.
            let back = self.run(&terminal(before.trim()));
            gone.and(back).map(drop)
        })
    }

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

/// Change how the terminal treats what is typed, or ask how it does.
pub(crate) fn terminal(how: &str) -> Call {
    call(&format!("stty --file=/dev/tty {how}"))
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
        let forgotten = if self.typed {
            self.forget_early_keys()
        } else {
            Ok(())
        };
        forgotten.and_then(|()| {
            show(&(folded(&said(self.words, question), self.width) + " "));
            line(self.answers)
        })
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
            typed: false,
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
            typed: false,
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
            typed: false,
        };
        host.say("A question comes.");
        assert_eq!(host.ask("Well?"), Ok("yes".into()));
        assert!(host.ask("And now?").is_err());
        assert_eq!(line(&mut "yes\r\n".as_bytes()), Ok("yes".into()));
        assert_eq!(line(&mut "\n".as_bytes()), Ok(String::new()));
        assert!(line(&mut "".as_bytes()).is_err());
    }

    /// The other half of the next test, which starts it on a terminal of its own.
    #[test]
    #[ignore = "needs a terminal"]
    fn asks_twice_on_a_terminal() {
        let mut host = Host {
            answers: &mut io::stdin().lock(),
            words: &Language::default(),
            width: 80,
            typed: true,
        };
        // What the first question left in the program must not answer the second one.
        for number in ["first", "second"] {
            host.say("Ready");
            std::thread::sleep(Duration::from_secs(1));
            let answer = host.ask(&format!("The {number} question:")).unwrap();
            host.say(&format!("{number}={answer}."));
        }
    }

    #[cfg(target_os = "linux")]
    #[test]
    fn keys_typed_before_a_question_do_not_answer_it() {
        let own = std::env::current_exe().unwrap();
        let test = "system::tests::asks_twice_on_a_terminal";
        let line = format!("{} --exact {test} --ignored --nocapture", own.display());
        let mut child = Command::new("script")
            .args(["--quiet", "--return", "--command", &line, "/dev/null"])
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .spawn()
            .unwrap();
        let mut keys = child.stdin.take().unwrap();
        let mut shown = io::BufReader::new(child.stdout.take().unwrap());
        let mut seen = String::new();
        let mut wait = |what: &str| {
            seen.clear();
            while !seen.ends_with(what) {
                let mut one = [0];
                io::Read::read_exact(&mut shown, &mut one).expect(what);
                seen.push(one[0].into());
            }
        };
        // A whole line and half of one, both too early.
        for (question, answer) in [("first question: ", "Ada"), ("second question: ", "Grace")] {
            wait("Ready");
            keys.write_all(b"too early\nand hal").unwrap();
            wait(question);
            keys.write_all(format!("{answer}\n").as_bytes()).unwrap();
            wait(&format!("={answer}."));
        }
        assert!(child.wait().unwrap().success());
    }

    #[test]
    fn a_file_is_read_or_named() {
        let mut nobody = io::empty();
        let mut host = Host {
            answers: &mut nobody,
            words: &Language::default(),
            width: 80,
            typed: false,
        };
        assert!(host.read("/etc/hosts").is_ok());
        assert!(host.read("/no/such").unwrap_err().starts_with("/no/such: "));
    }
}

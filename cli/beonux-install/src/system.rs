//! The computer this runs on: its programs, its disks and the person.

use crate::plan::Call;
use std::fs::OpenOptions;
use std::io::{self, BufRead, Read, Write};
use std::process::{Command, Stdio};

/// What an installation needs from the computer.
pub trait System {
    /// Run a program and give what it prints.
    ///
    /// # Errors
    ///
    /// When it cannot start or does not end well: its name and what it said.
    fn run(&mut self, call: &Call) -> Result<String, String>;

    /// Unpack `image` onto `disk`, to the last byte.
    ///
    /// # Errors
    ///
    /// When the image cannot be read or the disk not be written.
    fn write(&mut self, image: &str, disk: &str) -> Result<(), String>;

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
            false => Err(format!("{name}: {}", text(&done.stderr).trim())),
        }
    })
}

/// Copy all of `from` to `to` in large pieces.
fn copy(from: &mut dyn Read, to: &mut dyn Write) -> io::Result<u64> {
    let mut piece = vec![0; 4 << 20];
    let mut all = 0;
    loop {
        let count = from.read(&mut piece)?;
        if count == 0 {
            return Ok(all);
        }
        to.write_all(&piece[..count])?;
        all += count as u64;
    }
}

/// Copy what the program `from` prints to `to`, and wait for its end.
fn pour(from: &mut Command, to: &mut dyn Write) -> io::Result<()> {
    let mut child = from.stdout(Stdio::piped()).spawn()?;
    let copied = child.stdout.take().map(|mut pipe| copy(&mut pipe, to));
    // The pipe is closed now, so the program ends even when the disk is full.
    let ended = child.wait();
    copied
        .transpose()
        .and(ended)
        .and_then(|end| match end.success() {
            true => Ok(()),
            false => Err(io::Error::other("the image is damaged")),
        })
}

/// Unpack `image` onto `disk`.
fn unpack(image: &str, disk: &str) -> io::Result<()> {
    let mut target = OpenOptions::new().write(true).open(disk)?;
    let mut zstd = Command::new("zstd");
    pour(zstd.args(["-dcq", "--", image]), &mut target).and_then(|()| target.sync_all())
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

    fn write(&mut self, image: &str, disk: &str) -> Result<(), String> {
        unpack(image, disk).map_err(|e| format!("Writing to {disk} failed: {e}."))
    }

    fn read(&mut self, path: &str) -> Result<String, String> {
        std::fs::read_to_string(path).map_err(|e| format!("{path}: {e}"))
    }

    fn say(&mut self, line: &str) {
        println!("{line}");
    }

    fn ask(&mut self, question: &str) -> Result<String, String> {
        print!("{question} ");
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
            .run(&call("no-such-program"))
            .unwrap_err()
            .starts_with("no-such-program: "));
    }

    /// A disk or a pipe that is broken.
    struct Broken;

    impl Read for Broken {
        fn read(&mut self, _: &mut [u8]) -> io::Result<usize> {
            Err(io::Error::other("broken"))
        }
    }

    impl Write for Broken {
        fn write(&mut self, _: &[u8]) -> io::Result<usize> {
            Err(io::Error::other("broken"))
        }

        fn flush(&mut self) -> io::Result<()> {
            Ok(())
        }
    }

    #[test]
    fn a_broken_disk_is_no_success() {
        assert!(copy(&mut Broken, &mut io::sink()).is_err());
        assert!(copy(&mut "text".as_bytes(), &mut Broken).is_err());
        assert!(Broken.flush().is_ok());
        assert!(pour(Command::new("cat").arg("/etc/hosts"), &mut Broken).is_err());
        assert!(pour(&mut Command::new("no-such-program"), &mut io::sink()).is_err());
    }

    #[test]
    fn a_question_ends_when_nobody_answers() {
        let mut host = Host {
            answers: &mut "yes\n".as_bytes(),
        };
        host.say("A question comes.");
        assert_eq!(host.ask("Well?"), Ok("yes".into()));
        assert!(host.ask("And now?").is_err());
        assert_eq!(line(&mut "yes\r\n".as_bytes()), Ok("yes".into()));
        assert_eq!(line(&mut "\n".as_bytes()), Ok(String::new()));
        assert!(line(&mut "".as_bytes()).is_err());
    }

    #[test]
    fn an_image_is_written_whole_or_not_well() {
        let folder = std::env::temp_dir().join(format!("beonux-install-{}", std::process::id()));
        std::fs::create_dir_all(&folder).unwrap();
        let path = |name: &str| folder.join(name).to_str().unwrap().to_string();
        let (plain, image, disk) = (path("plain"), path("image"), path("disk"));
        let bytes: Vec<u8> = (0..5_000_000_u32).map(|n| (n % 251) as u8).collect();
        std::fs::write(&plain, &bytes).unwrap();
        std::fs::write(&disk, []).unwrap();
        let mut nobody = io::empty();
        let mut host = Host {
            answers: &mut nobody,
        };
        host.run(&call(&format!("zstd -q {plain} -o {image}")))
            .unwrap();
        host.write(&image, &disk).unwrap();
        assert!(std::fs::read(&disk).unwrap() == bytes);
        assert!(host.write(&plain, &disk).unwrap_err().contains("damaged"));
        assert!(host.write(&image, &path("no/disk")).is_err());
        assert!(host.read(&path("no")).is_err());
        std::fs::write(&plain, "text").unwrap();
        assert_eq!(host.read(&plain), Ok("text".into()));
        std::fs::remove_dir_all(&folder).unwrap();
    }
}

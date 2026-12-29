//! What is asked of the computer. The tests answer in its place.

use std::fs;
use std::process::{Command, Stdio};

/// What a program answered: how it ended, and what it printed. Without a status it did not run.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct Answer {
    /// The exit status.
    pub status: Option<i32>,
    /// What it printed, without the line end.
    pub text: String,
}

/// A computer that can be asked.
pub trait Probe {
    /// The text of a file, if it can be read.
    fn read(&self, path: &str) -> Option<String>;
    /// Whether something has this name.
    fn exists(&self, path: &str) -> bool;
    /// Run a program that changes nothing, and keep what it prints.
    fn ask(&self, program: &str, words: &[&str]) -> Answer;
    /// Run a program in the terminal of the person. Returns its exit status.
    fn run(&self, program: &str, words: &[&str]) -> Option<i32>;
}

/// The computer that this program runs on.
#[derive(Debug, Default, Clone, Copy)]
pub struct Host;

impl Probe for Host {
    fn read(&self, path: &str) -> Option<String> {
        fs::read_to_string(path).ok()
    }

    fn exists(&self, path: &str) -> bool {
        fs::exists(path).unwrap_or(false)
    }

    fn ask(&self, program: &str, words: &[&str]) -> Answer {
        let ended = Command::new(program)
            .args(words)
            .stdin(Stdio::null())
            .output();
        ended.map_or_else(
            |_| Answer::default(),
            |ended| Answer {
                status: ended.status.code(),
                text: String::from_utf8_lossy(&ended.stdout)
                    .trim_end()
                    .to_string(),
            },
        )
    }

    fn run(&self, program: &str, words: &[&str]) -> Option<i32> {
        let ended = Command::new(program).args(words).status();
        ended.ok().and_then(|ended| ended.code())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_program_answers_or_did_not_run() {
        let said = Host.ask("sh", &["-c", "echo yes; exit 3"]);
        assert_eq!((said.status, said.text.as_str()), (Some(3), "yes"));
        assert_eq!(Host.ask("beonux-is-not-here", &[]), Answer::default());
        assert_eq!(Host.run("sh", &["-c", "exit 4"]), Some(4));
        assert_eq!(Host.run("beonux-is-not-here", &[]), None);
    }

    #[test]
    fn a_missing_file_is_nothing() {
        assert_eq!(Host.read("/beonux-is-not-here"), None);
        assert!(!Host.exists("/beonux-is-not-here"));
        assert!(Host.exists("/"));
    }
}

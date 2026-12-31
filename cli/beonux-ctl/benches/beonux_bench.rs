//! How long each answer of `beonux-ctl` takes, without the programs that it asks. Each one has a limit.

#![forbid(unsafe_code)]
#![warn(missing_docs)]

use beonux_ctl::cli::{Doctor, Options, State, Status};
use beonux_ctl::i18n::{fill, Locale};
use beonux_ctl::{escape_json, parse_os_release};
use std::hint::black_box;
use std::time::Instant;

/// None of them may take a tenth of a millisecond, on any computer.
const LIMIT: f64 = 100_000.0;

fn bench(name: &str, mut work: impl FnMut()) {
    let times = 20_000;
    (0..times / 10).for_each(|_| work());
    let start = Instant::now();
    (0..times).for_each(|_| work());
    let each = start.elapsed().as_nanos() as f64 / f64::from(times);
    println!("  {name:<30} {each:>9.1} ns");
    assert!(
        each < LIMIT,
        "{name} took {each:.0} ns; {LIMIT} is the limit"
    );
}

fn readers(release: &str) {
    bench("read os-release", || {
        drop(black_box(parse_os_release(black_box(release))))
    });
}

fn answers(release: &str) {
    let status = Status {
        release: release.to_string(),
        kernel: Some("6.19.0-cachyos".to_string()),
        verity: State::Active,
        apparmor: None,
        firewall: State::Unknown,
        time: State::Inactive,
        driver: None,
    };
    let ports = "udp UNCONN 0 0 127.0.0.54:53 0.0.0.0:*\n".repeat(20);
    let doctor = Doctor {
        ports: Some(ports),
        secure_boot: None,
        mise: None,
        sudo: None,
    };
    bench("read what was typed", || {
        drop(black_box(Options::parse(
            black_box(&["--lang", "fr", "--json", "status"]),
            Locale::EnGb,
        )));
    });
    bench("fill a text", || {
        drop(black_box(fill(
            Locale::JaJp.texts().locale,
            black_box(&["ja-JP", "日本語"]),
        )))
    });
    bench("escape a text", || {
        drop(black_box(escape_json(black_box("a \"quoted\"\npath\\usr"))))
    });
    bench("status as JSON", || {
        drop(black_box(status.to_json(Locale::EnGb)))
    });
    bench("doctor as JSON", || {
        drop(black_box(doctor.to_json(Locale::EnGb)))
    });
}

fn main() {
    let release =
        "PRETTY_NAME=\"Beonux 0.0.1 (Prodigy)\"\nIMAGE_ID=beonux-x86-64-v3\nIMAGE_VERSION=0.0.1\n";
    readers(release);
    answers(release);
}

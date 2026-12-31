//! Disks that a person or the program could take for each other.

use super::*;
use crate::plan::Call;

const TWINS: &str = "PATH=\"/dev/sda\" TYPE=\"disk\" SIZE=\"64000000000\" RO=\"0\" MODEL=\"Fast\" SERIAL=\"A\" TRAN=\"sata\"\n\
    PATH=\"/dev/sdb\" TYPE=\"disk\" SIZE=\"64000000000\" RO=\"0\" MODEL=\"Fast\" SERIAL=\"B\" TRAN=\"sata\"";

#[test]
fn two_disks_of_one_kind_that_changed_places_are_not_erased() {
    let changed = TWINS
        .replace("SERIAL=\"A\"", "SERIAL=\"C\"")
        .replace("SERIAL=\"B\"", "SERIAL=\"A\"");
    let mut sys = Fake::new(&["1", "two words", "two words", "ERASE", KEY]);
    sys.disks = [
        TWINS,
        changed.replace("SERIAL=\"C\"", "SERIAL=\"B\"").leak(),
    ]
    .into();
    let done = install(&mut sys, &want(None));
    assert!(done.is_err() && !sys.written(), "{done:?}");
}

#[test]
fn two_disks_of_one_kind_can_be_told_apart() {
    let mut sys = Fake::new(&[]);
    sys.disks = [TWINS].into();
    assert!(install(&mut sys, &want(None)).is_err());
    let rows: Vec<_> = sys
        .said
        .iter()
        .filter(|line| line.contains("64 GB"))
        .collect();
    let bare = |row: &str, name: &str| row[4..].replace(name, "");
    assert_ne!(
        bare(rows[0], "/dev/sda"),
        bare(rows[1], "/dev/sdb"),
        "{rows:?}"
    );
}

#[test]
fn an_outside_disk_that_is_the_only_one_is_said_to_be_outside() {
    let mut sys = Fake::new(&["two words", "two words", "no"]);
    sys.disks =
        [r#"PATH="/dev/sdb" TYPE="disk" SIZE="2000000000000" RO="0" MODEL="Photos" TRAN="usb""#]
            .into();
    assert!(install(&mut sys, &want(None)).is_err());
    assert!(
        sys.said.iter().any(|line| line.contains("USB")),
        "{:?}",
        sys.said
    );
}

#[test]
fn a_trial_keeps_the_mark_of_an_installation() {
    let mut sys = Fake::new(&[]);
    let want = Options {
        dry_run: true,
        ..want(Some("/dev/sda"))
    };
    assert_eq!(install(&mut sys, &want), Ok(()));
    assert!(!sys.ran("rm --force /run/beonux-installed"));
}

#[test]
fn nothing_that_was_put_beside_the_start_files_goes_to_the_disk() {
    let mut sys = Fake::new(&["two words", "two words", "ERASE", KEY]);
    assert_eq!(install(&mut sys, &want(Some("/dev/sda"))), Ok(()));
    let cleared = |c: &Call| {
        ["rm", "find"].contains(&c.words[0].as_str())
            && c.words
                .iter()
                .any(|w| w.contains("/start/loader/credentials"))
    };
    assert!(sys.ran.iter().any(cleared));
}

#[test]
fn a_disk_that_changes_its_place_at_the_last_moment_is_not_written() {
    // The unit looks once more, after the window has looked.
    let other = EMPTY.replace("Fast", "Photos");
    let mut sys = Fake::new(&["two words", "two words", "ERASE"]);
    sys.disks = [EMPTY, EMPTY, &*other.leak()].into();
    let why = install(&mut sys, &want(Some("/dev/sda"))).unwrap_err();
    assert!(why.contains("have changed") && !sys.written(), "{why}");
    for last in ["gone", ""] {
        let mut sys = Fake::new(&["two words", "two words", "ERASE"]);
        sys.disks = [EMPTY, EMPTY, last].into();
        assert!(install(&mut sys, &want(Some("/dev/sda"))).is_err() && !sys.written());
    }
}

#[test]
fn a_person_reads_what_is_on_a_disk_before_it_is_erased() {
    let told = EMPTY.to_owned()
        + "\nPATH=\"/dev/sda1\" PKNAME=\"/dev/sda\" TYPE=\"part\" RO=\"0\" LABEL=\"Holidays\"\n\
            PATH=\"/dev/sda2\" PKNAME=\"/dev/sda\" TYPE=\"part\" RO=\"0\" LABEL=\"Work\"";
    let mut sys = Fake::new(&["two words", "two words", "no"]);
    sys.disks = [&*told.leak()].into();
    assert!(install(&mut sys, &want(None)).is_err());
    let line = "Everything on /dev/sda (Fast · “Holidays” · “Work”, 64 GB) will be erased.";
    assert!(sys.said.iter().any(|said| said == line), "{:?}", sys.said);
}

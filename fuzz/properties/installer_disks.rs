//! Whatever a disk calls itself, only a free, whole and large one is offered.

use beonux_install::disk;

/// Stops when it is not so.
pub fn holds(text: &str) {
    let all = disk::parse(text);
    for d in disk::usable(&all) {
        assert!(d.kind == "disk" && !d.read_only && !d.mounted && d.bytes >= disk::LEAST);
    }
    if let Ok(part) = disk::root(text, "/dev/sda") {
        assert!(part.starts_with("/dev/sda"));
    }
}

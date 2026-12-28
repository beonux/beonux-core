#![no_main]
use beonux_install::disk;
use libfuzzer_sys::fuzz_target;

// Whatever a disk calls itself, only a free, whole and large one is offered.
fuzz_target!(|data: &[u8]| {
    if let Ok(text) = std::str::from_utf8(data) {
        let all = disk::parse(text);
        for d in disk::usable(&all) {
            assert!(d.kind == "disk" && !d.read_only && !d.mounted && d.bytes >= disk::LEAST);
        }
        if let Ok(part) = disk::root(text, "/dev/sda") {
            assert!(part.path.starts_with("/dev/sda"));
        }
    }
});

//! What remains on the new start partition after the installer finishes.
use crate::{plan, source::Source};
use std::fs;
use std::path::Path;
use std::process::Command;

fn put(at: &Path, file: &str, data: &str) {
    let path = at.join(file);
    fs::create_dir_all(path.parent().unwrap()).unwrap();
    fs::write(path, data).unwrap();
}

fn finish_on_folder(steps: Vec<plan::Call>, to: &Path, menus: &[&str]) {
    for step in steps {
        let program = step.words[0].as_str();
        let args: Vec<_> = step.words[1..]
            .iter()
            .map(|arg| arg.replace("/run/beonux-install/start", to.to_str().unwrap()))
            .collect();
        match program {
            "mount" | "umount" => continue,
            "bootctl" => {
                for file in menus {
                    put(to, file, "menu from bootctl");
                }
            }
            "tee" => fs::write(&args[0], step.input.unwrap().reveal()).unwrap(),
            "mkdir" | "cp" => {
                assert!(
                    Command::new(program)
                        .args(&args)
                        .output()
                        .unwrap()
                        .status
                        .success(),
                    "{args:?}"
                );
            }
            other => panic!("unexpected command {other}"),
        }
    }
}

#[test]
fn the_installed_disk_has_only_its_own_boot_files() {
    let temp = std::env::temp_dir().join(format!("beonux-esp-{}", std::process::id()));
    fs::create_dir(&temp).unwrap();
    let from = temp.join("stick");
    let to = temp.join("disk");
    let system = Source {
        name: "beonux-v3_0.0.1".into(),
        start: from.to_str().unwrap().into(),
        hash: String::new(),
    };
    let kept = [
        "EFI/BOOT/BOOTX64.EFI",
        "EFI/systemd/systemd-bootx64.efi",
        "EFI/BOOT/BOOTIA32.EFI",
        "EFI/systemd/systemd-bootia32.efi",
        "EFI/Linux/beonux-v3_0.0.1+2-1.efi",
        "loader/loader.conf",
        "loader/entries.srel",
        "beonux/mac-files/brcmfmac4355c1-pcie.apple,hawaii.bin",
    ];
    let left = [
        "EFI/Linux/beonux-v3_0.0.2.efi",
        "EFI/Linux/beonux-v3_0x0.1.efi",
        "EFI/Linux/beonux-v3_0.0.1+3/other.efi",
        "EFI/BOOT/other.efi",
        "EFI/BOOT/BOOTX64.EFI.d/other.efi",
        "EFI/other/other.efi",
        "EFI/Linux/beonux-v3_0.0.1.efi.extra.d/note",
        "EFI/systemd/drivers/packing-list.txt",
        "loader/addons/notes",
        "loader/entries/spare.conf",
        "loader/credentials/old",
        "loader/random-seed",
        "loader/boot-secret-mixin",
        "beonux/mac-files/notes",
        "beonux/mac-files.previous/brcm-from-last-copy.bin",
        "beonux/mac-files.new/brcm-unfinished.bin",
        "beonux/mac-files/subfolder/brcmbt-test.bin",
        "readme.txt",
    ];
    for file in kept.iter().chain(&left) {
        put(&from, file, file);
    }
    let files = crate::start_files::selected(&system, "x86_64").unwrap();
    let steps = plan::start("unused", &system, "XKBLAYOUT=fr\n", &files);
    finish_on_folder(steps, &to, &kept[..2]);
    for file in kept {
        assert_eq!(fs::read_to_string(to.join(file)).unwrap(), file);
    }
    let extras: Vec<_> = left.iter().filter(|file| to.join(file).exists()).collect();
    let layout = fs::read_to_string(to.join("loader/credentials/beonux-keyboard.cred")).unwrap();
    fs::remove_dir_all(temp).unwrap();
    assert_eq!(layout, "XKBLAYOUT=fr\n");
    assert!(
        extras.is_empty(),
        "unexpected files on the installed disk: {extras:?}"
    );
}

#[test]
fn an_arm_disk_gets_its_own_menus_and_needs_one_running_image() {
    use crate::start_files::selected;
    use std::io::ErrorKind;
    let root = std::env::temp_dir().join(format!("beonux-arm-esp-{}", std::process::id()));
    fs::create_dir(&root).unwrap();
    let system = Source {
        name: "beonux_1".into(),
        start: root.to_str().unwrap().into(),
        hash: String::new(),
    };
    let arm_error = || selected(&system, "aarch64").unwrap_err().kind();
    let image = "EFI/Linux/beonux_1.efi";
    let fallback = "EFI/BOOT/BOOTAA64.EFI";
    let menu = "EFI/systemd/systemd-bootaa64.efi";
    let mut input = std::io::empty();
    let mut host = crate::system::Host {
        answers: &mut input,
        words: &crate::words::of("C"),
        width: 0,
        typed: false,
    };
    assert!(crate::System::start_files(&mut host, &system).is_err());
    assert_eq!(
        selected(&system, "unknown").unwrap_err().kind(),
        ErrorKind::Unsupported
    );
    assert_eq!(arm_error(), ErrorKind::NotFound);
    fs::create_dir_all(root.join("EFI/Linux")).unwrap();
    assert_eq!(arm_error(), ErrorKind::NotFound);
    put(&root, image, "kernel");
    put(&root, "EFI/BOOT", "file instead of directory");
    assert_eq!(arm_error(), ErrorKind::NotADirectory);
    fs::remove_file(root.join("EFI/BOOT")).unwrap();
    put(&root, fallback, "menu");
    assert_eq!(arm_error(), ErrorKind::NotFound);
    put(&root, menu, "menu");
    assert_eq!(
        selected(&system, "aarch64").unwrap(),
        [image, fallback, menu]
    );
    let backup = "beonux/mac-files.previous/brcmfmac4355c1-pcie.apple,hawaii.bin";
    put(&root, backup, "last complete set");
    put(&root, "beonux/mac-files.new/brcm-unfinished.bin", "partial");
    assert_eq!(
        selected(&system, "aarch64").unwrap(),
        [image, fallback, menu, backup]
    );
    assert!(selected(&system, "x86_64").is_err());
    put(&root, "loader", "file instead of directory");
    assert_eq!(arm_error(), ErrorKind::NotADirectory);
    fs::remove_file(root.join("loader")).unwrap();
    put(&root, "beonux/mac-files", "file instead of directory");
    assert_eq!(arm_error(), ErrorKind::NotADirectory);
    put(&root, "EFI/Linux/beonux_1+1.efi", "other");
    assert_eq!(arm_error(), ErrorKind::InvalidData);
    fs::remove_dir_all(root).unwrap();
}

#[test]
fn an_incomplete_directory_listing_stops_the_copy() {
    use super::regular_name;
    use std::io::{self, ErrorKind};
    let denied = Err(io::Error::from(ErrorKind::PermissionDenied));
    assert_eq!(
        regular_name(denied).unwrap_err().kind(),
        ErrorKind::PermissionDenied
    );
    let root = std::env::temp_dir().join(format!("beonux-gone-esp-{}", std::process::id()));
    fs::create_dir(&root).unwrap();
    put(&root, "file", "read once");
    let entry = fs::read_dir(&root).unwrap().next().unwrap();
    fs::remove_dir_all(&root).unwrap();
    assert_eq!(regular_name(entry).unwrap_err().kind(), ErrorKind::NotFound);
}

//! Select the files of the running system that belong on a fresh EFI partition.

use crate::source::Source;
use std::fs;
use std::io::{self, ErrorKind};
use std::path::Path;

fn regular(path: &Path) -> io::Result<bool> {
    match fs::symlink_metadata(path) {
        Ok(info) => Ok(info.is_file()),
        Err(e) if e.kind() == ErrorKind::NotFound => Ok(false),
        Err(e) => Err(e),
    }
}

fn counter(text: &str) -> bool {
    let digits = |s: &str| !s.is_empty() && s.bytes().all(|b| b.is_ascii_digit());
    text.split_once('-')
        .map_or_else(|| digits(text), |(left, done)| digits(left) && digits(done))
}

fn running(file: &str, name: &str) -> bool {
    let Some(tail) = file.strip_suffix(".efi").and_then(|s| s.strip_prefix(name)) else {
        return false;
    };
    tail.is_empty() || tail.strip_prefix('+').is_some_and(counter)
}

// A directory can disappear or become unreadable between opening it and copying its files.
fn regular_name(entry: io::Result<fs::DirEntry>) -> io::Result<Option<std::ffi::OsString>> {
    let entry = entry?;
    let info = fs::symlink_metadata(entry.path())?;
    Ok(info.is_file().then(|| entry.file_name()))
}

fn regular_names(entries: fs::ReadDir) -> io::Result<Vec<std::ffi::OsString>> {
    entries
        .map(regular_name)
        .filter_map(Result::transpose)
        .collect()
}

fn system_image(root: &Path, name: &str) -> io::Result<String> {
    let mut image = None;
    for file in fs::read_dir(root.join("EFI/Linux")).and_then(regular_names)? {
        let file = file.to_string_lossy();
        if running(&file, name) {
            if image.is_some() {
                return Err(io::Error::new(
                    ErrorKind::InvalidData,
                    format!("EFI/Linux: {name} (multiple)"),
                ));
            }
            image = Some(format!("EFI/Linux/{file}"));
        }
    }
    image.ok_or_else(|| io::Error::new(ErrorKind::NotFound, format!("EFI/Linux/{name}.efi")))
}

fn mac_files(root: &Path, files: &mut Vec<String>) -> io::Result<()> {
    // A Mac can lose power after saving the old complete set and before publishing the new one.
    for folder in ["beonux/mac-files", "beonux/mac-files.previous"] {
        let entries = match fs::read_dir(root.join(folder)) {
            Ok(entries) => entries,
            Err(e) if e.kind() == ErrorKind::NotFound => continue,
            Err(e) => return Err(e),
        };
        return regular_names(entries).map(|names| {
            for file in names {
                let name = file.to_string_lossy();
                if name.is_ascii() && name.starts_with("brcm") {
                    files.push(format!("{folder}/{name}"));
                }
            }
        });
    }
    Ok(())
}

// An optional file may be absent, but a directory read error still stops the install.
fn optional_files(root: &Path, paths: &[&str], files: &mut Vec<String>) -> io::Result<()> {
    for &path in paths {
        if regular(&root.join(path))? {
            files.push(path.to_owned());
        }
    }
    Ok(())
}

fn required_menus(root: &Path, menus: [&str; 2], files: &mut Vec<String>) -> io::Result<()> {
    for path in menus {
        if !regular(&root.join(path))? {
            return Err(io::Error::new(ErrorKind::NotFound, path));
        }
        files.push(path.into());
    }
    Ok(())
}

/// Find the signed menus for the firmware architecture and the running image.
/// The boot counter in the file name may have changed since firmware started it.
///
/// # Errors
///
/// Returns the missing path or filesystem error before the installer divides the disk.
pub(crate) fn selected(system: &Source, arch: &str) -> io::Result<Vec<String>> {
    let (fallback, menu) = match arch {
        "x86_64" => ("EFI/BOOT/BOOTX64.EFI", "EFI/systemd/systemd-bootx64.efi"),
        "aarch64" => ("EFI/BOOT/BOOTAA64.EFI", "EFI/systemd/systemd-bootaa64.efi"),
        _ => return Err(io::Error::new(ErrorKind::Unsupported, arch.to_owned())),
    };
    let root = Path::new(&system.start);
    let mut files = vec![system_image(root, &system.name)?];
    required_menus(root, [fallback, menu], &mut files)?;
    let mut optional = vec!["loader/loader.conf", "loader/entries.srel"];
    if arch == "x86_64" {
        optional.extend(["EFI/BOOT/BOOTIA32.EFI", "EFI/systemd/systemd-bootia32.efi"]);
    }
    optional_files(root, &optional, &mut files)?;
    mac_files(root, &mut files)?;
    Ok(files)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn an_image_name_has_only_an_optional_boot_counter() {
        for tail in ["", "+1", "+2-1"] {
            assert!(running(&format!("beonux_1{tail}.efi"), "beonux_1"));
        }
        for tail in ["0", "+", "+-1", "+2-b", "+1-2-3", "+saved"] {
            assert!(!running(&format!("beonux_1{tail}.efi"), "beonux_1"));
        }
    }
}

#[cfg(test)]
#[path = "start_files_tests.rs"]
mod directory_tests;

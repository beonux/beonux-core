//! Which disk may be erased.

/// The least a disk must hold: two copies of the system and room for a person.
pub const LEAST: u64 = 30 << 30;

/// The type that marks the partition a person writes to, on x86-64.
pub const ROOT: &str = "4f68bce3-e8cd-4db1-96e7-fbcaf984b709";

/// A disk, or a part of one, as `lsblk` tells it.
#[derive(Debug, Clone, PartialEq, Eq, Default)]
pub struct Disk {
    /// Its path, such as `/dev/nvme0n1`.
    pub path: String,
    /// The path of what it is a part of; empty for a whole disk.
    pub parent: String,
    /// `disk`, `part`, `crypt` and so on.
    pub kind: String,
    /// How much it holds, in bytes.
    pub bytes: u64,
    /// It cannot be written to.
    pub read_only: bool,
    /// Something of it is in use now, as a folder or as swap.
    pub mounted: bool,
    /// What its maker calls it.
    pub model: String,
}

/// The arguments for `lsblk` that [`parse`] reads the answer of.
pub const LIST: [&str; 5] = [
    "--pairs",
    "--bytes",
    "--paths",
    "--output",
    "PATH,PKNAME,TYPE,SIZE,RO,MOUNTPOINTS,MODEL",
];

/// The value of `name` in a line such as `PATH="/dev/sda" SIZE="12"`.
fn value<'a>(line: &'a str, name: &str) -> &'a str {
    let start = format!("{name}=\"");
    let mut parts = line.split(&start);
    // Only a name at the start or after a space is one; another value may hold it.
    let before = parts.next().unwrap_or("");
    let rest = parts
        .next()
        .filter(|_| before.is_empty() || before.ends_with(' '));
    rest.and_then(|rest| rest.split('"').next()).unwrap_or("")
}

/// Read what `lsblk` says with [`LIST`].
#[must_use]
pub fn parse(text: &str) -> Vec<Disk> {
    let read = |line: &str| Disk {
        path: value(line, "PATH").into(),
        parent: value(line, "PKNAME").into(),
        kind: value(line, "TYPE").into(),
        // What cannot be read counts as nothing, and is then too small.
        bytes: value(line, "SIZE").parse().unwrap_or(0),
        read_only: value(line, "RO") != "0",
        mounted: !value(line, "MOUNTPOINTS").is_empty(),
        model: value(line, "MODEL").trim().into(),
    };
    text.lines()
        .map(read)
        .filter(|d| !d.path.is_empty())
        .collect()
}

/// Whether anything of the disk at `path` is in use: itself, a part of it, or
/// what is built on one.
fn in_use(all: &[Disk], path: &str) -> bool {
    let mut held = vec![path];
    let mut at = 0;
    while at < held.len() {
        let parts = all.iter().filter(|d| d.parent == held[at]);
        let fresh: Vec<_> = parts
            .map(|d| d.path.as_str())
            .filter(|p| !held.contains(p))
            .collect();
        held.extend(fresh);
        at += 1;
    }
    all.iter()
        .any(|d| d.mounted && held.contains(&d.path.as_str()))
}

/// Whether a disk may be erased. When in doubt the answer is no.
#[must_use]
pub const fn may_erase(
    whole: bool,
    read_only: bool,
    in_use: bool,
    bytes: u64,
    needed: u64,
) -> bool {
    whole & !read_only & !in_use & (bytes >= needed)
}

/// The disks that may be erased.
#[must_use]
pub fn usable(all: &[Disk]) -> Vec<&Disk> {
    let fits = |d: &&Disk| {
        may_erase(
            d.kind == "disk",
            d.read_only,
            in_use(all, &d.path),
            d.bytes,
            LEAST,
        )
    };
    all.iter().filter(fits).collect()
}

/// The disk at `path`, if it may be erased.
///
/// # Errors
///
/// Why it may not, in words for a person.
pub fn choose<'a>(all: &'a [Disk], path: &str) -> Result<&'a Disk, String> {
    if let Some(disk) = usable(all).into_iter().find(|d| d.path == path) {
        return Ok(disk);
    }
    let why = match all.iter().find(|d| d.path == path) {
        None => "is not a disk of this computer",
        Some(d) if d.kind != "disk" => "is only a part of a disk",
        Some(d) if d.read_only => "cannot be written to",
        Some(d) if d.bytes < LEAST => "is smaller than 30 GB",
        Some(_) => "is in use now",
    };
    Err(format!("{path} {why}. Nothing was changed."))
}

/// A partition: its path and its number.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Part {
    /// Its path, such as `/dev/nvme0n1p8`.
    pub path: String,
    /// Its number, such as 8.
    pub number: u32,
}

/// The partition that a person writes to, in what `sfdisk --dump` says of the
/// disk at `disk`.
///
/// # Errors
///
/// When there is none, or more than one.
pub fn root(table: &str, disk: &str) -> Result<Part, String> {
    let read = |line: &str| {
        let (path, rest) = line.split_once(" : ")?;
        let kind = rest
            .split(',')
            .find_map(|word| word.trim().strip_prefix("type="))?;
        // `/dev/sda8` or `/dev/nvme0n1p8`.
        let end = path.trim().strip_prefix(disk)?;
        let number = end.strip_prefix('p').unwrap_or(end).parse().ok()?;
        kind.eq_ignore_ascii_case(ROOT).then(|| Part {
            path: path.trim().into(),
            number,
        })
    };
    let mut found = table.lines().filter_map(read);
    match (found.next(), found.next()) {
        (Some(only), None) => Ok(only),
        _ => Err(format!(
            "The system on {disk} has no single partition for your files."
        )),
    }
}

/// A size as people read it.
#[must_use]
pub fn size(bytes: u64) -> String {
    format!("{} GB", bytes / 1_000_000_000)
}

#[cfg(test)]
mod tests {
    use super::*;

    const TOLD: &str = r#"PATH="/dev/sda" PKNAME="" TYPE="disk" SIZE="64000000000" RO="0" MOUNTPOINTS="" MODEL="USB PATH=x "
PATH="/dev/sda1" PKNAME="/dev/sda" TYPE="part" SIZE="1000" RO="0" MOUNTPOINTS="/run/live" MODEL=""
PATH="/dev/nvme0n1" PKNAME="" TYPE="disk" SIZE="1000204886016" RO="0" MOUNTPOINTS="" MODEL="Fast 1TB"
PATH="/dev/nvme0n1p1" PKNAME="/dev/nvme0n1" TYPE="part" SIZE="1000" RO="0" MOUNTPOINTS="" MODEL=""
PATH="/dev/sdb" PKNAME="" TYPE="disk" SIZE="64000000000" RO="1" MOUNTPOINTS="" MODEL=""
PATH="/dev/sdc" PKNAME="" TYPE="disk" SIZE="8000000000" RO="0" MOUNTPOINTS="" MODEL=""
PATH="/dev/sdd" PKNAME="" TYPE="disk" SIZE="64000000000" RO="0" MOUNTPOINTS="" MODEL=""
PATH="/dev/sdd1" PKNAME="/dev/sdd" TYPE="part" SIZE="63000000000" RO="0" MOUNTPOINTS="" MODEL=""
PATH="/dev/mapper/home" PKNAME="/dev/sdd1" TYPE="crypt" SIZE="63000000000" RO="0" MOUNTPOINTS="/home" MODEL=""
something else
"#;

    #[test]
    fn only_a_free_whole_disk_may_be_erased() {
        let all = parse(TOLD);
        assert_eq!(all.len(), 9);
        let paths: Vec<_> = usable(&all).iter().map(|d| d.path.as_str()).collect();
        assert_eq!(paths, ["/dev/nvme0n1"]);
        assert_eq!(choose(&all, "/dev/nvme0n1").unwrap().model, "Fast 1TB");
        for (path, why) in [
            ("/dev/sda", "is in use now"),
            ("/dev/sda1", "is only a part of a disk"),
            ("/dev/sdb", "cannot be written to"),
            ("/dev/sdc", "is smaller than 30 GB"),
            ("/dev/sdd", "is in use now"),
            ("/dev/sdx", "is not a disk of this computer"),
        ] {
            assert_eq!(
                choose(&all, path),
                Err(format!("{path} {why}. Nothing was changed."))
            );
        }
    }

    #[test]
    fn every_doubt_keeps_the_disk() {
        assert!(may_erase(true, false, false, LEAST, LEAST));
        assert!(!may_erase(false, false, false, LEAST, LEAST));
        assert!(!may_erase(true, true, false, LEAST, LEAST));
        assert!(!may_erase(true, false, true, LEAST, LEAST));
        assert!(!may_erase(true, false, false, LEAST - 1, LEAST));
        // A line that says less than it should.
        let all = parse("PATH=\"/dev/sda\" TYPE=\"disk\"");
        assert!(all[0].read_only && all[0].bytes == 0);
        assert!(usable(&all).is_empty());
    }

    #[test]
    fn the_partition_for_a_person_is_found_once() {
        let table = |disk: &str| {
            format!(
                "label: gpt\ndevice: {disk}\n\n\
                 {disk}1 : start=        2048, size=      131072, type=C12A7328-F81F-11D2-BA4B-00A0C93EC93B, uuid=1\n\
                 {disk}8 : start=      133120, size=      262144, type=4F68BCE3-E8CD-4DB1-96E7-FBCAF984B709, uuid=2, name=\"root\"\n"
            )
        };
        let part = |path: &str| {
            Ok(Part {
                path: path.into(),
                number: 8,
            })
        };
        assert_eq!(root(&table("/dev/sda"), "/dev/sda"), part("/dev/sda8"));
        assert_eq!(
            root(&table("/dev/nvme0n1p"), "/dev/nvme0n1"),
            part("/dev/nvme0n1p8")
        );
        for table in [
            String::new(),
            table("/dev/sdb"),
            table("/dev/sda-part"),
            table("/dev/sda").replace(", type=", ", kind="),
            table("/dev/sda").replace("C12A7328-F81F-11D2-BA4B-00A0C93EC93B", ROOT),
        ] {
            assert!(root(&table, "/dev/sda").is_err(), "{table}");
        }
        assert_eq!(size(1_000_204_886_016), "1000 GB");
    }
}

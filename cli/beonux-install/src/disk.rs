//! Which disk may be erased.

use beonux_decisions::may_erase;

/// The least a disk must hold: two copies of the system and room for a person.
pub const LEAST: u64 = 30_000_000_000;

/// The discoverable root partition type written by repart on the native system.
pub const ROOT: &str = if cfg!(target_arch = "aarch64") {
    "b921b045-1df0-41c3-af44-4c6f280d3fae"
} else {
    "4f68bce3-e8cd-4db1-96e7-fbcaf984b709"
};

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
    /// The number that its maker gave this one. Two of a kind differ in it.
    pub serial: String,
    /// How it is connected, such as `usb` or `nvme`.
    pub way: String,
    /// The partition table identifier. An exact copy carries the same one.
    pub table_id: String,
    /// The name that somebody gave to what lies on it.
    pub label: String,
}

impl Disk {
    /// It hangs on a cable outside, where backups are kept too.
    #[must_use]
    pub fn is_outside(&self) -> bool {
        self.way == "usb"
    }

    /// What tells it from every other disk: its path is not enough, for that
    /// can belong to another one after a cable was pulled.
    #[must_use]
    pub fn identity(&self) -> String {
        format!("{} {} {}", self.bytes, self.serial, self.model)
    }
}

/// The arguments for `lsblk` that [`parse`] reads the answer of.
pub const LIST: [&str; 5] = [
    "--pairs",
    "--bytes",
    "--paths",
    "--output",
    "PATH,PKNAME,TYPE,SIZE,RO,MOUNTPOINTS,MODEL,SERIAL,WWN,TRAN,LABEL,PTUUID",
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
        serial: match value(line, "SERIAL").trim() {
            "" => value(line, "WWN").into(),
            serial => serial.into(),
        },
        way: value(line, "TRAN").into(),
        table_id: value(line, "PTUUID").to_ascii_lowercase(),
        label: value(line, "LABEL").trim().into(),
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

/// Whether another disk with this partition table identifier is in use.
fn has_mounted_copy(all: &[Disk], disk: &Disk) -> bool {
    !disk.table_id.is_empty()
        && all.iter().any(|other| {
            other.kind == "disk"
                && other.path != disk.path
                && other.table_id == disk.table_id
                && in_use(all, &other.path)
        })
}

/// Whether the writer may use this whole disk now.
fn available(all: &[Disk], disk: &Disk) -> bool {
    may_erase(
        disk.kind == "disk",
        disk.read_only,
        in_use(all, &disk.path) || has_mounted_copy(all, disk),
        disk.bytes,
        LEAST,
    )
}

/// The disks that may be erased, those inside the computer first.
#[must_use]
pub fn usable(all: &[Disk]) -> Vec<&Disk> {
    let mut usable: Vec<_> = all.iter().filter(|disk| available(all, disk)).collect();
    usable.sort_by_key(|disk| disk.is_outside());
    usable
}

/// The names that somebody gave to what lies on the disk, the first three.
fn labels(all: &[Disk], disk: &Disk) -> Vec<String> {
    let mine = |d: &&Disk| d.path == disk.path || d.parent == disk.path;
    let labels = all.iter().filter(mine).map(|d| d.label.replace(',', " "));
    let named = labels.filter(|label| !label.is_empty());
    named.take(3).map(|label| format!("“{label}”")).collect()
}

/// By what else than its size a person can know the disk: its name, that it is
/// outside, its number when another one looks the same, and what lies on it.
/// These words are the same in every language.
#[must_use]
pub fn marks(all: &[Disk], disk: &Disk) -> String {
    let like = |d: &&Disk| (d.bytes, &d.model, &d.kind) == (disk.bytes, &disk.model, &disk.kind);
    let twins = all.iter().filter(like).count() > 1;
    let mut words = vec![disk.model.clone()];
    words.extend(disk.is_outside().then(|| "USB".into()));
    words.extend((twins && !disk.serial.is_empty()).then(|| format!("SN {}", disk.serial)));
    words.extend(labels(all, disk));
    words.retain(|word| !word.is_empty());
    words.join(" · ")
}

/// The disk at `path`, if it may be erased.
///
/// # Errors
///
/// Why it may not, in words for a person.
pub fn choose<'a>(all: &'a [Disk], path: &str) -> Result<&'a Disk, String> {
    let disk = all
        .iter()
        .find(|d| d.path == path)
        .ok_or_else(|| refused(path, "is not a disk of this computer"))?;
    if available(all, disk) {
        return Ok(disk);
    }
    let why = if disk.kind != "disk" {
        "is only a part of a disk"
    } else if disk.read_only {
        "cannot be written to"
    } else if disk.bytes < LEAST {
        "is smaller than 30 GB"
    } else if has_mounted_copy(all, disk) {
        "has the same disk identifier as a disk in use"
    } else {
        IN_USE
    };
    Err(refused(path, why))
}

/// Why a disk may not be erased, when something of it is in use.
pub(crate) const IN_USE: &str = "is in use now";

/// Say why the disk at `path` is left as it is.
pub(crate) fn refused(path: &str, why: &str) -> String {
    format!("{path} {why}. Nothing was changed.")
}

/// The partition that a person writes to, in what `sfdisk --dump` says of the
/// disk at `disk`.
///
/// # Errors
///
/// When there is none, or more than one.
pub fn root(table: &str, disk: &str) -> Result<String, String> {
    part(table, disk, "type", ROOT)
        .ok_or_else(|| format!("The system on {disk} has no single partition for your files."))
}

/// The one partition whose `key`, such as `type` or `uuid`, is this one, or
/// none when there are more.
pub(crate) fn part(table: &str, disk: &str, key: &str, wanted: &str) -> Option<String> {
    let read = |line: &str| {
        let (path, rest) = line.split_once(" : ")?;
        let words = rest
            .split(',')
            .filter_map(|word| word.trim().split_once('='));
        let (_, value) = words.into_iter().find(|(name, _)| *name == key)?;
        // `/dev/sda8` or `/dev/nvme0n1p8`.
        let end = path.trim().strip_prefix(disk)?;
        let number = end.strip_prefix('p').unwrap_or(end);
        let is = value.eq_ignore_ascii_case(wanted) && number.parse::<u32>().is_ok();
        is.then(|| path.trim().to_string())
    };
    let mut found = table.lines().filter_map(read);
    found.next().filter(|_| found.next().is_none())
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
    fn a_disk_sold_as_32_gb_is_large_enough() {
        // Makers count in thousands: some 32 GB disks hold a little less.
        let told = |bytes: u64| {
            format!("PATH=\"/dev/sda\" TYPE=\"disk\" SIZE=\"{bytes}\" RO=\"0\" MOUNTPOINTS=\"\"")
        };
        for (bytes, fits) in [
            (32_000_000_000, true),
            (31_268_536_320, true),
            (30_000_000_000, true),
            (29_999_999_999, false),
        ] {
            assert_eq!(usable(&parse(&told(bytes))).len() == 1, fits, "{bytes}");
        }
    }

    #[test]
    fn every_doubt_keeps_the_disk() {
        // A line that says less than it should.
        let all = parse("PATH=\"/dev/sda\" TYPE=\"disk\"");
        assert!(all[0].read_only && all[0].bytes == 0);
        assert!(usable(&all).is_empty());
    }

    #[test]
    fn the_installer_selects_the_root_for_its_processor() {
        let tables = [
            ("x86_64", "4F68BCE3-E8CD-4DB1-96E7-FBCAF984B709"),
            ("aarch64", "B921B045-1DF0-41C3-AF44-4C6F280D3FAE"),
        ];
        for (processor, kind) in tables {
            let table = format!("/dev/vda8 : start=2048, type={kind}, uuid=2");
            assert_eq!(
                root(&table, "/dev/vda").is_ok(),
                processor == std::env::consts::ARCH
            );
        }
    }

    #[test]
    fn the_partition_for_a_person_is_found_once() {
        let table = |disk: &str| {
            format!(
                "label: gpt\ndevice: {disk}\n\n\
                 {disk}1 : start=        2048, size=      131072, type=C12A7328-F81F-11D2-BA4B-00A0C93EC93B, uuid=1\n\
                 {disk}8 : start=      133120, size=      262144, type={ROOT}, uuid=2, name=\"root\"\n"
            )
        };
        assert_eq!(root(&table("/dev/sda"), "/dev/sda"), Ok("/dev/sda8".into()));
        assert_eq!(
            root(&table("/dev/nvme0n1p"), "/dev/nvme0n1"),
            Ok("/dev/nvme0n1p8".into())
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

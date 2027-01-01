//! The system that is running now: what an installation copies.

/// What must be known of the running system to copy it.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Source {
    /// The hash over all of `/usr`, which the signature of Beonux covers.
    pub hash: String,
    /// The folder with the files that a computer starts from, such as `/efi`.
    pub start: String,
    /// The name of the start file, without the count of its tries and its end.
    pub name: String,
}

/// The hash of `/usr` in the words that the kernel was started with.
///
/// # Errors
///
/// When there is none. Then this is not a Beonux that protects itself.
pub fn hash(words: &str) -> Result<String, String> {
    let found = words
        .split_whitespace()
        .find_map(|w| w.strip_prefix("usrhash="));
    let is = |hash: &&str| hash.len() == 64 && hash.bytes().all(|b| b.is_ascii_hexdigit());
    found.filter(is).map(str::to_lowercase).ok_or_else(|| {
        "This is not a system that Beonux can be installed from. Start the USB stick of Beonux."
            .into()
    })
}

/// The name of a start file, from its path: `beonux-v3_0.0.1` for
/// `/efi/EFI/Linux/beonux-v3_0.0.1+3-0.efi`.
///
/// # Errors
///
/// When it is not the name of a version of Beonux.
pub fn name(path: &str) -> Result<String, String> {
    let file = path.trim().rsplit('/').next().unwrap_or("");
    let whole = file.strip_suffix(".efi").unwrap_or("");
    let name = whole.split('+').next().unwrap_or("");
    let plain = |b: u8| b.is_ascii_alphanumeric() || matches!(b, b'.' | b'_' | b'-');
    if name.starts_with("beonux") && name.bytes().all(plain) {
        return Ok(name.into());
    }
    Err(format!("The start file {file:?} is not one of Beonux."))
}

impl Source {
    /// The numbers of the two partitions that belong to this hash: the first
    /// half of it is the system's, the second half that of its hashes.
    #[must_use]
    pub fn parts(&self) -> (String, String) {
        let number = |h: &str| {
            let ends = [0, 8, 12, 16, 20, 32];
            let parts: Vec<_> = ends.windows(2).map(|w| &h[w[0]..w[1]]).collect();
            parts.join("-")
        };
        (number(&self.hash[..32]), number(&self.hash[32..]))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const HASH: &str = "0123456789ABCDEF0123456789abcdeffedcba9876543210fedcba9876543210";

    #[test]
    fn the_hash_is_whole_or_refused() {
        let words = format!("root=gpt-auto usrhash={HASH} quiet\n");
        assert_eq!(hash(&words), Ok(HASH.to_lowercase()));
        let short = format!("usrhash={}", &HASH[1..]);
        let odd = format!("usrhash={}x", &HASH[1..]);
        for words in ["", "quiet", "usrhash=", &short, &odd] {
            assert!(hash(words).unwrap_err().contains("USB stick"), "{words}");
        }
    }

    #[test]
    fn a_partition_has_half_of_the_hash_as_its_number() {
        let system = Source {
            hash: HASH.to_lowercase(),
            start: String::new(),
            name: String::new(),
        };
        let (data, hashes) = system.parts();
        assert_eq!(data, "01234567-89ab-cdef-0123-456789abcdef");
        assert_eq!(hashes, "fedcba98-7654-3210-fedc-ba9876543210");
    }

    #[test]
    fn the_name_leaves_out_how_often_it_was_tried() {
        for file in ["", "+3", "+2-1"] {
            let path = format!("/efi/EFI/Linux/beonux-v3_0.0.1-dev.9{file}.efi\n");
            assert_eq!(name(&path).as_deref(), Ok("beonux-v3_0.0.1-dev.9"));
        }
        for path in [
            "",
            "/efi/EFI/Linux/other.efi",
            "beonux",
            "beonux *.efi",
            "beonux*.efi",
        ] {
            assert!(name(path).is_err(), "{path}");
        }
    }
}

//! Which image of the signed list goes on the disk.

/// An image of the list: its checksum and its name.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Image {
    /// The SHA-256 checksum: its first and its last 128 bits.
    pub sum: (u128, u128),
    /// How many images of the list fit. Only one may be installed.
    pub entries: u32,
    /// The name of the file, without a folder.
    pub name: String,
}

/// Whether `text` is a version, such as `0.0.1` or `0.0.1-dev.111`.
fn is_version(text: &str) -> bool {
    let number = |part: &str| !part.is_empty() && part.bytes().all(|b| b.is_ascii_digit());
    let (release, build) = match text.split_once("-dev.") {
        Some((release, build)) => (release, Some(build)),
        None => (text, None),
    };
    release.split('.').count() == 3 && release.split('.').all(number) && build.is_none_or(number)
}

/// The name of a whole image of `profile`, not of one of its parts.
fn is_image(name: &str, profile: &str) -> bool {
    let rest = name
        .strip_prefix(profile)
        .and_then(|rest| rest.strip_prefix('_'));
    let version = rest.and_then(|rest| rest.strip_suffix(".raw.zst"));
    version.is_some_and(is_version)
}

/// A SHA-256 checksum from its 64 hexadecimal digits.
#[must_use]
pub fn checksum(text: &str) -> Option<(u128, u128)> {
    if text.len() != 64 || !text.bytes().all(|b| b.is_ascii_hexdigit()) {
        return None;
    }
    let half = |part| u128::from_str_radix(part, 16).ok();
    half(&text[..32]).zip(half(&text[32..]))
}

/// The first image of `profile` in a list that `sha256sum` wrote, and how many there are.
///
/// # Errors
///
/// When there is none, or its checksum is not one.
pub fn select(list: &str, profile: &str) -> Result<Image, String> {
    let entries = list
        .lines()
        .filter_map(|line| line.split_once(char::is_whitespace));
    let named = entries.map(|(sum, name)| {
        (
            sum,
            name.trim()
                .trim_start_matches(['*'])
                .trim_start_matches("./"),
        )
    });
    let mut fits = named.filter(|(_, name)| is_image(name, profile));
    let (sum, name) = fits
        .next()
        .ok_or_else(|| format!("The list names no image for {profile}."))?;
    let sum = checksum(sum).ok_or_else(|| format!("The checksum of {name} is not one."))?;
    Ok(Image {
        sum,
        name: name.into(),
        entries: fits.fold(1, |count, _| count + 1),
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    fn list(names: &[&str]) -> String {
        let line = |name: &&str| format!("{}  {name}\n", "Ab".repeat(32));
        names.iter().map(line).collect()
    }

    #[test]
    fn the_whole_image_is_found_among_its_parts() {
        let text = list(&[
            "beonux-v3_0.0.1.usr.0a-1b.raw.zst",
            "beonux-v3_0.0.1.efi",
            "beonux-znver4_0.0.1.raw.zst",
            "*./beonux-v3_0.0.1-dev.111.raw.zst",
        ]);
        let found = select(&text, "beonux-v3").unwrap();
        assert_eq!(found.name, "beonux-v3_0.0.1-dev.111.raw.zst");
        let half = u128::from_str_radix(&"ab".repeat(16), 16).unwrap();
        assert_eq!((found.sum, found.entries), ((half, half), 1));
        assert!(select(&text, "beonux-v4").is_err());
    }

    #[test]
    fn two_images_are_counted() {
        let text = list(&["beonux-v3_0.0.1.raw.zst", "beonux-v3_0.0.2.raw.zst"]);
        assert_eq!(select(&text, "beonux-v3").unwrap().entries, 2);
    }

    #[test]
    fn a_name_that_leads_elsewhere_is_no_image() {
        for name in [
            "../beonux-v3_0.0.1.raw.zst",
            "beonux-v3_../0.0.1.raw.zst",
            "beonux-v3_0.0.raw.zst",
            "beonux-v3_0..1.raw.zst",
            "beonux-v3_0.0.1-dev..raw.zst",
            "beonux-v3-0.0.1.raw.zst",
        ] {
            assert!(select(&list(&[name]), "beonux-v3").is_err(), "{name}");
        }
        for sum in ["abc".to_string(), "zz".repeat(32)] {
            let text = format!("{sum}  beonux-v3_0.0.1.raw.zst\nalone\n");
            assert!(
                select(&text, "beonux-v3").unwrap_err().contains("checksum"),
                "{sum}"
            );
        }
    }
}

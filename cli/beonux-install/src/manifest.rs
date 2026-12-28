//! Which image of the signed list goes on the disk.

/// An image of the list: its checksum and its name.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Image {
    /// The SHA-256 checksum, 64 hexadecimal digits in lower case.
    pub sum: String,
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

/// The one image of `profile` in a list that `sha256sum` wrote.
///
/// # Errors
///
/// When there is none, more than one, or its checksum is not one.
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
    let (Some((sum, name)), None) = (fits.next(), fits.next()) else {
        return Err(format!(
            "The list does not name exactly one image for {profile}."
        ));
    };
    if sum.len() != 64 || !sum.bytes().all(|b| b.is_ascii_hexdigit()) {
        return Err(format!("The checksum of {name} is not one."));
    }
    Ok(Image {
        sum: sum.to_ascii_lowercase(),
        name: name.into(),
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
        assert_eq!(found.sum, "ab".repeat(32));
        assert!(select(&text, "beonux-v4").is_err());
    }

    #[test]
    fn two_images_are_refused() {
        let text = list(&["beonux-v3_0.0.1.raw.zst", "beonux-v3_0.0.2.raw.zst"]);
        assert!(select(&text, "beonux-v3").is_err());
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

//! Whether Beonux can run on this computer.

/// What every image needs, as `/proc/cpuinfo` spells it: x86-64-v3.
const EVERY: [&str; 9] = [
    "avx", "avx2", "bmi1", "bmi2", "f16c", "fma", "movbe", "xsave", "abm",
];
/// What the image for Zen 4 and newer needs beside that.
const ZEN: [&str; 5] = ["avx512f", "avx512bw", "avx512cd", "avx512dq", "avx512vl"];

/// Whether the processor that `cpuinfo` tells of runs the image `profile`.
///
/// # Errors
///
/// When it does not, or when there is no such image.
pub fn runs(cpuinfo: &str, profile: &str) -> Result<(), String> {
    let line = cpuinfo.lines().find(|line| line.starts_with("flags"));
    let has: Vec<&str> = line.unwrap_or("").split_whitespace().collect();
    let more: &[&str] = match profile {
        "beonux-v3" => &[],
        "beonux-znver4" => &ZEN,
        _ => return Err(format!("There is no image {profile}.")),
    };
    if EVERY.iter().chain(more).all(|need| has.contains(need)) {
        return Ok(());
    }
    Err(format!(
        "The processor of this computer cannot run {profile}."
    ))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn an_image_needs_its_processor() {
        let v3 = format!("model\t: 1\nflags\t\t: fpu {}\n", EVERY.join(" "));
        let zen = format!("flags : {} {}", EVERY.join(" "), ZEN.join(" "));
        assert_eq!(runs(&v3, "beonux-v3"), Ok(()));
        assert_eq!(runs(&zen, "beonux-znver4"), Ok(()));
        assert!(runs(&v3, "beonux-znver4").is_err());
        assert!(runs(&v3.replace("avx2", "avx"), "beonux-v3").is_err());
        assert!(runs("", "beonux-v3").is_err());
        assert!(runs(&zen, "beonux-v9").unwrap_err().contains("no image"));
    }
}

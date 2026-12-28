#![no_main]
use libfuzzer_sys::fuzz_target;

fuzz_target!(|data: &[u8]| {
    if let Ok(text) = std::str::from_utf8(data) {
        let (profile, manifest) = text.split_once('\n').unwrap_or(("beonux-znver4", text));
        if let Ok(image) = beonux_install::manifest::select(manifest, profile) {
            assert_eq!(image.sum.len(), 64);
            assert!(image.name.starts_with(&format!("{profile}_")));
            assert!(image.name.ends_with(".raw.zst"));
            assert!(!image.name[profile.len()..].contains(".usr"));
            assert!(!image.name[profile.len()..].contains(".."));
            assert!(!image.name[profile.len()..].contains('/'));
        }
    }
});

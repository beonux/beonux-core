//! Tests of the readers of files, and of the rules of a start on trial.

use super::*;

#[test]
fn json_text_has_no_bare_control_character() {
    assert_eq!(
        escape_json("a\"b\\c\nd\re\tf\x01"),
        "a\\\"b\\\\c\\nd\\re\\tf\\u0001"
    );
}

#[test]
fn os_release_parsing_handles_quotes_comments_and_invalid_keys() {
    let sample = r#"
# beonux metadata
NAME="beonux"
PRETTY_NAME='beonux'
IMAGE_ID=beonux-znver4
INVALID-KEY=ignored
=missing_key
MALFORMED_LINE
"#;
    let parsed = parse_os_release(sample);
    assert_eq!(parsed.get("NAME").map(String::as_str), Some("beonux"));
    assert_eq!(
        parsed.get("PRETTY_NAME").map(String::as_str),
        Some("beonux")
    );
    assert_eq!(
        parsed.get("IMAGE_ID").map(String::as_str),
        Some("beonux-znver4")
    );
    assert!(!parsed.contains_key("INVALID-KEY"));
    assert_eq!(parsed.len(), 3);
}

#[test]
fn sha256sums_accepts_valid_and_rejects_traversal() {
    let valid_hash = "a".repeat(64);
    let manifest = format!(
        "# comment\n\n{valid_hash}  beonux-znver4_0.1.0.efi\n{valid_hash} *beonux-znver4_0.1.0.usr.raw.zst\n"
    );
    let parsed = parse_sha256sums(&manifest).expect("valid manifest");
    assert_eq!(parsed.len(), 2);
    assert_eq!(parsed[0].filename, "beonux-znver4_0.1.0.efi");
    assert_eq!(parsed[1].filename, "beonux-znver4_0.1.0.usr.raw.zst");

    assert!(parse_sha256sums("deadbeef  short.efi").is_err());
    assert!(parse_sha256sums(&format!("{}  badhex.efi", "g".repeat(64))).is_err());
    assert!(parse_sha256sums(&format!("{valid_hash}  ../escape.efi")).is_err());
    assert!(parse_sha256sums(&format!("{valid_hash}  /etc/passwd")).is_err());
    assert!(parse_sha256sums(&format!("{valid_hash}  sub\\evil.efi")).is_err());
    assert!(parse_sha256sums(&format!("{valid_hash}  \x07bell.efi")).is_err());
    assert!(parse_sha256sums(&format!("{valid_hash}  *")).is_err());
    assert!(parse_sha256sums(&valid_hash).is_err());
    assert!(parse_sha256sums(&format!("{valid_hash}  a.efi extra")).is_err());
}

#[test]
fn a_version_comes_before_the_one_after_it() {
    assert_eq!(compare_versions("0.0.1", "0.0.2").unwrap(), Ordering::Less);
    assert_eq!(
        compare_versions("0.0.999", "0.1.0").unwrap(),
        Ordering::Less
    );
    assert_eq!(
        compare_versions("0.1.0", "0.0.999").unwrap(),
        Ordering::Greater
    );
    assert_eq!(
        compare_versions("0.999.999", "1.0.0").unwrap(),
        Ordering::Less
    );
    assert_eq!(
        compare_versions("v0.0.1", "0.0.1").unwrap(),
        Ordering::Equal
    );
    assert_eq!(compare_versions("1.0", "1.0.0").unwrap(), Ordering::Equal);
    assert!(compare_versions("", "0.0.1").is_err());
    assert!(compare_versions("invalid", "0.0.1").is_err());
    assert!(compare_versions("0.0.1", "invalid").is_err());
}

#[test]
fn an_account_name_is_made_from_a_full_name() {
    assert_eq!(derive_account_name("Ana Moreno"), "ana");
    assert_eq!(derive_account_name("  Zoë Ångström"), "zoe");
    assert_eq!(derive_account_name("Ångström"), "angstrom");
    assert_eq!(
        derive_account_name("Çédric Île Ñoño Øresund Ülrich Ý"),
        "cedric"
    );
    assert_eq!(derive_account_name("Ñoño"), "nono");
    assert_eq!(derive_account_name("Île"), "ile");
    assert_eq!(derive_account_name("Øresund"), "oresund");
    assert_eq!(derive_account_name("Ülrich"), "ulrich");
    assert_eq!(derive_account_name("Ýmir"), "ymir");

    for good in ["ana", "a1", "jean-luc", "user_01"] {
        assert!(valid_account_name(good), "{good}");
    }
    for bad in ["", "Ana", "1ana", "ana moreno", "root:x", &"a".repeat(33)] {
        assert!(!valid_account_name(bad), "{bad}");
    }
}

#[test]
fn sysupdate_transfer_parser_validates_ab_invariants() {
    let valid = "\
# usr partition transfer
[Transfer]
ProtectVersion=%A

[Source]
Type=url-file
MatchPattern=%M_@v.usr.raw.zst

[Target]
Type=partition
MatchPartitionType=usr
InstancesMax=2
";
    let parsed = parse_sysupdate_transfer(valid).expect("valid transfer");
    assert_eq!(parsed.source_pattern, "%M_@v.usr.raw.zst");
    assert_eq!(parsed.target_type, "partition");
    assert_eq!(parsed.partition_type.as_deref(), Some("usr"));
    assert_eq!(parsed.instances_max, 2);

    assert!(parse_sysupdate_transfer("bad line without equals").is_err());
    assert!(parse_sysupdate_transfer("[Target]\nType=regular-file\nInstancesMax=2\n").is_err());
    assert!(
        parse_sysupdate_transfer("[Source]\nMatchPattern=a\n[Target]\nInstancesMax=2\n").is_err()
    );
    assert!(
        parse_sysupdate_transfer("[Source]\nMatchPattern=a\n[Target]\nType=regular-file\n")
            .is_err()
    );
    assert!(parse_sysupdate_transfer(
        "[Source]\nMatchPattern=a\n[Target]\nType=regular-file\nInstancesMax=abc\n"
    )
    .is_err());
    assert!(parse_sysupdate_transfer(
        "[Source]\nMatchPattern=a\n[Target]\nType=regular-file\nInstancesMax=1\n"
    )
    .is_err());
    assert!(parse_sysupdate_transfer(
        "[Source]\nMatchPattern=a\n[Target]\nType=partition\nInstancesMax=2\n"
    )
    .is_err());
}

#[test]
fn ab_boot_state_machine_never_blesses_unhealthy_slot() {
    let initial = BootState {
        active: BootSlot::SlotA,
        blessed: BootSlot::SlotA,
        tries_left: 0,
    };
    let staged = initial.stage_update(3);
    assert_eq!(staged.active, BootSlot::SlotB);
    assert_eq!(staged.blessed, BootSlot::SlotA);
    assert_eq!(staged.tries_left, 3);
    assert_eq!(BootSlot::SlotB.other(), BootSlot::SlotA);

    let healthy = BootHealth {
        failures_known: true,
        failed_services: 0,
        login_running: true,
        login_seconds: 10,
    };
    let unhealthy = BootHealth {
        failed_services: 1,
        ..healthy
    };
    let t2 = staged.step_boot(unhealthy);
    assert_eq!(t2.active, BootSlot::SlotB);
    assert_eq!(t2.blessed, BootSlot::SlotA);
    assert_eq!(t2.tries_left, 2);

    let t1 = t2.step_boot(unhealthy);
    assert_eq!(t1.tries_left, 1);

    let rolled_back = t1.step_boot(unhealthy);
    assert_eq!(rolled_back.active, BootSlot::SlotA);
    assert_eq!(rolled_back.blessed, BootSlot::SlotA);
    assert_eq!(rolled_back.tries_left, 0);

    let promoted = staged.step_boot(healthy);
    assert_eq!(promoted.active, BootSlot::SlotB);
    assert_eq!(promoted.blessed, BootSlot::SlotB);
    assert_eq!(promoted.tries_left, 0);
}

#[test]
fn a_start_that_lacks_one_fact_is_not_healthy() {
    let healthy = BootHealth {
        failures_known: true,
        failed_services: 0,
        login_running: true,
        login_seconds: 10,
    };
    assert!(healthy.is_healthy());
    for ill in [
        BootHealth {
            failures_known: false,
            ..healthy
        },
        BootHealth {
            failed_services: 1,
            ..healthy
        },
        BootHealth {
            login_running: false,
            ..healthy
        },
        BootHealth {
            login_seconds: 9,
            ..healthy
        },
    ] {
        assert!(!ill.is_healthy(), "{ill:?}");
    }
}

//! Tests of the reader of os-release, and of texts in JSON.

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

//! Two versions compare the same way from both sides.

use std::cmp::Ordering;

/// Stops when it is not so.
pub fn holds(text: &str) {
    let (a, b) = text.split_once('\n').unwrap_or((text, text));
    if let Ok(ord_ab) = beonux_ctl::compare_versions(a, b) {
        let ord_ba = beonux_ctl::compare_versions(b, a).expect("symmetric parse");
        assert_eq!(ord_ab, ord_ba.reverse());
        assert_eq!(beonux_ctl::compare_versions(a, a), Ok(Ordering::Equal));
        assert_eq!(beonux_ctl::compare_versions(b, b), Ok(Ordering::Equal));
    }
}

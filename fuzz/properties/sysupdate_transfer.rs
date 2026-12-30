//! A transfer always keeps two versions.

/// Stops when it is not so.
pub fn holds(text: &str) {
    if let Ok(transfer) = beonux_ctl::parse_sysupdate_transfer(text) {
        assert!(transfer.instances_max >= 2);
        if transfer.target_type == "partition" {
            assert!(transfer.partition_type.is_some());
        }
    }
}

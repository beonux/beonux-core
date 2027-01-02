#!/usr/bin/env bash
# Compare KMS and compositor state after an already-failed wake, inside the disposable virtual PC.
set -euo pipefail
[[ $(systemd-detect-virt --vm) == qemu || $(systemd-detect-virt --vm) == kvm ]]
outputs() {
    systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host niri msg --json outputs
    for path in /sys/class/drm/card*-*/status; do
        [[ -f $path ]] || continue
        echo "$path: $(cat "$path")"
        cat "${path%/*}/enabled"
    done
}
echo 'After ordinary wake:'
outputs
read -r tty < /sys/class/tty/tty0/active
[[ $tty =~ ^tty([1-9][0-9]*)$ ]]
original=${BASH_REMATCH[1]}
# Use an unused VT; return to the original even if switching fails midway.
[[ $original != 63 && -c /dev/tty63 ]]
sessions=$(loginctl list-sessions --no-legend)
if grep -qw tty63 <<< "$sessions"; then
    echo 'VT 63 is already in use.' >&2
    exit 1
fi
trap 'timeout 5 chvt "$original" || :' EXIT
timeout 5 chvt 63
grep -qx tty63 /sys/class/tty/tty0/active
timeout 5 chvt "$original"
grep -qx "$tty" /sys/class/tty/tty0/active
sleep 2
echo 'After returning to the original seat:'
outputs

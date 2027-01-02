#!/usr/bin/env bash
# Run installed programs against the real ARM disk using the runner's kernel.
# Call in a private mount and network namespace. All loop devices are read-only.
set -euo pipefail
export LC_ALL=C
disk=${1:?Pass an uncompressed ARM disk image}
version=${2:?Pass its image version}
[[ $(uname -m) == aarch64 && -f $disk ]] || { echo "This check needs an ARM Linux host and a regular disk image." >&2; exit 1; }
root=$(mktemp -d)
loop=''
cleanup() {
    if mountpoint -q "$root/usr"; then umount "$root/usr"; fi
    if mountpoint -q "$root"; then umount "$root"; fi
    if [[ -n $loop ]]; then losetup --detach "$loop"; fi
    rmdir "$root"
}
trap cleanup EXIT
loop=$(losetup --find --show --read-only --partscan "$disk")
udevadm settle
parts=$(lsblk --paths --raw --noheadings --output PATH,PARTLABEL,PARTTYPE "$loop")
system=$(awk '$NF == "b921b045-1df0-41c3-af44-4c6f280d3fae" {print $1}' <<< "$parts")
usr=$(awk -v name="usr_$version" '$2 == name && $NF == "b0e01050-ee5f-4390-949a-9101b17104e9" {print $1}' <<< "$parts")
[[ -b $system && -b $usr ]] || { echo "Expected one ARM root and one populated /usr slot for $version." >&2; exit 1; }
mount -t btrfs -o ro,rescue=nologreplay,nodev,nosuid "$system" "$root"
mount -t erofs -o ro,nodev,nosuid "$usr" "$root/usr"
# The host supplies no libraries, devices, service sockets or network to these programs.
guest() {
    local program=$1
    shift
    env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin HOME=/ LC_ALL=C setpriv --no-new-privs \
        chroot --userspec=65534:65534 --groups=65534 "$root" "/usr/bin/$program" "$@"
}
readelf -h "$root/usr/bin/beonux-ctl" | grep -E '^  Machine: +AArch64$'
grep -Fx "IMAGE_VERSION=\"$version\"" "$root/usr/lib/os-release"
grep -Fx 'ID=beonux' "$root/usr/lib/os-release"
for program in beonux-ctl beonux-upgrade beonux-recovery; do
    result=$(guest "$program" --version)
    [[ $result == "$program ${version%%-*}" ]] || { echo "Unexpected version from $program: $result" >&2; exit 1; }
    echo "$result"
done
help=$(guest beonux-install --help)
grep -F 'Usage: beonux-install' <<< "$help"
pages=$(guest beonux-system-settings pages)
for page in wifi displays printers; do grep -Fx "$page" <<< "$pages"; done
catalogue=$(guest beonux-system-settings catalogue)
python3 -c 'import json, sys; rows = json.load(sys.stdin); print(f"{len(rows)} Settings entries"); sys.exit(len(rows) < 100)' <<< "$catalogue"
# These two native tools are built locally for ARM. Check their installed loaders and command-line options.
tool_version=$(guest mise --version)
[[ $tool_version =~ [0-9]+[.][0-9]+[.][0-9]+ ]] || { echo "Unexpected mise version: $tool_version" >&2; exit 1; }
printf 'mise: %s\n' "$tool_version"
server_help=$(guest llama-server --help)
grep -F -- '--sleep-idle-seconds' <<< "$server_help"
grep -F 'UNIX socket' <<< "$server_help"

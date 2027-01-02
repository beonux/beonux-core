#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
# Run inside the disposable update guest, after the next version has been offered.
set -Eeuo pipefail
trap 'printf "Full EFI trial stopped on line %d (%s)\n" "$LINENO" "$BASH_COMMAND" >&2' ERR
export LC_ALL=C
[[ $(systemd-detect-virt --vm) == qemu || $(systemd-detect-virt --vm) == kvm ]]
# Looking up the boot directory activates the automount and selects the visible filesystem.
disk=$(bootctl --print-esp-path)
[[ $disk == /efi && -d $disk/EFI/Linux ]]
mount=$(findmnt -rn -o TARGET,FSTYPE --target "$disk/EFI/Linux")
printf 'Filesystem containing the boot files: %s\n' "$mount"
[[ $mount == '/efi vfat' ]]
before=$(sha256sum /efi/EFI/Linux/*.efi)
space=$(mktemp /efi/.beonux-full-esp.XXXXXXXX)
trap 'rm -f -- "$space"' EXIT
read -r available < <(df -B1 --output=avail /efi | tail -1)
# Bound every write to the size of the test image's 1 GiB start partition.
printf 'Filling %d available bytes on the disposable start partition.\n' "$available"
(( available > 0 && available <= 1024 * 1024 * 1024 ))
# FAT can refuse a whole MiB write even while part of one still fits.
head -c "$available" /dev/zero > "$space"
sync "$space"
status=0
written=$({ printf x >> "$space"; } 2>&1) || status=$?
[[ $status != 0 && $written == *'No space left on device'* ]]
remaining=$(df -B1 --output=avail /efi | tail -1)
printf 'Free bytes before filling: %d; before update: %d\n' "$available" "$remaining"
(( remaining == 0 ))

status=0
reply=$(beonux-upgrade apply 2>&1) || status=$?
printf 'Upgrade exit: %d\n%s\n' "$status" "$reply"
[[ $status == 6 && $reply == *'No space left on device'* ]]
after=$(sha256sum /efi/EFI/Linux/*.efi)
printf 'Existing boot files after refusal:\n%s\n' "$after"
[[ $after == "$before" ]]
grep -Fx keep /home/beonux/file

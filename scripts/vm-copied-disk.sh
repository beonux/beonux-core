#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
# Give the disposable install target the same GPT identifier as the running USB.
set -euo pipefail
export LC_ALL=C
[[ $(systemd-detect-virt --vm) =~ ^(kvm|qemu)$ ]]
[[ $(lsblk -dnro TRAN /dev/sda) == usb ]]
[[ $(lsblk -nro NAME /dev/vda) == vda && -z $(lsblk -dnro PTUUID /dev/vda) ]]
[[ $(lsblk -sno NAME /dev/mapper/usr) == *sda* ]]
identifier=$(lsblk -dnro PTUUID /dev/sda)
[[ $identifier =~ ^[[:xdigit:]]{8}(-[[:xdigit:]]{4}){3}-[[:xdigit:]]{12}$ ]]
printf 'label: gpt\nlabel-id: %s\n\nsize=16MiB\n' "$identifier" | sfdisk /dev/vda
udevadm settle
[[ $(lsblk -dnro PTUUID /dev/vda) == "$identifier" ]]
before=$(sfdisk --dump /dev/vda)
status=0
report=$(beonux-install --dry-run --disk /dev/vda 2>&1) || status=$?
printf '%s\n' "$report"
[[ $status != 0 && $report == *'same disk identifier as a disk in use'* ]]
[[ $(sfdisk --dump /dev/vda) == "$before" ]]
# Restore a distinct ID on the empty target before the ordinary installation.
read -r separate < /proc/sys/kernel/random/uuid
sfdisk --disk-id /dev/vda "$separate"
udevadm settle
[[ $(lsblk -dnro PTUUID /dev/vda) == "$separate" && $separate != "$identifier" ]]
echo 'Installer refused the copied identifier and preserved the target partition table.'

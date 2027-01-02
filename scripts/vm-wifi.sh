#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
# Join an access point formed by a second simulated radio in the disconnected guest.
set -euo pipefail
export LC_ALL=C
ssid=Beonux-guest-trial
password=beonux-test-passphrase
person=(systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host timeout 15 iwctl)

# Refuse to use any existing radio. The QEMU guest started with no network adapter.
[[ $(systemd-detect-virt --vm) == qemu || $(systemd-detect-virt --vm) == kvm ]]
[[ ! -d /sys/module/mac80211_hwsim ]]
[[ -z $(iw dev) ]]
modprobe mac80211_hwsim radios=2
trap 'modprobe -r mac80211_hwsim' EXIT
udevadm settle
mapfile -t radios < <(iw dev | awk '$1 == "Interface" {print $2}')
[[ ${#radios[@]} == 2 ]]
ap=${radios[0]}
station=${radios[1]}
systemctl start iwd
timeout 15 bash -c 'until iwctl device "$1" show && iwctl device "$2" show; do sleep 1; done' wifi "$ap" "$station"
iwctl device "$ap" set-property Mode ap
iwctl ap "$ap" start "$ssid" "$password"
iwctl ap "$ap" show

"${person[@]}" station "$station" scan
for ((attempt=0; attempt<20; attempt++)); do
    networks=$("${person[@]}" station "$station" get-networks)
    if grep -Fq "$ssid" <<< "$networks"; then break; fi
    sleep 1
done
grep -F "$ssid" <<< "$networks"
"${person[@]}" --passphrase "$password" station "$station" connect "$ssid"

# Compare both ends, so another network with the same name cannot satisfy the check.
peer=$(cat "/sys/class/net/$ap/address")
client=$(cat "/sys/class/net/$station/address")
link=$(iw dev "$station" link)
printf '%s\n' "$link"
grep -Fiq "Connected to $peer " <<< "$link"
grep -Eq "^[[:space:]]*SSID: $ssid$" <<< "$link"
info=$(iw dev "$ap" station get "$client")
printf '%s\n' "$info"
grep -Eq '^[[:space:]]*authorized:[[:space:]]+yes$' <<< "$info"

"${person[@]}" station "$station" disconnect
iw dev "$station" link | grep -Fx 'Not connected.'
"${person[@]}" known-networks "$ssid" forget
iwctl ap "$ap" stop

#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
# Exercise rootless Podman and interactive Distrobox creation in the disconnected test guest.
set -euo pipefail
export LC_ALL=C
[[ $EUID != 0 && $(podman info --format '{{.Host.Security.Rootless}}') == true ]]
work=$(mktemp -d /tmp/beonux-box.XXXXXXXX)
name=${work##*/}
name=${name,,}
name=${name//./-}
image=localhost/$name:local
mkdir "$work/home" "$work/root"

# First decline a registry pull at a terminal. No card is attached to this guest.
create="distrobox create --name $name --home $work/home --image $image --no-entry --unshare-all --additional-flags '--network=none'"
# Distrobox 2.0 treats the person's cancellation as a successful conversation.
# The prompt, cancellation message and absence of both objects distinguish it from a successful creation.
status=0
refusal=$(script -qec "$create" /dev/null <<< n) || status=$?
printf '%s\n' "$refusal"
[[ $status == 0 ]]
grep -Fiq 'Do you want to pull the image now?' <<< "$refusal"
grep -Fiq 'next time, pull the image first' <<< "$refusal"
if podman container exists "$name" || podman image exists "$image"; then
    echo "Declining the pull left an image or a container." >&2
    exit 1
fi

# Import a small runnable shell from the installed system. No base image is fetched.
install -Dm755 /usr/bin/bash "$work/root/bin/sh"
libs=$(ldd /usr/bin/bash)
while IFS= read -r library; do
    install -Dm755 "$library" "$work/root$library"
done < <(awk '{ for (i=1; i<=NF; i++) if ($i ~ /^\//) print $i }' <<< "$libs")
install -Dm644 /usr/lib/os-release "$work/root/etc/os-release"
tar -C "$work/root" -cf - . | podman import - "$image"
message=$(podman run --rm --pull=never --network=none "$image" /bin/sh -ec '. /etc/os-release; printf "%s" "$ID"')
[[ $message == beonux ]]
printf 'The local container ran its shell and reported ID=%s\n' "$message"

# The same normal create command now succeeds without --yes. Verify its actual image ID.
script -qec "$create" /dev/null </dev/null
podman container exists "$name"
created=$(podman container inspect --format '{{.Image}}' "$name")
imported=$(podman image inspect --format '{{.Id}}' "$image")
[[ -n $created && ${created#sha256:} == "${imported#sha256:}" ]]
printf 'Distrobox created %s from %s\n' "$name" "$imported"
podman rm "$name"
podman rmi "$image"
rm -r -- "$work"

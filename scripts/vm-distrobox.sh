#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
# Exercise rootless Podman and interactive Distrobox creation in the disconnected test guest.
set -euo pipefail
export LC_ALL=C
trap 'printf "Container trial failed on line %s with status %s\n" "$LINENO" "$?" >&2' ERR
[[ $EUID != 0 && $(podman info --format '{{.Host.Security.Rootless}}') == true ]]
# Only the disposable VM calls this script. Keep its image and container IDs across a real logout.
state="$HOME/.local/state/beonux-container-test"
if [[ ${1:-create} == reopen ]]; then
    mapfile -t previous < "$state"
    [[ ${#previous[@]} == 4 ]]
    box=${previous[0]}
    active=${previous[1]}
    image=${previous[2]}
    work=${previous[3]}
    [[ $box =~ ^[a-f0-9]{64}$ && $active =~ ^[a-f0-9]{64}$ && $image == localhost/beonux-box-*:local ]]
    [[ $work =~ ^/tmp/beonux-box[.][A-Za-z0-9]{8}$ ]]
    podman container exists "$box"
    podman container exists "$active"
    podman cp "$active:/session-marker" "$work/after-login"
    grep -Fx keep "$work/after-login"
    printf 'Container IDs: %s %s\n' "$box" "$active"
    for container in "$box" "$active"; do
        podman container inspect --format '{{.State.Status}}' "$container"
    done
    message=$(podman run --rm --pull=never --network=none "$image" /bin/sh -ec '. /etc/os-release; printf "%s" "$ID"')
    [[ $message == beonux ]]
    printf 'The same two containers and their runnable image survived sign-out.\n'
    podman rm -f "$box" "$active"
    podman rmi "$image"
    rm -- "$state"
    rm -r -- "${work:?}"
    exit 0
fi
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
# Distrobox probes the guest with /bin/true before creating its own container.
install -Dm755 /usr/bin/true "$work/root/bin/true"
libs=$(ldd /usr/bin/bash && ldd /usr/bin/true)
while IFS= read -r library; do
    install -Dm755 "$library" "$work/root$library"
done < <(awk '{ for (i=1; i<=NF; i++) if ($i ~ /^\//) print $i }' <<< "$libs")
install -Dm644 /usr/lib/os-release "$work/root/etc/os-release"
tar -C "$work/root" -cf - . | podman import - "$image"
message=$(podman run --rm --pull=never --network=none "$image" /bin/sh -ec '. /etc/os-release; printf "%s" "$ID"')
[[ $message == beonux ]]
printf 'The local container ran its shell and reported ID=%s\n' "$message"

podman run --rm --pull=never --network=none "$image" /bin/true

# The same normal create command now succeeds without --yes. Verify its actual image ID.
script -qec "$create" /dev/null </dev/null
podman container exists "$name"
created=$(podman container inspect --format '{{.Image}}' "$name")
imported=$(podman image inspect --format '{{.Id}}' "$image")
[[ -n $created && ${created#sha256:} == "${imported#sha256:}" ]]
printf 'Distrobox created %s from %s\n' "$name" "$imported"
box=$(podman container ls --all --quiet --no-trunc --filter "name=^${name}$")
[[ $box =~ ^[a-f0-9]{64}$ ]]
[[ $(podman inspect --format '{{.State.Running}}' "$box") == false ]]
# Keep a shell blocked on its open stdin. It does no work and needs no external image.
active=$(podman run --detach --interactive --pull=never --network=none --restart=always "$image" /bin/sh -c 'echo keep > /session-marker; read -r line')
[[ $(podman inspect --format '{{.State.Running}}' "$active") == true ]]
mkdir -p "${state%/*}"
printf '%s\n' "$box" "$active" "$image" "$work" > "$state"
printf 'Container IDs: %s %s\n' "$box" "$active"
podman container inspect --format '{{.State.Status}}' "$box"
podman container inspect --format '{{.State.Status}}' "$active"
printf 'Both containers are ready for sign-out.\n'

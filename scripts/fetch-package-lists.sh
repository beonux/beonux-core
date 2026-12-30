#!/usr/bin/env bash
# Fetch what the stores of Arch and CachyOS say about their packages, for scripts/check-licence-texts.py.
# Use: fetch-package-lists.sh PROFILE FOLDER. Needs pacman, bsdtar and sudo, as the image build does.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
profile=${1:?name a profile, such as x86-64-v3}
folder=${2:?name a folder for the lists}
mkdir -p "$folder/db"
# The store of our own packages exists only inside mkosi.
grep -v '^Include' "$root/mkosi.profiles/$profile/sandbox/etc/pacman.conf" > "$folder/pacman.conf"
sudo pacman --config "$folder/pacman.conf" --dbpath "$folder/db" -Fy
number=10
# pacman takes a package from the store that stands first, so the order stays in the names.
while IFS= read -r store; do
    mkdir -p "$folder/lists/$number-$store"
    bsdtar -xf "$folder/db/sync/$store.files" -C "$folder/lists/$number-$store"
    number=$((number + 1))
done < <(sed -n 's/^\[\(.*\)\]$/\1/p' "$folder/pacman.conf" | grep -v '^options$')

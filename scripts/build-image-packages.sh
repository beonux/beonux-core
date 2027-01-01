#!/usr/bin/env bash
# Build the packages consumed by both local mkosi builds and GitHub Actions.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
source "$root/scripts/fetch-go.sh"
export PKGDEST="$root/mkosi.localrepo"
mkdir -p "$PKGDEST"
packages=()
processor=$(uname -m)
for recipe in "$root"/packages/*/PKGBUILD; do
    # Some are only for one processor: Arch has them for the other one.
    grep -q "^arch=(.*\(any\|$processor\)" "$recipe" || continue
    cd "$(dirname "$recipe")"
    # The image resolves target dependencies. This host only compiles.
    makepkg --force --noconfirm --nodeps
    package_list=$(makepkg --packagelist)
    while IFS= read -r archive; do
        test -s "$archive"
        packages+=("$archive")
    done <<< "$package_list"
done
# Nobody checks a signature in this folder, and the build prefers it to Arch. So it holds what these recipes made, and no more.
for archive in "$PKGDEST"/*.pkg.tar.*; do
    [[ " ${packages[*]} " == *" ${archive%.sig} "* ]] || { echo "No recipe made $archive. Take it away." >&2; exit 1; }
done
repo-add "$PKGDEST/beonux-local.db.tar.gz" "${packages[@]}"

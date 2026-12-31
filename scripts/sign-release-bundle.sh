#!/usr/bin/env bash
# Assemble verified profile builds under one immutable release manifest.
set -euo pipefail
export LC_ALL=C
version=${1:?usage: sign-release-bundle.sh VERSION V3_OUTPUT ZNVER4_OUTPUT NEW_BUNDLE}
v3=$(realpath "${2:?missing v3 output}")
zen=$(realpath "${3:?missing znver4 output}")
out=$(realpath -m "${4:?missing bundle destination}")
public="$v3/update-key.pem"
cmp "$public" "$zen/update-key.pem" || { echo "The two builds trust different keys for the second signature." >&2; exit 1; }
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+(-dev\.[0-9]+)?$ ]]
[[ ! -e "$out" ]] || { echo "Bundle already exists." >&2; exit 1; }
stage=$(mktemp -d "${out}.tmp.XXXXXX")
trap 'rm -rf "$stage"' EXIT
for id in beonux-v3 beonux-znver4; do
    src=$v3
    if [[ "$id" == beonux-znver4 ]]; then src=$zen; fi
    stem="${id}_${version}"
    for ext in raw.zst efi manifest cdx.json gpt.json inventory.json; do
        test -s "$src/$stem.$ext"
        cp "$src/$stem.$ext" "$stage/"
    done
    shopt -s nullglob
    for part in usr usr-verity usr-verity-sig; do
        matches=("$src/$stem.$part."*.raw.zst)
        [[ ${#matches[@]} == 1 && -s "${matches[0]}" ]] || { echo "Missing or ambiguous $id $part" >&2; exit 1; }
        cp "${matches[0]}" "$stage/"
    done
done
(
    cd "$stage"
    sha256sum -- *.raw.zst *.efi *.manifest *.cdx.json *.gpt.json *.inventory.json > SHA256SUMS
    sha256sum -c SHA256SUMS
)
bash "$(dirname "${BASH_SOURCE[0]}")/sign-list.sh" "$stage" "$public"
mv -T "$stage" "$out"

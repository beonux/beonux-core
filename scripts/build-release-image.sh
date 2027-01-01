#!/usr/bin/env bash
# Build one release tier on an x86 Linux host with the release signer's credentials.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
profile=${1:?usage: build-release-image.sh PROFILE VERSION EMPTY_OUTPUT_DIRECTORY}
version=${2:?missing version}
out=$(realpath -m "${3:?missing output directory}")
case "$profile" in x86-64-v3) id=beonux-v3 ;; znver4) id=beonux-znver4 ;; *) echo "Unsupported release tier: $profile" >&2; exit 1 ;; esac
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+(-dev\.[0-9]+)?$ ]]
[[ $(uname -sm) == "Linux x86_64" ]] || { echo "Use a compatible x86-64 Linux builder." >&2; exit 1; }
: "${BEONUX_BOOT_KEY:?set the boot signing key path}" "${BEONUX_BOOT_CERT:?set the boot certificate path}"
: "${BEONUX_VERITY_KEY:?set the verity key path}" "${BEONUX_VERITY_CERT:?set the verity certificate path}"
mkdir -p "$out"
[[ -z $(ls -A "$out") ]] || { echo "Use an empty output directory for each build." >&2; exit 1; }
# The unpacked image is too large for a /tmp that lies in memory.
stage=$(mktemp -d "$out.work.XXXXXX")
trap 'rm -rf "$stage"' EXIT

mkosi=$(command -v mkosi)
cd "$root"
source "$root/scripts/build-date.sh"
bash scripts/build-image-packages.sh
sudo "$mkosi" --profile="$profile" --image-version="$version" --output-directory="$out" "${same[@]}" \
    --secure-boot=yes --secure-boot-auto-enroll=no --secure-boot-key="$BEONUX_BOOT_KEY" \
    --secure-boot-certificate="$BEONUX_BOOT_CERT" --verity-key="$BEONUX_VERITY_KEY" \
    --verity-certificate="$BEONUX_VERITY_CERT" build

stem="${id}_${version}"
sudo chown -R "$(id -u):$(id -g)" "$out"
cp "$root/mkosi.extra/usr/share/beonux/keys/update-key.pem" "$out/"
python3 scripts/image-sbom.py "$out/$stem.manifest" "$out/packages.json" "$out/$stem.cdx.json" "$root/mkosi.cache" "$root/mkosi.localrepo"
mv "$out/inventory.json" "$out/$stem.inventory.json"
rm "$out/packages.json" "$out/libraries.json" "$out/attributions.tsv"
# The list of mkosi still names them.
sed -i -E "/(packages|libraries|inventory)\.json\$|attributions\.tsv\$/d" "$out"/*SHA256SUMS
disk="$stage/disk.raw"
zstd -q -d --sparse "$out/$stem.raw.zst" -o "$disk"
# The same image starts as a disc too.
python3 scripts/disc-header.py "$disk"
zstd -q -f -T0 -19 "$disk" -o "$out/$stem.raw.zst"
sfdisk --json "$disk" > "$out/$stem.gpt.json"
(cd "$out" && python3 "$root/scripts/check-image-layout.py" "$stem.manifest" "$stem.gpt.json")
python3 "$root/scripts/check-start-drivers.py" "$out/$stem.efi"
TMPDIR="$stage" python3 "$root/scripts/test-vm.py" signin "$disk" "$out/boot-evidence"

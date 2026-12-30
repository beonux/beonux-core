#!/usr/bin/env bash
# Assemble verified profile builds under one immutable release manifest.
set -euo pipefail
export LC_ALL=C
version=${1:?usage: sign-release-bundle.sh VERSION V3_OUTPUT ZNVER4_OUTPUT NEW_BUNDLE}
v3=$(realpath "${2:?missing v3 output}")
zen=$(realpath "${3:?missing znver4 output}")
out=$(realpath -m "${4:?missing bundle destination}")
fingerprint=${BEONUX_RELEASE_FINGERPRINT:?set the approved OpenPGP primary fingerprint}
second=${BEONUX_UPDATE_KEY:?set the path of the private key for the second signature}
public="$v3/update-key.pem"
cmp "$public" "$zen/update-key.pem" || { echo "The two builds trust different keys for the second signature." >&2; exit 1; }
[[ "${fingerprint^^}" =~ ^([0-9A-F]{40}|[0-9A-F]{64})$ ]]
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+(-dev\.[0-9]+)?$ ]]
[[ ! -e "$out" ]] || { echo "Bundle already exists." >&2; exit 1; }
stage=$(mktemp -d "${out}.tmp.XXXXXX")
trap 'rm -rf "$stage"' EXIT
for id in beonux-v3 beonux-znver4; do
    src=$v3
    if [[ "$id" == beonux-znver4 ]]; then src=$zen; fi
    stem="${id}_${version}"
    for ext in raw.zst efi manifest cdx.json gpt.json; do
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
    sha256sum -- *.raw.zst *.efi *.manifest *.cdx.json *.gpt.json > SHA256SUMS
    gpg --batch --armor --local-user "$fingerprint" --detach-sign --output SHA256SUMS.asc SHA256SUMS
    gpg --batch --export "$fingerprint" > signer.gpg
    gpg --batch --yes --dearmor --output SHA256SUMS.gpg SHA256SUMS.asc
    gpgv --keyring "$stage/signer.gpg" SHA256SUMS.gpg SHA256SUMS
    gpgv --keyring "$stage/signer.gpg" SHA256SUMS.asc SHA256SUMS
    rm signer.gpg
    # The images hold this public key. A signature that it does not fit would stop every update.
    # OpenSSL asks for the password, or reads it from the file that BEONUX_UPDATE_PASSWORD_FILE names.
    purpose=(-rawin -in SHA256SUMS -pkeyopt context-string:beonux-update)
    openssl pkeyutl -sign -inkey "$second" ${BEONUX_UPDATE_PASSWORD_FILE:+-passin "file:$BEONUX_UPDATE_PASSWORD_FILE"} \
        "${purpose[@]}" -out SHA256SUMS.mldsa
    openssl pkeyutl -verify -pubin -inkey "$public" "${purpose[@]}" -sigfile SHA256SUMS.mldsa
    sha256sum -c SHA256SUMS
)
mv -T "$stage" "$out"

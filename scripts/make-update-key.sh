#!/usr/bin/env bash
# Make the two keys that sign updates. The owner of the releases runs this once (D136, D143).
#
# An update needs both signatures, so whoever wants to forge one has to break two kinds of mathematics:
#   release-key.private.asc  OpenPGP with Ed25519, and release-key.asc, its public half
#   update-key.private.pem   ML-DSA-87 (FIPS 204, the highest level), made to withstand a quantum computer,
#                            and update-key.pem, its public half
# Both private files are encrypted with one password. The public halves go into every image.
set -euo pipefail
folder=${1:?usage: make-update-key.sh FOLDER, for example a folder on a USB stick}
shortest=20
names=(release-key.private.asc release-key.asc update-key.private.pem update-key.pem)
[[ -d "$folder" ]] || { echo "There is no folder $folder." >&2; exit 1; }
for name in "${names[@]}"; do
    [[ ! -e "$folder/$name" ]] || { echo "$folder/$name is already there. Nothing was changed." >&2; exit 1; }
done
# Read whole before the search: a closed pipe would count as a failure.
known=$(openssl list -signature-algorithms 2>/dev/null || true)
[[ "$known" == *ML-DSA-87* ]] ||
    { echo "This OpenSSL cannot make the key. It needs version 3.5 or newer." >&2; exit 1; }
command -v gpg >/dev/null || { echo "gpg is missing. It makes the OpenPGP key." >&2; exit 1; }

if [[ -n "${BEONUX_UPDATE_PASSWORD_FILE:-}" ]]; then
    IFS= read -r password < "$BEONUX_UPDATE_PASSWORD_FILE" || [[ -n "$password" ]]
else
    echo "Choose a password of at least $shortest characters, or press Return to have one made (120 random bits)."
    IFS= read -rsp "Password: " password; echo
    if [[ -z "$password" ]]; then
        password=$(openssl rand 15 | base32 | sed 's/..../&-/g; s/-$//')
        printf 'Write this down on paper, then type it: %s\n' "$password"
    fi
    IFS= read -rsp "The same again: " again; echo
    [[ "$password" == "$again" ]] || { echo "The two are different. Nothing was made." >&2; exit 1; }
fi
(( ${#password} >= shortest )) ||
    { echo "The password has fewer than $shortest characters. Nothing was made." >&2; exit 1; }

umask 077
stage=$(mktemp -d "$folder/.update-key.XXXXXX")
# A short path: the socket of the OpenPGP agent does not fit into a long one.
home=$(mktemp -d /tmp/beonux-key.XXXXXX)
trap 'GNUPGHOME="$home" gpgconf --kill gpg-agent || true; rm -rf "${stage:?}" "${home:?}"' EXIT
# OpenSSL opens its standard input as a console before it takes the password it is given, and stops when that is a
# socket, so it gets an empty one.
# No file and no list of programs shows the password: OpenSSL finds it in its environment, gpg reads it from a pipe.
with_openssl() { KEY_PASSWORD="$password" openssl "$@"; }
with_gpg() {
    printf '%s\n' "$password" | gpg --homedir "$home" --batch --quiet --pinentry-mode loopback --passphrase-fd 0 \
        --s2k-digest-algo SHA512 --s2k-count 65011712 "$@"
}

# A guess at this file costs 40 rounds of scrypt; OpenSSL's own setting is 2,048 rounds of a quick hash. gpg cannot do
# as much for its file, and both have the same password: this is why a short one is refused.
openssl genpkey -quiet -algorithm ML-DSA-87 |
    with_openssl pkcs8 -topk8 -v2 aes-256-cbc -scrypt -scrypt_N 16384 -scrypt_r 8 -scrypt_p 40 \
        -passout env:KEY_PASSWORD -out "$stage/update-key.private.pem"
grep -q "BEGIN ENCRYPTED PRIVATE KEY" "$stage/update-key.private.pem"
with_openssl pkey -in "$stage/update-key.private.pem" -passin env:KEY_PASSWORD -pubout -out "$stage/update-key.pem" </dev/null

with_gpg --quick-gen-key "Beonux Release" ed25519 sign never
with_gpg --armor --output "$stage/release-key.private.asc" --export-secret-keys
gpg --homedir "$home" --batch --quiet --armor --output "$stage/release-key.asc" --export
fingerprint=$(gpg --homedir "$home" --batch --list-keys --with-colons | awk -F: '$1 == "fpr" && !seen++ { print $10 }')

# Both keys have to work before anything is kept.
echo "a trial" > "$stage/trial"
with_openssl pkeyutl -sign -inkey "$stage/update-key.private.pem" -passin env:KEY_PASSWORD -rawin \
    -in "$stage/trial" -out "$stage/one" </dev/null
openssl pkeyutl -verify -pubin -inkey "$stage/update-key.pem" -rawin -in "$stage/trial" -sigfile "$stage/one" >/dev/null
with_gpg --output "$stage/two" --detach-sign "$stage/trial"
gpg --homedir "$home" --batch --quiet --verify "$stage/two" "$stage/trial" 2>/dev/null

for name in "${names[@]}"; do mv -n "${stage:?}/$name" "${folder:?}/$name"; done
printf 'Made and tried in %s:\n' "$folder"
printf '  %s\n' "${names[@]}"
echo "Fingerprint of the OpenPGP key: $fingerprint"
echo "Keep a copy of the folder in another place, and the password apart from it: without them no update can be signed."

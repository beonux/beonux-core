#!/usr/bin/env bash
# Make the key for the second signature on updates (ML-DSA-65, D136). The owner of the releases runs this once.
# It writes FOLDER/update-key.private.pem, encrypted with a password that OpenSSL asks for, and
# FOLDER/update-key.pem, the public half that goes into every image.
set -euo pipefail
folder=${1:?usage: make-update-key.sh FOLDER, for example the USB stick with the release key}
private="$folder/update-key.private.pem" public="$folder/update-key.pem"
[[ -d "$folder" ]] || { echo "There is no folder $folder." >&2; exit 1; }
for file in "$private" "$public"; do
    [[ ! -e "$file" ]] || { echo "$file is already there. Nothing was changed." >&2; exit 1; }
done
# Read whole before the search: a closed pipe would count as a failure.
known=$(openssl list -signature-algorithms 2>/dev/null || true)
[[ "$known" == *ML-DSA-65* ]] ||
    { echo "This OpenSSL cannot make the key. It needs version 3.5 or newer." >&2; exit 1; }
umask 077
stage=$(mktemp -d "$folder/.update-key.XXXXXX")
trap 'rm -rf "$stage"' EXIT
new=() read=()
if [[ -n "${BEONUX_UPDATE_PASSWORD_FILE:-}" ]]; then
    new=(-pass "file:$BEONUX_UPDATE_PASSWORD_FILE") read=(-passin "file:$BEONUX_UPDATE_PASSWORD_FILE")
else
    echo "OpenSSL asks for a new password twice, and then once more to read the key."
fi
openssl genpkey -quiet -algorithm ML-DSA-65 -aes-256-cbc ${new[@]+"${new[@]}"} -out "$stage/private"
grep -q "BEGIN ENCRYPTED PRIVATE KEY" "$stage/private"
openssl pkey -in "$stage/private" ${read[@]+"${read[@]}"} -pubout -out "$stage/public"
mv "$stage/private" "$private"
mv "$stage/public" "$public"
echo "Made $private and $public."
echo "Keep a copy of both in another place: without the key no update can be signed."

#!/usr/bin/env bash
# Sign FOLDER/SHA256SUMS twice, and try both signatures with the public keys that people and images have.
set -euo pipefail
export LC_ALL=C
folder=${1:?usage: sign-list.sh FOLDER PUBLIC_UPDATE_KEY}
public=$(realpath "${2:?missing the public key of the second signature}")
fingerprint=${BEONUX_RELEASE_FINGERPRINT:?set the approved OpenPGP primary fingerprint}
second=${BEONUX_UPDATE_KEY:?set the path of the private key for the second signature}
[[ "${fingerprint^^}" =~ ^([0-9A-F]{40}|[0-9A-F]{64})$ ]]
cd "$folder"
test -s SHA256SUMS
# With a password file, gpg asks nobody either.
ask=()
if [[ -n "${BEONUX_UPDATE_PASSWORD_FILE:-}" ]]; then
    ask=(--pinentry-mode loopback --passphrase-file "$BEONUX_UPDATE_PASSWORD_FILE")
    # OpenSSL opens its standard input as a console even then, and stops when that is a socket.
    exec < /dev/null
fi
gpg --batch --yes ${ask[@]+"${ask[@]}"} --armor --local-user "$fingerprint" --detach-sign --output SHA256SUMS.asc SHA256SUMS
gpg --batch --export "$fingerprint" > signer.gpg
gpg --batch --yes --dearmor --output SHA256SUMS.gpg SHA256SUMS.asc
gpgv --keyring "$PWD/signer.gpg" SHA256SUMS.gpg SHA256SUMS
gpgv --keyring "$PWD/signer.gpg" SHA256SUMS.asc SHA256SUMS
rm signer.gpg
# The images hold this public key. A signature that it does not fit would stop every update.
# OpenSSL asks for the password, or reads it from the file that BEONUX_UPDATE_PASSWORD_FILE names.
purpose=(-rawin -in SHA256SUMS -pkeyopt context-string:beonux-update)
openssl pkeyutl -sign -inkey "$second" ${BEONUX_UPDATE_PASSWORD_FILE:+-passin "file:$BEONUX_UPDATE_PASSWORD_FILE"} \
    "${purpose[@]}" -out SHA256SUMS.mldsa
openssl pkeyutl -verify -pubin -inkey "$public" "${purpose[@]}" -sigfile SHA256SUMS.mldsa

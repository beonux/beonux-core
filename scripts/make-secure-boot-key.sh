#!/usr/bin/env bash
# Make the key that signs what a computer starts, and its certificate. The owner of the releases runs this once (D144, D228).
#
#   secure-boot.private.pem  RSA with 2048 bits, encrypted with the password of the release keys
#   secure-boot.crt          its certificate, which this repository holds
#
# RSA with 2048 bits is what every firmware with Secure Boot has to take; many refuse anything longer. A person adds the
# certificate once, so it lasts 20 years. Whoever has the private half can start anything on those computers.
set -euo pipefail
folder=${1:?usage: make-secure-boot-key.sh FOLDER}
password=${BEONUX_UPDATE_PASSWORD_FILE:?set the file with the password of the release keys}
names=(secure-boot.private.pem secure-boot.crt)
[[ -d "$folder" ]] || { echo "There is no folder $folder." >&2; exit 1; }
for name in "${names[@]}"; do
    [[ ! -e "$folder/$name" ]] || { echo "$folder/$name is already there. Nothing was changed." >&2; exit 1; }
done
umask 077
stage=$(mktemp -d "$folder/.secure-boot.XXXXXX")
trap 'rm -rf "${stage:?}"' EXIT
exec < /dev/null
openssl genpkey -quiet -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out "$stage/plain.pem"
openssl pkcs8 -topk8 -v2 aes-256-cbc -scrypt -scrypt_N 16384 -scrypt_r 8 -scrypt_p 40 \
    -passout "file:$password" -in "$stage/plain.pem" -out "$stage/secure-boot.private.pem"
grep -q "BEGIN ENCRYPTED PRIVATE KEY" "$stage/secure-boot.private.pem"
openssl req -new -x509 -sha256 -days 7305 -subj "/CN=Beonux Secure Boot/" -key "$stage/plain.pem" -out "$stage/secure-boot.crt"
for name in "${names[@]}"; do mv "${stage:?}/$name" "${folder:?}/$name"; done
echo "Made ${names[*]} in $folder."
echo "Fingerprint of the certificate: $(openssl x509 -in "$folder/secure-boot.crt" -noout -fingerprint -sha256 | cut -d= -f2)"

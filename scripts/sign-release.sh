#!/usr/bin/env bash
# Sign the draft that release.yml made. The owner runs this on their own computer.
#
# usage: sign-release.sh TAG DATABASE.kdbx [KEY_FILE]
#
# Both private keys and their password come out of the entry "Beonux release keys" in KeePassXC into a folder that is
# deleted at the end; the two keys are encrypted there too. Before anything is signed, the list of files must come from
# release.yml, and each file of the draft must have the digest that the list gives. The draft stays a draft.
set -euo pipefail
export LC_ALL=C
tag=${1:?usage: sign-release.sh TAG DATABASE.kdbx [KEY_FILE]}
database=${2:?missing the KeePassXC database}
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
repository=beonux/beonux-core
entry="Beonux release keys"
keys="$root/mkosi.extra/usr/share/beonux/keys"
keepass=${BEONUX_KEEPASS:-$(command -v keepassxc-cli || echo /Applications/KeePassXC.app/Contents/MacOS/keepassxc-cli)}
unlock=(-q)
if [[ -n "${3:-}" ]]; then unlock+=(-k "$3"); fi

umask 077
# A short path: the socket of the OpenPGP agent does not fit into a long one.
stage=$(mktemp -d /tmp/beonux-sign.XXXXXX)
export GNUPGHOME="$stage/gpg"
trap 'gpgconf --kill gpg-agent || true; rm -rf "${stage:?}"' EXIT
mkdir "$GNUPGHOME" "$stage/files"

echo "== The draft"
gh release download "$tag" --repo "$repository" --pattern SHA256SUMS --dir "$stage/files"
gh attestation verify "$stage/files/SHA256SUMS" --repo "$repository" --signer-workflow "$repository/.github/workflows/release.yml" \
    --source-ref "refs/tags/$tag" > /dev/null
echo "The list was made by release.yml from the tag $tag."
draft='select(.isDraft) | .assets[] | select(.name | startswith("SHA256SUMS") | not) | "\(.digest | ltrimstr("sha256:"))  \(.name)"'
gh release view "$tag" --repo "$repository" --json isDraft,assets --jq "$draft" | sort > "$stage/there"
[[ -s "$stage/there" ]] || { echo "There is no draft of $tag. A public release is not signed again." >&2; exit 1; }
sort "$stage/files/SHA256SUMS" | diff "$stage/there" - || { echo "The files of the draft are not the ones in its list." >&2; exit 1; }
echo "All $(wc -l < "$stage/there" | tr -d ' ') files of the draft are the ones in the list."

echo "== The keys"
# The password goes through a pipe, never on a command line that other programs can read.
IFS= read -rsp "Password of the database: " password; echo
in_keepass() { printf '%s\n' "$password" | "$keepass" "$1" "${unlock[@]}" "${@:2}"; }
in_keepass show -a Password "$database" "$entry" > "$stage/password"
for name in release-key.private.asc update-key.private.pem; do
    in_keepass attachment-export "$database" "$entry" "$name" "$stage/$name"
done
unset password
gpg --batch --quiet --pinentry-mode loopback --passphrase-file "$stage/password" --import "$stage/release-key.private.asc"
BEONUX_RELEASE_FINGERPRINT=$(gpg --show-keys --with-colons "$keys/beonux-release.pub" | awk -F: '$1 == "fpr" { print $10; exit }')
export BEONUX_RELEASE_FINGERPRINT BEONUX_UPDATE_KEY="$stage/update-key.private.pem" BEONUX_UPDATE_PASSWORD_FILE="$stage/password"
bash "$root/scripts/sign-list.sh" "$stage/files" "$keys/update-key.pem"

echo "== Into the draft"
gh release upload "$tag" --repo "$repository" --clobber "$stage/files/SHA256SUMS."{asc,gpg,mldsa}
echo "Done. The draft of $tag carries both signatures. It is not public: look at it, then publish it on GitHub."

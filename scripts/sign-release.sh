#!/usr/bin/env bash
# Sign the draft that release.yml made. The owner runs this on their own computer.
#
# usage: sign-release.sh TAG DATABASE.kdbx [KEY_FILE]
#
# The three private keys and their password come out of the entry "Beonux release keys" in KeePassXC into a folder that is
# deleted at the end. Before anything is signed, the tag must carry the owner's signature and lie on main with green
# checks, no issue and no alert may be open, this checkout
# must be that commit, the list of files must come from release.yml there, and each file of the draft must have the digest
# that the list gives. Then the start files get the signature for Secure Boot (sign_image.py, on Linux with mtools,
# sbsigntool and xz), and the new list gets the two for updates. The draft stays a draft. When only the upload breaks
# off, the signed files stay in a folder, and the next run sends them again.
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

stop() { echo "$1" >&2; exit 1; }

umask 077
# A short path: the socket of the OpenPGP agent does not fit into a long one.
stage=$(mktemp -d /tmp/beonux-sign.XXXXXX)
export GNUPGHOME="$stage/gpg"
# The unpacked image is too large for a /tmp that lies in memory.
work=${BEONUX_WORK:-/var/tmp}
files=$(mktemp -d "$work/beonux-files.XXXXXX")
signed="$work/beonux-signed-$tag"
trap 'gpgconf --kill gpg-agent || true; rm -rf "${stage:?}" "${files:?}"' EXIT
mkdir "$GNUPGHOME"
for program in mcopy sbsign sfdisk xz; do
    command -v "$program" > /dev/null || stop "$program is missing. The start files cannot be signed."
done

echo "== The tag"
# Whoever can push a tag brings a release.yml of their own with it, so its name proves nothing. The signature does.
[[ "$tag" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]] || stop "$tag is no tag of a release."
in_git() { git -C "$root" "$@"; }
in_git fetch --quiet --no-tags "https://github.com/$repository.git" "refs/tags/$tag:refs/tags/$tag" ||
    stop "The tag $tag on GitHub is missing, or not the one in this checkout."
in_git fetch --quiet --no-tags "https://github.com/$repository.git" refs/heads/main
commit=$(in_git rev-parse "$tag^{commit}")
in_git merge-base --is-ancestor "$commit" FETCH_HEAD || stop "The commit of $tag is not on main."
# The public keys and the programs that sign come from this checkout.
[[ "$(in_git rev-parse HEAD)" == "$commit" && -z "$(in_git status --porcelain)" ]] ||
    stop "This checkout is not the commit of $tag, or something in it was changed. Get it with: git switch --detach $tag"
name=$(in_git -c gpg.ssh.allowedSignersFile="$root/.github/allowed_signers" verify-tag --format='%(tag) %(contents:subject)' "$tag") || stop "The owner did not sign $tag."
[[ "$name" == "$tag beonux-core $tag" ]] || stop "The signed tag says '$name', not '$tag beonux-core $tag'."
# The list of keys comes from the same commit, so the owner compares this one with the key that they know.
key=$(in_git -c gpg.ssh.allowedSignersFile="$root/.github/allowed_signers" verify-tag "$tag" 2>&1 | grep -o 'SHA256:[^ ]*') ||
    stop "git does not say which key signed $tag."
echo "$tag is signed with the key $key. Is it not yours? Then stop here with Ctrl-C."
python3 "$root/scripts/release.py" preflight "$tag"
python3 "$root/scripts/release.py" open
echo "The commit of $tag is on main, its checks are green, and nothing is open."

echo "== The draft"
fresh="take $signed away if it is there, delete the draft on GitHub, let the job \"draft\" of release.yml run again for $tag, and start anew."
draft='select(.isDraft) | .assets[] | select(.name | test("^SHA256SUMS(\\.(asc|gpg|mldsa))?$") | not) | "\(.digest | ltrimstr("sha256:"))  \(.name)"'
gh release view "$tag" --repo "$repository" --json isDraft,assets --jq "$draft" | sort > "$stage/there"
[[ -s "$stage/there" ]] || stop "There is no draft of $tag. A public release is not signed again."
# The signed files lie on the computer that made them.
[[ -e "$signed" || "$(gh release view "$tag" --repo "$repository" --json assets --jq '.assets[] | .name')" != *SHA256SUMS.asc* ]] ||
    stop "This draft was signed already, on another computer or in a folder that is gone: $fresh"
# The lines of a list for the files that the owner signs (1), or for all others (0). The image for a USB stick, the same one as
# an .iso, and the file for updates hold what a computer starts.
lines() { awk -v signs="$2" '($2 !~ /\.usr/ && $2 ~ /\.((raw|iso)\.xz|efi)$/) == signs && $2 != "beonux.cer"' "$1" | sort; }

# Every file of the draft is the signed one, or the one that was tested. The upload takes long, and GitHub needs a moment
# to tell the digest of a file.
arrived() {
    local all='select(.isDraft) | .assets[] | "\(.digest | ltrimstr("sha256:"))  \(.name)"'
    (cd "$signed" && cat SHA256SUMS && sha256sum SHA256SUMS SHA256SUMS.{asc,gpg,mldsa}) | sort > "$stage/wanted"
    for _ in 1 2 3 4 5 6; do
        gh release view "$tag" --repo "$repository" --json isDraft,assets --jq "$all" | sort > "$stage/arrived"
        if cmp -s "$stage/wanted" "$stage/arrived"; then return; fi
        sleep "${BEONUX_WAIT:-10}"
    done
    diff "$stage/wanted" "$stage/arrived" >&2 || true
    stop "The draft does not hold what was signed. Run this again to send the files once more. If that changes nothing: $fresh"
}

# Send the folder of signed files to the draft, and write the notes with their sums.
into_draft() {
    echo "== Into the draft"
    local start=()
    while read -r _ name; do start+=("$signed/$name"); done < <(lines "$signed/SHA256SUMS" 1)
    python3 "$root/scripts/release.py" notes "$tag" "$signed" > "$stage/notes.md"
    gh release upload "$tag" --repo "$repository" --clobber "${start[@]}" "$signed/beonux.cer" \
        "$signed/SHA256SUMS" "$signed/SHA256SUMS."{asc,gpg,mldsa} ||
        stop "The upload broke off. The signed files are in $signed: run this again to send them."
    gh release edit "$tag" --repo "$repository" --notes-file "$stage/notes.md" > /dev/null
    arrived
    rm -rf "${signed:?}"
    echo "Done. The draft of $tag starts with Secure Boot on, and its list carries both signatures. It is not public: look at it, then publish it on GitHub."
}

if [[ -e "$signed" ]]; then
    # An earlier run signed these. Nobody else may have made or changed them, and the rest of the draft is still theirs.
    [[ -d "$signed" && ! -L "$signed" && -O "$signed" ]] || stop "$signed is not from this script. Look at it, and take it away."
    changed="The files in $signed are not the ones that were signed: $fresh"
    openssl pkeyutl -verify -pubin -inkey "$keys/update-key.pem" -rawin -in "$signed/SHA256SUMS" \
        -pkeyopt context-string:beonux-update -sigfile "$signed/SHA256SUMS.mldsa" > /dev/null || stop "$changed"
    (cd "$signed" && sha256sum --check --quiet --ignore-missing SHA256SUMS) || stop "$changed"
    diff <(lines "$stage/there" 0) <(lines "$signed/SHA256SUMS" 0) ||
        stop "The draft has other files than the ones that were signed: $fresh"
    into_draft
    exit
fi
gh release download "$tag" --repo "$repository" --pattern SHA256SUMS --dir "$files"
gh attestation verify "$files/SHA256SUMS" --repo "$repository" --signer-workflow "$repository/.github/workflows/release.yml" \
    --source-ref "refs/tags/$tag" --source-digest "$commit" --deny-self-hosted-runners > /dev/null
echo "The list was made by release.yml from the tag $tag."
sort "$files/SHA256SUMS" | diff "$stage/there" - || stop "The files of the draft are not the ones in its list: $fresh"
echo "All $(wc -l < "$stage/there" | tr -d ' ') files of the draft are the ones in the list."

echo "== The keys"
# The password goes through a pipe, never on a command line that other programs can read.
IFS= read -rsp "Password of the database: " password; echo
in_keepass() { printf '%s\n' "$password" | "$keepass" "$1" "${unlock[@]}" "${@:2}"; }
in_keepass show -a Password "$database" "$entry" > "$stage/password"
for name in release-key.private.asc update-key.private.pem secure-boot.private.pem; do
    in_keepass attachment-export "$database" "$entry" "$name" "$stage/$name"
done
unset password
gpg --batch --quiet --pinentry-mode loopback --passphrase-file "$stage/password" --import "$stage/release-key.private.asc"
BEONUX_RELEASE_FINGERPRINT=$(gpg --show-keys --with-colons "$keys/beonux-release.pub" | awk -F: '$1 == "fpr" { print $10; exit }')
export BEONUX_RELEASE_FINGERPRINT BEONUX_UPDATE_KEY="$stage/update-key.private.pem" BEONUX_UPDATE_PASSWORD_FILE="$stage/password"

echo "== The start files"
openssl pkey -in "$stage/secure-boot.private.pem" -passin "file:$stage/password" -out "$stage/secure-boot.pem" < /dev/null
openssl pkey -in "$stage/secure-boot.pem" -pubout -out "$stage/secure-boot.pub"
openssl x509 -in "$keys/secure-boot.crt" -noout -pubkey | cmp -s - "$stage/secure-boot.pub" ||
    stop "The key for Secure Boot does not fit the certificate in this repository."
start=()
while read -r _ name; do start+=("$name"); done < <(lines "$files/SHA256SUMS" 1)
gh release download "$tag" --repo "$repository" "${start[@]/#/--pattern=}" --dir "$files"
python3 "$root/scripts/sign_image.py" "$files" "$stage/secure-boot.pem" "$keys/secure-boot.crt"

echo "== The list"
bash "$root/scripts/sign-list.sh" "$files" "$keys/update-key.pem"

mv "$files" "$signed"
into_draft

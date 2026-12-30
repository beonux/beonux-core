#!/usr/bin/env bash
# Image policy: what must never ship in a beonux image.
#
# P0.13: no password that keeps working, and no automatic sign-in. The first
# account is made at the first start by beonux-create-account; its public
# password has already expired, so it only opens the question for a new one.
# P0.14: nothing personal. The image never fetches or applies anyone's
# dotfiles and never trusts mise configuration on a person's behalf.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

status=0
fail() {
    echo "[check] FAIL: $*" >&2
    status=1
}

# Every file that ends up in, or shapes, the image.
image_sources=(mkosi.conf mkosi.conf.d mkosi.postinst mkosi.profiles mkosi.extra scripts/build-local.sh)

echo "[check] Verifying no default credentials or autologin (P0.13)..."
if grep -rnE '^[[:space:]]*RootPassword=' mkosi.conf mkosi.conf.d mkosi.profiles; then
    fail "an image sets a root password"
fi
if grep -nE 'openssl passwd|>> *"?\$\{?ROOT\}?/etc/(passwd|shadow|group)' mkosi.postinst; then
    fail "mkosi.postinst provisions an account"
fi
if grep -rnE '^\[initial_session\]' mkosi.extra mkosi.postinst; then
    fail "greetd starts a session without a password"
fi
while IFS= read -r line; do
    fail "greetd runs a session as someone other than greeter: $line"
done < <(grep -rnE '^[[:space:]]*user[[:space:]]*=' mkosi.extra/etc/greetd mkosi.postinst |
    grep -vE '=[[:space:]]*"greeter"[[:space:]]*$' || true)
grep -q 'root:!\*:' mkosi.postinst || fail "mkosi.postinst does not lock root"
grep -q 'beonux-create-account.service' mkosi.postinst ||
    fail "mkosi.postinst does not enable beonux-create-account.service"
grep -qE '^chage --lastday 0 ' mkosi.extra/usr/libexec/beonux-create-account ||
    fail "the first account's public password does not expire at once"
grep -qE '^password +include ' mkosi.extra/etc/pam.d/greetd ||
    fail "the login screen cannot replace an expired password"
grep -qE '^ +beonux-greetd$' mkosi.conf ||
    fail "the image lacks the greetd that can replace an expired password"
grep -qx 'ExecStart=/usr/lib/beonux/greetd' packages/beonux-greetd/greetd.conf ||
    fail "the image starts a greetd that refuses an expired password"
[[ "$(grep -cE '^ +beonux-plymouthd$' mkosi.conf)" == 2 ]] ||
    fail "the image or its start system lacks the plymouth that does not crash as the start picture ends"
if grep -rnE '^enable (sshd|sshd.*[.]socket)' mkosi.extra/usr/lib/systemd/system-preset; then
    fail "SSH would accept connections before the first password is replaced"
fi

echo "[check] Verifying nothing personal is applied (P0.14)..."
# The one allowed use: `beonux-ctl dotfiles <repository>`, run by the
# person, on the repository they name (`repo`). QML is left out: the
# shell's settings only show text there, they run nothing.
while IFS= read -r line; do
    fail "the image applies or names personal dotfiles: $line"
done < <(grep -rnE --exclude='*.qml' --exclude='settings_search_index.json' \
    'chezmoi (init|apply|update)|mise trust --all|sebastienrousseau/dotfiles' \
    "${image_sources[@]}" cli/beonux-ctl/src || true)
[[ "$(grep -hoE '"chezmoi"[^)]*' cli/beonux-ctl/src/*.rs)" == '"chezmoi", &["init", "--apply", "--", repo]' ]] ||
    fail "beonux-ctl starts chezmoi in another way than on the repository that the person named"

exit "$status"

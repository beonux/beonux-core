#!/usr/bin/env bash
# Write what a new account finds in its terminal: short commands, colours and keys (D205).
# Usage: write-new-account.sh ROOT, for an image that has the package beonux-dotfiles.
#
# The image's own chezmoi writes the files, in a home that is empty: no settings of another person get in. What it
# reads and its work folder are not in the finished image (RemoveFiles in mkosi.conf).
set -euo pipefail

root=${1:?"Usage: write-new-account.sh ROOT"}
source=/usr/share/beonux/dotfiles/defaults
work=/usr/share/beonux/dotfiles/work

install -d "$root$work/home"
printf '[data]\nprofile = "beonux"\n' >"$root$work/chezmoi.toml"
chroot "$root" /usr/bin/env -i "HOME=$work/home" PATH=/usr/bin /usr/bin/chezmoi --source "$source" \
    --config "$work/chezmoi.toml" --destination "$work/home" --persistent-state "$work/state.db" \
    archive --format tar --exclude scripts,externals --output "$work/account.tar"
tar --extract --no-same-owner --file "$root$work/account.tar" --directory "$root/etc/skel"

for file in .bashrc .config/zsh/.zshrc .config/fish/config.fish; do
    test -s "$root/etc/skel/$file" || { echo "A new account would have no $file" >&2; exit 1; }
done
# The dotfiles are frozen, and two of their lines do not fit here. "cat" writes light grey letters on the light look
# of Terminal, so it takes the colours of Terminal itself. And wget stops when the file that WGETRC names is missing.
change() {
    local file="$root/etc/skel/$1"
    grep -q "$2" "$file" || { echo "$1 has no line $2 any more: look again at write-new-account.sh" >&2; exit 1; }
    sed "s|$2|$3|" "$file" >"$file.new"
    cat "$file.new" >"$file"
    rm "$file.new"
}
change .config/bat/config '^--theme=.*' '--theme="ansi"'
change .zshenv '^export WGETRC=.*' ''
# Nothing of a person: no name of theirs in git, no key, no address and no folder of theirs.
for file in .gitconfig .ssh .netrc .npmrc .claude .codex; do
    test ! -e "$root/etc/skel/$file" || { echo "A new account would get $file" >&2; exit 1; }
done
# Nothing of this build either: a shell would run a file from that folder, and anybody could make it.
if grep -rnF /usr/share/beonux/dotfiles/ "$root/etc/skel" >&2; then
    echo "A new account would get a folder of this build" >&2
    exit 1
fi
if grep -rnE '/Users/|[A-Za-z0-9._-]+@(gmail|icloud|outlook|users\.noreply)|PRIVATE KEY' "$root/etc/skel" >&2; then
    echo "A new account would get something personal" >&2
    exit 1
fi

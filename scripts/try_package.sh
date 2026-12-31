#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
#
# Build the package of beonux-ctl for this system from the source of a release, install it, ask the program for its
# version, and take it away again. It changes the system, so it runs as root in a container of CI.
#
#   scripts/try_package.sh SOURCE.tar.gz VERSION
#
# SOURCE is what GitHub makes from a tag: one folder, beonux-core-VERSION. Debian, Ubuntu, Fedora and Arch Linux are
# known.
set -euo pipefail

source=$(realpath "$1") version=$2
name=beonux-ctl folder=beonux-core-$version
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

try_debian() {
    export DEBIAN_FRONTEND=noninteractive
    apt-get update -qq
    apt-get install -qq -y --no-install-recommends build-essential ca-certificates > /dev/null
    tar -C "$work" -xf "$source"
    cd "$work/$folder"
    cp -r pkg/debian debian
    apt-get build-dep -qq -y --no-install-recommends "$PWD" > /dev/null
    if command -v rustup > /dev/null; then rustup toolchain install stable --profile minimal; fi
    dpkg-buildpackage -b -us -uc -nc
    # The container leaves manual pages out, and a person does not.
    apt-get install -y --no-install-recommends -o 'Dpkg::Options::=--path-include=/usr/share/*' \
        "$work/${name}_$version"-*.deb
    ask
    dpkg --verify "$name"
    apt-get purge -y "$name"
}

try_fedora() {
    dnf install -q -y rpm-build dnf5-plugins
    mkdir -p "$work/SOURCES"
    cp "$source" "$work/SOURCES/$folder.tar.gz"
    tar -C "$work" --strip-components=3 -xf "$source" "$folder/pkg/fedora/$name.spec"
    dnf builddep -q -y "$work/$name.spec"
    rpmbuild -bb --define "_topdir $work" "$work/$name.spec"
    # The container leaves manual pages out, and a person does not.
    dnf install -q -y --setopt=tsflags= "$work"/RPMS/*/"$name-$version"-*.rpm
    ask
    rpm -V "$name"
    dnf remove -q -y "$name"
}

try_arch() {
    cp "$source" "$work/$folder.tar.gz"
    tar -C "$work" --strip-components=3 -xf "$source" "$folder/pkg/arch/PKGBUILD"
    local depends=() makedepends=() checkdepends=()
    # shellcheck source=/dev/null
    . "$work/PKGBUILD"
    pacman -Syu --needed --noconfirm "${depends[@]}" "${makedepends[@]}" "${checkdepends[@]}" > /dev/null
    # makepkg refuses to be root.
    chown -R nobody "$work"
    (cd "$work" && runuser -u nobody -- env HOME="$work" makepkg)
    # The container leaves manual pages out, and a person does not.
    sed '/^NoExtract/d' /etc/pacman.conf > "$work/pacman.conf"
    pacman --config "$work/pacman.conf" -U --noconfirm "$work/$name-$version"-*.pkg.tar.*
    ask
    pacman -Qkk "$name"
    pacman -Rn --noconfirm "$name"
}

ask() {
    [ "$("$name" version)" = "$name $version" ]
    test -f "/usr/share/man/man1/$name.1.gz" || test -f "/usr/share/man/man1/$name.1"
    test -d "/usr/share/licenses/$name" || test -f "/usr/share/doc/$name/copyright"
}

# shellcheck source=/dev/null
. /etc/os-release
case $ID in
debian | ubuntu) try_debian ;;
fedora) try_fedora ;;
arch) try_arch ;;
*)
    echo "try_package.sh: $ID is not known here" >&2
    exit 2
    ;;
esac
if command -v "$name" || [ -e "/usr/share/licenses/$name" ]; then
    echo "try_package.sh: the package left something behind" >&2
    exit 1
fi
echo "$PRETTY_NAME: $name $version was built, installed, asked and taken away"

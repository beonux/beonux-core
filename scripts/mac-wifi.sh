#!/usr/bin/env bash
# Runs in macOS, on a Mac with a T2 chip: puts the Wi-Fi and Bluetooth files of this macOS on the Beonux USB stick.
#
#   bash mac-wifi.sh            the stick is found by itself; macOS asks for the password to open its start partition
#   bash mac-wifi.sh FOLDER     write the files into this folder instead
#
# The files belong to Apple, so Beonux cannot bring them. They go from this Mac to this stick and nowhere else.
# Start it without sudo: it asks for the password where it needs it.
# macOS has bash 3.2 and no Python, so this uses neither newer words of bash nor other programs.
set -euo pipefail
export COPYFILE_DISABLE=1 LC_ALL=C
source_=${BEONUX_MAC_FIRMWARE:-/usr/share/firmware}
chips="4355__s-C1 4364__s-B2 4364__s-B3 4377__s-B3"

stop() {
  echo "Stopped: $1" >&2
  exit 1
}

# Copy a file, unless it only points to the one that Linux falls back to by itself.
#   $1 file, $2 what it would point to, $3 new name
copy() {
  if [ -L "$1" ] && [ "$(readlink "$1")" = "$2" ]; then return 0; fi
  cat "$1" >"$work/$3"
}

# P-borneo-X3_M-HRPN_V-u__m-7.9.txt is asked for as apple,borneo-HRPN-u-7.9-X3.txt
settings() {
  local form='^P-([a-z0-9]+)(-([A-Z0-9]+))?_M-([A-Z0-9]+)_V-([a-z])__m-([0-9.]+)\.txt$'
  [[ "$(basename "$1")" =~ $form ]] || return 0
  local board=${BASH_REMATCH[1]} antenna=${BASH_REMATCH[2]} rest
  rest="${BASH_REMATCH[4]}-${BASH_REMATCH[5]}-${BASH_REMATCH[6]}"
  # Linux does not understand spaces around the name of a setting.
  sed -E -e 's/^[[:space:]]+//' -e 's/^([^=]*[^=[:space:]])[[:space:]]+=/\1=/' -e '/^$/d' "$1" \
    >"$work/$2,$board-$rest$antenna.txt"
}

wifi() {
  local chip folder start file name kind
  for chip in $chips; do
    folder="$source_/wifi/C-$chip"
    [ -d "$folder" ] || continue
    start="brcmfmac$(echo "$chip" | sed 's/__s-//' | tr 'BC' 'bc')-pcie.apple"
    for file in "$folder"/*; do
      name=$(basename "$file")
      case "$name" in
        *_gen*) continue ;;
        *.txt) settings "$file" "$start" ; continue ;;
        *.trx) kind=bin ;;
        *.clmb) kind=clm_blob ;;
        *.txcb) kind=txcap_blob ;;
        *.sig) kind=sig ;;
        *) continue ;;
      esac
      copy "$file" "${name%%[-.]*}.${name##*.}" "$start,${name%.*}.$kind"
    done
  done
}

# BCM4377B3_97.93.153_PCIE_Formosa_MFG_GEN_20230208_PROD.signed.bin is asked for as brcmbt4377b3-apple,formosa.bin
bluetooth() {
  local file name form='^BCM(4377)B3_.*_PCIE_([A-Za-z]+)_.*_PROD(K_R_\.ptb|\.signed\.bin)$'
  for file in "$source_"/bluetooth/BCM4377B3_*; do
    name=$(basename "$file")
    [[ "$name" =~ $form ]] || continue
    cat "$file" >"$work/brcmbt4377b3-apple,$(echo "${BASH_REMATCH[2]}" | tr '[:upper:]' '[:lower:]').${name##*.}"
  done
}

# Find the start partition of the one Beonux stick, only on a disk outside of the Mac. Close each other one that was
# opened for the look. Sets $stick to its folder and $opened to its name, if this script opened it.
find_stick() {
  local disk part at ours message errors='' closed=no
  for disk in $(diskutil list external physical | sed -n 's/^\(\/dev\/disk[0-9]*\).*/\1/p'); do
    part="${disk#/dev/}s1"
    ours=
    at=$(place "$part")
    if [ -z "$at" ]; then
      if ! message=$(sudo diskutil mount "$part" 2>&1); then
        closed=yes
        [ -z "$message" ] || errors="$errors$part: $message"$'\n'
        continue
      fi
      ours=$part
      at=$(place "$part")
    fi
    if ls "$at"/EFI/Linux/beonux*.efi >/dev/null 2>&1; then
      [ -z "$stick" ] || { leave "$ours" || true; stop "two Beonux sticks are plugged in. Take one out, and run this again"; }
      stick=$at opened=$ours
      continue
    fi
    ls "$at/" >/dev/null 2>&1 || closed=yes
    leave "$ours" || true
  done
  [ -z "$stick" ] || return 0
  if [ -n "$errors" ]; then printf '%s' "$errors" >&2; return 1; fi
  [ "$closed" = no ] || stop "macOS did not let this script read the stick. Run it again, and choose Allow when macOS \
asks whether Terminal may use files on a removable volume"
  stop "no Beonux stick is plugged in"
}

# Where the partition $1 is open, or nothing.
place() {
  diskutil info "$1" 2>/dev/null | sed -n 's/^ *Mount Point: *//p'
}

# Close the partition $1, if it has a name.
leave() {
  [ -z "$1" ] || sudo diskutil unmount "$1" >/dev/null 2>&1
}

[ -d "$source_/wifi" ] || stop "this macOS has no Wi-Fi files in $source_/wifi"
stick='' opened=''
work=$(mktemp -d)
trap 'rm -r "$work"; leave "$opened" || true' EXIT
wifi
bluetooth
count=$(find "$work" -type f | wc -l | tr -d ' ')
[ "$count" -gt 0 ] || stop "this macOS has no files for a Mac with a T2 chip"
ls "$work"/brcmfmac*.bin >/dev/null 2>&1 || stop "this macOS lacks the main file for the Wi-Fi, and without it the others do nothing"

if [ -n "${1:-}" ]; then
  mkdir -p "$1"
  cp "$work"/* "$1/"
  echo "$count files are in $1."
  exit 0
fi

echo "Looking for the Beonux stick. macOS may ask for your password."
find_stick
to="$stick/beonux/mac-files"
# Beonux takes the files only once, so it must never find half of them: they get their name when all are there.
rm -rf "$to.new"
mkdir -p "$to.new"
cp "$work"/* "$to.new/"
sync
# Keep the last complete set available if the stick is removed between renames.
if [ -d "$to" ]; then
  rm -rf "$to.previous"
  mv "$to" "$to.previous"
  sync
fi
if ! mv "$to.new" "$to"; then
  if [ -d "$to.previous" ]; then mv "$to.previous" "$to"; sync; fi
  stop "could not put the new Wi-Fi files in place"
fi
sync
rm -rf "$to.previous"
echo "$count files are on the stick."
name=$opened opened=''
if leave "${name:-$stick}"; then
  echo "Take the stick out. Beonux uses the files at its next start from it."
else
  echo "Eject the stick in Finder before you take it out. Beonux uses the files at its next start from it."
fi

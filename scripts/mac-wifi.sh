#!/usr/bin/env bash
# Runs in macOS, on a Mac with a T2 chip: puts the Wi-Fi and Bluetooth files of this macOS on the Beonux USB stick.
#
#   bash mac-wifi.sh            the key is found by itself; macOS asks for the password to open its start partition
#   bash mac-wifi.sh FOLDER     write the files into this folder instead
#
# The files belong to Apple, so Beonux cannot bring them. They go from this Mac to this key and nowhere else.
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

# The start partition of a Beonux key: only on a disk outside of the Mac.
find_key() {
  local disk part at
  for disk in $(diskutil list external physical | sed -n 's/^\(\/dev\/disk[0-9]*\).*/\1/p'); do
    part="${disk#/dev/}s1"
    sudo diskutil mount "$part" >/dev/null 2>&1 || continue
    at=$(diskutil info "$part" | sed -n 's/^ *Mount Point: *//p')
    if [ -n "$at" ] && ls "$at"/EFI/Linux/beonux*.efi >/dev/null 2>&1; then
      echo "$at"
      return 0
    fi
    sudo diskutil unmount "$part" >/dev/null 2>&1 || true
  done
  return 1
}

[ -d "$source_/wifi" ] || stop "this macOS has no Wi-Fi files in $source_/wifi"
work=$(mktemp -d)
trap 'rm -r "$work"' EXIT
wifi
bluetooth
count=$(find "$work" -type f | wc -l | tr -d ' ')
[ "$count" -gt 0 ] || stop "this macOS has no files for a Mac with a T2 chip"

to=${1:-}
if [ -z "$to" ]; then
  echo "Looking for the Beonux USB stick. macOS may ask for your password."
  key=$(find_key) || stop "no Beonux USB stick is plugged in"
  to="$key/beonux/mac-files"
fi
mkdir -p "$to"
cp "$work"/* "$to/"
sync
echo "$count files are in $to."
if [ -n "${key:-}" ]; then
  sudo diskutil unmount "$key" >/dev/null
  echo "Take the key out. Beonux uses the files at its next start from it."
fi

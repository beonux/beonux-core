#!/usr/bin/env bash
# Decide whether an image may be given to a person to test.
#
# usage: image-ready.sh <facts.lean from image-facts.py>
#
# Prints each rule, green or red, and then has Lean prove that all of them hold.
set -euo pipefail

facts="$(realpath "${1:?usage: image-ready.sh <facts.lean>}")"
proofs="$(cd "$(dirname "${BASH_SOURCE[0]}")/../proofs" && pwd)"
kept="$(mktemp)"
cp "$proofs/BeonuxGate/Facts.lean" "$kept"
trap 'cp "$kept" "$proofs/BeonuxGate/Facts.lean"; rm -f "$kept" "$kept.new"' EXIT
# Through a copy, so that the file in the tree can be given as well.
cat "$facts" > "$kept.new"
cp "$kept.new" "$proofs/BeonuxGate/Facts.lean"
cd "$proofs"
export PATH="$HOME/.elan/bin:$PATH"
ready=0
lake exe image-report || ready=1
lake build BeonuxGate || ready=1
exit "$ready"

# shellcheck shell=bash
# Sourced by everything that builds an image: one commit gives one date and one set of numbers for the disk, so that the
# same commit can be built twice and compared. AFTER is a number of seconds, for a test that needs a newer version of it.
repository=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
SOURCE_DATE_EPOCH=$(($(git -C "$repository" log -1 --format=%ct) + ${AFTER:-0}))
export SOURCE_DATE_EPOCH
seed=$(git -C "$repository" rev-parse HEAD | python3 -Ic 'import sys, uuid; print(uuid.uuid5(uuid.NAMESPACE_URL, sys.stdin.read().strip()))')
# shellcheck disable=SC2034 # read by the script that sources this
same=(--source-date-epoch="$SOURCE_DATE_EPOCH" --seed="$seed")

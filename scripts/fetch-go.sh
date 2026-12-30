#!/usr/bin/env bash
# Go downloads its compiler and libraries over the network, where a slow
# answer ended whole image builds. It still checks each download's hash.
fetch_go() {
    local attempt
    for attempt in 1 2 3 4 5; do
        go -C "$1" mod download && return
        [[ $attempt == 5 ]] || { echo "Download $attempt of 5 failed, trying again" >&2; sleep $((attempt * 5)); }
    done
    return 1
}
export -f fetch_go

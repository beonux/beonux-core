#!/usr/bin/env bash
# Coverage of the Rust program, measured with LLVM. scripts/coverage.py measures the Python programs.
# Enforces 100% region, function and line coverage of every program in cli/ and tools/.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

TMP_COV="$(mktemp -d)"
trap 'rm -rf "$TMP_COV"' EXIT

RUSTUP_SYSROOT="$(rustc --print sysroot)"
LLVM_BIN="$(find "$RUSTUP_SYSROOT/lib/rustlib" -type d -name bin 2>/dev/null | head -n1 || true)"
LLVM_PROFDATA="${LLVM_BIN:+${LLVM_BIN}/llvm-profdata}"
LLVM_COV="${LLVM_BIN:+${LLVM_BIN}/llvm-cov}"
if [ -z "$LLVM_PROFDATA" ] || [ ! -x "$LLVM_PROFDATA" ]; then
    LLVM_PROFDATA="$(command -v llvm-profdata || true)"
fi
if [ -z "$LLVM_COV" ] || [ ! -x "$LLVM_COV" ]; then
    LLVM_COV="$(command -v llvm-cov || true)"
fi

if [ -z "$LLVM_PROFDATA" ] || [ -z "$LLVM_COV" ]; then
    echo "[coverage] FAIL: llvm-profdata and llvm-cov are required." >&2
    exit 1
fi

# Every line, function and region of one program must run in its tests.
cover() {
    local folder=$1 crate=${1##*/} total bin
    local work="$TMP_COV/$crate"
    local objects=()
    echo "=== [coverage] Rust $folder LLVM coverage ==="
    CARGO_TARGET_DIR="$work/target" RUSTFLAGS="-C instrument-coverage" \
        LLVM_PROFILE_FILE="$work/%p-%m.profraw" \
        cargo test --manifest-path "$folder/Cargo.toml" --quiet
    "$LLVM_PROFDATA" merge -sparse "$work"/*.profraw -o "$work/all.profdata"
    while IFS= read -r bin; do
        objects+=(--object "$bin")
    done < <(
        find "$work/target/debug" -type f -executable \
            \( -name "$crate" -o -name "${crate//-/_}-*" -o -name 'cli_integration-*' \) \
            ! -name '*.d' ! -name '*.so' | sort -u
    )
    "$LLVM_COV" report --instr-profile="$work/all.profdata" \
        --ignore-filename-regex='(/rustc/|/\.cargo/|/tests/|_tests\.rs)' "${objects[@]:1}" > "$work/report"
    cat "$work/report"
    # Columns 4, 7 and 10: regions, functions and lines.
    total=$(awk '/^TOTAL[[:space:]]/ { print $4, $7, $10 }' "$work/report")
    if [ "$total" != "100.00% 100.00% 100.00%" ]; then
        echo "[coverage] FAIL: $folder has regions, functions and lines at: ${total:-unknown}; 100.00% each is needed" >&2
        exit 1
    fi
    echo "[coverage] PASS: $folder has 100.00% of regions, functions and lines."
}

cover cli/beonux-ctl
cover cli/beonux-install
cover tools/kyber-judge

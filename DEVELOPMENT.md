# Developing the system image

Clone the release branch using the [README](README.md#install). The image workflow pins the mkosi revision and defines the build host packages. The Arch userspace and CachyOS package selection live in mkosi.conf and the CPU profile directories.

## Run the source checks

The folder `.devcontainer` describes a container with everything that these checks need. GitHub builds it from nothing and runs `make test` in it whenever the folder changes, and from the first release on also every week. Without it, use Python 3 with NumPy and Pillow, Bash, Zsh, Make, Rust and Clippy. From the repository root run

```sh
make test
make bench
```

GitHub runs more than that on each change. To repeat a check that turned red, install the tool in the version that `.github/workflows/ci.yml` names, and run its line:

| Check on GitHub | Command | Tool |
| :--- | :--- | :--- |
| The gate (make check) | `make check` | `rust-code-analysis-cli` |
| No function gets harder to read | `python3 -I scripts/complexity_check.py` | `rust-code-analysis-cli` |
| Every line runs in a test | `make coverage` | `cargo-llvm-cov` |
| No crate with a known fault | `cargo deny --manifest-path cli/beonux-ctl/Cargo.toml --all-features --config deny.toml check`, and the same for `cli/beonux-install` and `tools/kyber-judge` | `cargo-deny` |
| Every file names its licence | `reuse lint` | `reuse` |
| Python lint (ruff) | `ruff check .` | `ruff` |
| Rust 1.85 | `cargo +1.85.1 test --locked --manifest-path cli/beonux-ctl/Cargo.toml`, and the same for `cli/beonux-install` | `rustup` |
| French | `beonux-i18n check cli/beonux-install/languages/fr.txt` | `beonux-i18n` |
| signing | `cd tests && python3 -m unittest test_update_signing test_sign_release` | OpenSSL 3.5, GnuPG, `sbsigntool`, `mtools` |

If you use [pre-commit](https://pre-commit.com/), `pre-commit install --hook-type pre-commit --hook-type pre-push` runs `make check` before each commit and `make test` before each push.

The tests validate the recipe, artwork generation, account setup, CLI and update targets. The benchmark measures build tools. Record its output with the commit and environment. For the image size and hardware test method see [benchmarks](docs/BENCHMARKS.md).

## Inspect an image build

Open the "Build & Test Beonux Candidates" check on the pull request and download the artefact `beonux-x86-64-v3`. Extract it in an empty directory, then run `sha256sum -c SHA256SUMS`. The mkosi manifest and CycloneDX SBOM record installed packages. Files added by the Beonux overlay are tracked in Git. The checksum checks the downloaded files against that build. The production signing and recovery checks are in [release verification](docs/RELEASE-CHECKS.md).

The v3 profile is built on a hosted x86-64 runner. The znver4 and v4 recipes require a compatible machine. Use [architecture](docs/ARCHITECTURE.md) to review the partition layout before running the image in a disposable VM.

## Review changes

Include the image ID, profile, package or service changed and the output from the relevant test. An update test also records the previous and selected boot entry, the health result and a digest of a test file in the writable home directory.

## Render the user manual

Install Pandoc and run `make docs`. Open `build/manual/index.html` or download the `beonux-core-manual` artefact from the CI run.

### Desktop inputs

The local and CI image builders both run `scripts/build-image-packages.sh`. The Shell recipe pins the Shell and Icons commits, checks that every Shell symbol resolves in the selected theme and builds the session executable with the assembled QML. The image ships the unmodified icon themes and their licence. At sign-in, beonux-makiniri starts the graphical session and the user service opens the packaged interface in `/usr/lib/beonux-shell`. To review a desktop update, update the source pins in `packages/beonux-shell/PKGBUILD` together, rebuild and verify the launcher and panel in a disposable guest.

The image workflow starts the finished x86-64-v3 image in QEMU and tests ten promises in parallel: `signin`, `screens`, `starts`, `update`, `rollback`, `tamper`, `install`, `trial`, `secureboot` and `store`. The `test-<case>` artefacts hold the screenshots and serial logs. To repeat one on Linux, decompress the full disk and run `make test-vm CASE=signin IMAGE=disk.raw` with QEMU and OVMF installed. `update` and `rollback` also need `NEXT=`, the folder of a newer build. `signin` needs accelerated graphics: install `qemu-system-modules-opengl`, `libegl1` and `libopengl0`, and run `sudo modprobe vgem` on a computer without a graphics card. Your account must be able to use `/dev/dri/renderD128`.

CI uses Zstandard level 3 for development images. Tagged builds use the repository setting of 19. The level affects download size and build time. The same checks run against the resulting disk.

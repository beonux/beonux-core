# What beonux-core takes from others, and why

`make check` compares the tables below with the files of this repository: a new dependency without a reason fails, and so does a line about one that is gone. A new one also needs the owner's yes, by name.

## In the image

The image is put together from packages of Arch Linux and CachyOS and from the other repositories of Beonux. [mkosi.conf](../mkosi.conf) names each package that we ask for, and [parts.toml](../parts.toml) says for each one what it does and what a person would miss without it. A test fails when one of the two has a line that the other lacks. System Settings and [beonux-inventory](https://github.com/beonux/beonux-inventory) show the same list, with everything that those packages bring along.

Our own programs come by exact commit, from the recipes in [packages](../packages).

## In our programs here

| Name | Version | Why |
| :--- | :--- | :--- |
| `beonux-decisions` | by commit | Decides whether a disk may be erased. It is ours, and proved |
| `beonux-settings-core` | by commit | Finds each text in the language of the person. It is ours |
| `kyberlib` | 0.0.27 | Checks the key exchange of OpenSSH against a second program, in tests only |

`beonux-ctl` takes no crate at all.

## For tests

| Name | Version | Why |
| :--- | :--- | :--- |
| `libfuzzer-sys` | 0.4 | Runs the fuzz targets, which are in no image |
| `gcr.io/oss-fuzz-base/base-builder-rust` | by digest | Builds the fuzz targets for ClusterFuzzLite |
| `google/clusterfuzzlite` | by commit | Runs the fuzz targets on each pull request |
| `leanprover/lean-action` | by commit | Checks the proofs in `proofs` |
| `rust-code-analysis-cli` | 0.0.25 | Measures how hard a function is to read |
| `cargo-deny` | 0.20.2 | Refuses a crate with a known fault or another licence |
| `beonux-i18n` | by commit | Checks the French words. It is ours |
| `ubuntu` | 26.04, by digest | The development container, and the test of the package of `beonux-ctl` |
| `debian` | trixie, by digest | The test of that package on Debian |
| `fedora` | 44, by digest | The test of that package on Fedora |
| `archlinux` | base-devel, by digest | The test of that package on Arch Linux |

NumPy and Pillow, in [requirements-checks.txt](../.github/requirements-checks.txt), draw and measure wallpapers in tests. `ruff`, in [ruff.txt](../.github/ruff.txt), checks our Python. All three come with their checksums.

`reuse` 6.3.0, with `chardet` 7.8.0, checks that every file names its licence. Both run on GitHub only.

## For building and releases

| Name | Version | Why |
| :--- | :--- | :--- |
| `actions/checkout` | by commit | Fetches the source |
| `actions/download-artifact` | by commit | Reads the images and measurements made by the same workflow run |
| `actions/upload-artifact` | by commit | Keeps the image and the results of its tests |
| `actions/attest-build-provenance` | by commit | Signs who built the files of a release |
| `github/codeql-action` | by commit | Looks for weaknesses, and takes the reports of the other scanners |
| `ossf/scorecard-action` | by commit | Measures how this repository is kept |

[mkosi](https://github.com/systemd/mkosi) puts the image together. It comes from its own repository, by commit, and [install-mkosi.sh](../scripts/install-mkosi.sh) repairs one fault in it: it could leave out a driver that another one needs. [build-release.yml](../.github/workflows/build-release.yml) lists the packages of Ubuntu that it needs.

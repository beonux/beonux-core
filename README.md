<!-- SPDX-License-Identifier: MIT OR Apache-2.0 -->

<p align="center">
  <img src="https://cloudcdn.pro/beonux-icons/v1/logos/beonux-icons.svg" alt="Beonux b logo" width="128" />
</p>

<h1 align="center">beonux-core</h1>

<p align="center">
  Beonux is a free Linux desktop whose windows sit side by side in one row. Try it from a USB stick before you install it.
</p>

<p align="center">
  <a href="https://github.com/beonux/beonux-core/actions"><img src="https://img.shields.io/github/actions/workflow/status/beonux/beonux-core/ci.yml?event=pull_request&amp;style=for-the-badge&amp;logo=github" alt="Build" height="28" /></a>
  <a href="https://github.com/beonux/beonux-core/tree/main"><img src="https://img.shields.io/badge/source-v0.0.1-fc8d62?style=for-the-badge&amp;logo=github" alt="Source v0.0.1" height="28" /></a>
  <a href="docs/ARCHITECTURE.md"><img src="https://img.shields.io/badge/docs-guide-4349C8?style=for-the-badge&amp;labelColor=555555&amp;logo=readthedocs" alt="Docs" height="28" /></a>
  <a href="https://scorecard.dev/viewer/?uri=github.com/beonux/beonux-core"><img src="https://img.shields.io/ossf-scorecard/github.com/beonux/beonux-core?style=for-the-badge&amp;label=OpenSSF%20Scorecard&amp;logo=openssf" alt="OpenSSF Scorecard" height="28" /></a>
  <a href="https://www.bestpractices.dev/projects/19052"><img src="https://img.shields.io/cii/percentage/19052?style=for-the-badge&amp;label=OpenSSF%20Best%20Practices&amp;logo=openssf" alt="OpenSSF Best Practices" height="28" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT%20OR%20Apache--2.0-blue.svg?style=for-the-badge" alt="Original code licence: MIT OR Apache-2.0" height="28" /></a>
  <a href="#requirements"><img src="https://img.shields.io/badge/Linux-93450a.svg?style=for-the-badge&amp;logo=linux" alt="Linux" height="28" /></a>
</p>

<p align="center">
  <img src="https://cloudcdn.pro/beonux-shell/v1/images/demo-1200-0.0.1.webp" alt="Beonux Shell. Open the launcher and control centre, then switch from Dusk to Porcelain." width="100%" />
</p>

---

## Contents

**Getting started**

- [Install](#install)
- [Requirements](#requirements)
- [Quick Start](#quick-start)

**The beonux-core ecosystem**

- [The beonux-core ecosystem](#the-beonux-core-ecosystem)

**Desktop reference**

- [Capabilities at a glance](#capabilities-at-a-glance)
- [Ecosystem comparison](#ecosystem-comparison)
- [Benchmarks](#benchmarks)
- [Features](#features)
- [Configuration](#configuration)
- [Examples](#examples)

**Operational**

- [When not to use beonux-core](#when-not-to-use-beonux-core)
- [Development](#development)
- [Security](#security)
- [Documentation](#documentation)
- [Stability guarantees](#stability-guarantees)
- [License](#license)

---

## Install

**New to Beonux?** [See the workspace](https://github.com/beonux/beonux-shell/tree/main#see-it-in-action). Version 0.0.1 is in development. When the first signed release is available, the [USB guide](docs/LIVE-ISO.md) takes you from the [releases page](https://github.com/beonux/beonux-core/releases) to your first sign-in.

**Try a development image in a VM.** Open a [PC candidate run](https://github.com/beonux/beonux-core/actions/workflows/build-release.yml) and check its branch, commit and guest test results. Sign in to GitHub to download the `beonux-x86-64-v3` artefact from that run. [Test an image](docs/TESTING-AN-IMAGE.md) explains how to verify the checksums, choose the whole disk file and boot a disposable virtual machine.

**Building your own image?** Start with a clean checkout.

```sh
git clone https://github.com/beonux/beonux-core.git
cd beonux-core
```

---

## Requirements

Use a Linux build host with Make, Bash, Zsh, Python, NumPy, Pillow, Rust, Clippy and mkosi. The [image workflow](.github/workflows/build-release.yml) lists the packaging tools and mkosi revision. Use a disposable build environment. The wrapper can delegate to a Linux VM from macOS.

| Start with | Intended hardware | Check before booting |
| :--- | :--- | :--- |
| `x86-64-v3` | Compatible Intel and AMD PCs, including some Intel Macs | Check the full v3 instruction set, UEFI, Wi-Fi, keyboard and storage support. Apple silicon uses a different architecture. |
| `znver4` | AMD Zen 4 and Zen 5, for people who build the image themselves | Check the processor model and firmware settings. |

The command-line tools build with **Rust 1.85** or later, the version of Debian Stable, and CI tests them with it (one tool of the tests needs 1.89). It rises only when Debian Stable does, or for a feature that the code uses, and the changelog says so.

The download is `x86-64-v3`, and it runs on Zen 4 and Zen 5 too. The source also has profiles for x86-64-v4 and for NVIDIA cards. No download holds the NVIDIA driver, and nobody has tried it on such a card.

---

## Quick Start

```sh
make help
make test
```

Start with the policy checks and tests. They inspect the recipe without installing an image. On Linux, select a profile when you are ready to build. The default is `x86-64-v3`, the profile that CI builds and tests.

---

## The beonux-core ecosystem

Start with the [Beonux website](https://beonux.com/) for a tour of the desktop, or read the [USB guide](https://github.com/beonux/beonux-core/blob/main/docs/LIVE-ISO.md) to try it on your computer.

| Component | Purpose | Use case |
| :--- | :--- | :--- |
| [beonux.github.io](https://github.com/beonux/beonux.github.io) | The website, beonux.com. | Discover |
| [beonux-wiki](https://github.com/beonux/beonux-wiki) | The handbook, from the first start to troubleshooting. | Discover |
| [beonux-typography](https://github.com/beonux/beonux-typography) | How Beonux uses type, as a website in English and French. | Discover |
| [beonux-core](https://github.com/beonux/beonux-core) | The system image, its installer and its image tests. | Install |
| [beonux-mac](https://github.com/beonux/beonux-mac) | A Mac app that puts Beonux beside macOS. In preparation. | Install |
| [beonux-iso](https://github.com/beonux/beonux-iso) | The earlier builder of a live USB key. Archived: beonux-core does this now. | Install |
| [beonux-calamares](https://github.com/beonux/beonux-calamares) | The earlier graphical installer. Archived: beonux-core does this now. | Install |
| [beonux-shell](https://github.com/beonux/beonux-shell) | The top bar, dock, launcher, control centre and lock screen. | Desktop |
| [beonux-makiniri](https://github.com/beonux/beonux-makiniri) | The window manager of Beonux, and a Mac app with the same layout. | Desktop |
| [beonux-settings](https://github.com/beonux/beonux-settings) | System Settings, one app for every setting. | Desktop |
| [beonux-ai](https://github.com/beonux/beonux-ai) | The assistant whose model stays on your computer. | Desktop |
| [beonux-fonts](https://github.com/beonux/beonux-fonts) | Beonux Sans, its terminal cut, and fonts for other languages. | Desktop |
| [beonux-icons](https://github.com/beonux/beonux-icons) | The icons, for light and dark. | Desktop |
| [beonux-wallpapers](https://github.com/beonux/beonux-wallpapers) | The wallpapers, each for light and dark. | Desktop |
| [beonux-plymouth](https://github.com/beonux/beonux-plymouth) | The picture while the computer starts. | Desktop |
| [beonux-common](https://github.com/beonux/beonux-common) | The code that the Beonux apps share. In preparation. | Apps |
| [beonux-preview](https://github.com/beonux/beonux-preview) | Pictures and PDF files. In preparation. | Apps |
| [beonux-video](https://github.com/beonux/beonux-video) | Video Player. In preparation. | Apps |
| [beonux-music](https://github.com/beonux/beonux-music) | Audio Player. In preparation. | Apps |
| [beonux-terminal](https://github.com/beonux/beonux-terminal) | Terminal, for people who type commands. In preparation. | Apps |
| [beonux-calculator](https://github.com/beonux/beonux-calculator) | Calculator, with exact fractions, units and a list of sums. In preparation. | Apps |
| [beonux-calendar](https://github.com/beonux/beonux-calendar) | Calendar, kept in one file on the computer. In preparation. | Apps |
| [beonux-clock](https://github.com/beonux/beonux-clock) | Clock: world times, alarms, a stopwatch and timers. In preparation. | Apps |
| [beonux-qr](https://github.com/beonux/beonux-qr) | QR codes, as a Rust library. | System |
| [beonux-passkey](https://github.com/beonux/beonux-passkey) | Passkeys kept on the computer. In preparation. | System |
| [beonux-decisions](https://github.com/beonux/beonux-decisions) | The rules for updates and for going back, with their proofs. | System |
| [beonux-upgrade](https://github.com/beonux/beonux-upgrade) | Updates: look for one, try it, keep it or go back. | Maintenance |
| [beonux-recovery](https://github.com/beonux/beonux-recovery) | Tools that repair a computer that does not start. | Maintenance |
| [beonux-press](https://github.com/beonux/beonux-press) | Pictures, artwork and facts for reviewers. | Project |
| [beonux-inventory](https://github.com/beonux/beonux-inventory) | Search everything that Beonux is made of. | System |
| [beonux-i18n](https://github.com/beonux/beonux-i18n) | The words of every translation, their style rules and one check. | Project |
| [.github](https://github.com/beonux/.github) | The page of the organisation and the rules of the community. | Project |

---

## Capabilities at a glance

| Area | Capability | Status |
| :--- | :--- | :--- |
| System image | Choose a CPU profile and inspect the protected system files | Build recipe |
| Live USB | Try the desktop before choosing a disk | Preview |
| Updates | Install a new version beside the one in use. If it does not start, the computer starts the one before | Tested in a virtual machine for each image |
| First login | Start with familiar shortcuts and keep your own changes | Default files |
| Desktop | Find an app or switch between Dusk and Porcelain | Works; the pictures show an older version |
| Icons | Recognise the same controls in either palette | Separate artwork licence |

---

## Ecosystem comparison

| Project | Start here for | What you get | What you need |
| :--- | :---: | :---: | :---: |
| x86-64-v3 | A compatible Intel or AMD PC | A broader CPU baseline | Full v3 support |
| znver4 | A Zen 4 or Zen 5 PC | AMD-tuned packages | You build it yourself |

See [the comparison](docs/COMPARISON.md) for the evidence and limits.

---

## Benchmarks

| Scenario | Result | Environment |
| :--- | ---: | :--- |
| From the password to the desktop | 2.6 s | Median of five, virtual machine of GitHub, image of 31 December 2026 |
| From Return in the launcher to the window of a terminal | 0.29 s | The same |
| USB boot to a usable launcher | Not measured yet (target: 60 seconds) | None yet |

See [how to measure it](docs/BENCHMARKS.md).

---

## Features

### A core that stays in place

An editor, a browser and a terminal can change every day. Your system files have a different job. Beonux builds them into a read-only EROFS image at `/usr`. The dm-verity recipe pairs that image with integrity data so the kernel can check blocks as it reads them. Btrfs keeps your documents in `/home` and changing state in `/var` writable.

The CachyOS kernel and CPU-specific repositories give you a build for your processor. Compare the same workload on the same hardware before drawing conclusions about speed.

An update goes into a second slot, and the version you use stays. The boot entry of the new version has three tries. The health service approves it only when the login screen has run for ten seconds without a restart and no unit has failed. Otherwise the computer returns to the version before. Each image goes through an update and such a return in a virtual machine; a real computer has not done it yet. The check does not tell whether you can sign in, so keep a separate backup of your files.

### Give your windows room

Open a terminal with **Super + Enter** and your files with **Super + Alt + E**. The windows stand beside each other. Open another app and the row grows sideways. Your first two windows keep their width. Go left with **Super + Alt + Left**, right with **Super + Alt + Right**, or see all windows with **Super + Tab**. Super with a letter belongs to the app: **Super + C** copies.

Use **Super + Alt + Space** for the control centre. In **System Settings → Appearance**, choose dark for a dark room or light for daylight. Contrast and motion have separate switches under **Accessibility**.

### Keep the tools you like

Save a trusted AppImage in `~/Applications`. Check the publisher’s signature or checksum, give the file permission to run and open it. Apps that follow XDG conventions keep preferences in `~/.config` and data in `~/.local/share`. Each app decides which paths it uses. An AppImage runs with your permissions.

For development, the image recipe includes Distrobox and Podman. Create an Arch environment, then use pacman inside it. You can also review and build AUR packages there. The container shares your home directory by default. Treat its packages as software with access to your files.

### Post-quantum protection for SSH

When you connect to a compatible server, the SSH client prefers `mlkem768x25519-sha256`. It combines ML-KEM-768 with X25519 to help protect recorded sessions against future decryption. Older servers can negotiate a fallback, including a classical exchange. Check the negotiated algorithm on a real connection before relying on it. This policy covers SSH key exchange. It makes no promise about disk encryption, web traffic or every app.

[How OpenSSH handles post-quantum key agreement](https://www.openssh.com/pq.html)

---

## Configuration

**Search and local answers.** The search tool uses a SQLite FTS5 index at `~/.local/share/beonux/search.db`. It reads no file of yours before you allow it in System Settings, on the page of Beonux AI. To leave files out, write their names or folders into a file named `.aiignore` in your home folder, one on each line. In Zsh, **Shift + Tab** suggests a command. Read it before pressing Enter. Suggestions and answers come from [beonux-ai](https://github.com/beonux/beonux-ai), which is off until you turn it on.

Start with [mkosi.conf](mkosi.conf) for the package list, [profiles](mkosi.profiles/) for CPU selection and [partition recipes](mkosi.repart/) for storage. Read the [release checks](docs/RELEASE-CHECKS.md) before building. The installer, an update and the way back are each tried in a virtual machine for every image that CI builds. Nobody has tried them on a real computer yet.

---

## Examples

**On a disposable build host**, build a v3 image and start the virtual machine test.

```sh
make build PROFILE=x86-64-v3
make test-vm PROFILE=x86-64-v3
```

**Inside the guest**, inspect what actually booted.

```sh
findmnt -T /usr -o TARGET,SOURCE,FSTYPE,OPTIONS
findmnt -T /home
findmnt -T /var
lsblk -o NAME,TYPE,FSTYPE,MOUNTPOINTS
bootctl list
systemctl status beonux-health.service
ss -tulnp
```

Look for a read-only EROFS mount at `/usr` and confirm the verity mapping separately. Check the boot entries and service result. No program listens for other computers on a fresh system. Lines with `127.0.0.53` and `127.0.0.54` are the service that looks up names, for this computer alone. Review every other socket, UDP too. An inbound firewall rule alone cannot establish that result.

**For a development project**, create a user container on an installed image with Podman and Distrobox. This downloads the Arch image.

```sh
distrobox create --name work --image docker.io/library/archlinux:latest
distrobox enter work
```

Inside the container, `pacman -Q` lists its packages. Type `exit` to return. Review any AUR build instructions before running them.

---

## When not to use beonux-core

Do not build beonux-core yourself to try Beonux for the first time: the download on a USB stick does that and changes nothing on your disk. It is also not a base for another distribution, because its image format can still change.

Keep a working system and an independent backup. The preview is unsuitable as your only recovery environment. The installer always encrypts the part for your files. The USB stick and an image that you start in a virtual machine are not encrypted.

---

## Development

```sh
make test
```

Use `make bench` to measure the developer tools. For startup, record firmware, CPU, image hash and USB model. Time three cold boots from selecting the entry to typing in the launcher. Publish all runs with the median. Keep build times separate from startup and application latency.

---

## Security

Report a fault with the [private form](https://github.com/beonux/beonux-core/security/advisories/new), and keep it out of public issues. [SECURITY.md](SECURITY.md) says what to send and when you hear from us.

The optional AI service of [beonux-ai](https://github.com/beonux/beonux-ai) looks for a model at `~/.local/share/beonux/models/default.gguf`. When running, it listens on a socket that only you can open, and on no port.

The default firewall drops unsolicited inbound traffic with explicit exceptions. Verify the live sockets and the trusted source of the verity root hash. The [first-login script](mkosi.extra/usr/libexec/beonux-first-login) fetches Chrome from Flathub, and only after you have switched that on. See [the SSH preferences](mkosi.extra/etc/ssh/ssh_config.d/10-beonux-pqc.conf).

The parts that read files from outside are fed damaged input by ClusterFuzzLite. [How far to trust the checks](docs/ASSURANCE.md) says what that covers and what it does not.

---

## Documentation

- [Core user manual](docs/USER-MANUAL.md)
- [Developer setup](DEVELOPMENT.md) and [contributor guidance](CONTRIBUTING.md)
- [Architecture](docs/ARCHITECTURE.md) and [decision records](docs/adr/README.md)
- [Release verification](docs/RELEASE-CHECKS.md)
- [Check who signed a download](docs/VERIFYING.md), [what we take from others](docs/DEPENDENCIES.md) and [packaging](docs/PACKAGING.md)
- [How far to trust the checks](docs/ASSURANCE.md)
- [Implementation plan](docs/IMPLEMENTATION-PLAN.md) and [design system](docs/DESIGN-SYSTEM.md)
- [Desktop tour and full-size screenshots](https://github.com/beonux/beonux-shell/tree/main#see-it-in-action)
- [Beonux organisation](https://github.com/beonux)

---

## Stability guarantees

Versions go up by 0.0.1, and the layout of the image, the commands and the settings may change between any two of them. [CHANGELOG.md](CHANGELOG.md) says what did. An update keeps your files and the version before it, and both are tested on every image. Do not mix an installer, checksums and disk image from different versions.

We haven't set a support period yet, so don't rely on Beonux as your only computer.

---

## License

Choose the [MIT License](LICENSE-MIT) or [Apache License 2.0](LICENSE-APACHE) for original Beonux code. Bundled software and artwork have their own terms. See the [licence scope](LICENSE). Each release has files named `sources-1.tar`, `sources-2.tar` and so on at their end, with the source of every part whose licence asks for it.

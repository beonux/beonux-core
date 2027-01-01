# How far to trust the checks

Each promise of Beonux Core is checked in one of three ways. This page says which, and what is left over.

## Tried on the finished image

GitHub builds the image and starts it in a virtual computer, for every change. These tests use the file that a person would download, not the source.

| Promise | The Test |
| :--- | :--- |
| The computer starts, and a person can sign in and change the first password | `signin` |
| The desktop runs on two screens, with its keys and windows. All of it without a network card, from the first start and the first password | `screens` |
| An update arrives, starts, and is kept | `update` |
| An update that does not work goes back to the version before | `rollback` |
| A changed system or a changed update is refused, and without its disk the system stops | `tamper` |
| The installer writes an encrypted disk, and the disk opens with the password and with the recovery key | `install` |
| The person can try an update and refuse it | `trial` |
| The signed image starts with Secure Boot on, and one changed bit stops it | `secureboot` |
| The image starts from a disc drive as well, and installs from there | `disc` |
| A computer that loses its network card still starts, a person signs in, and an app opens | `starts` |

Two more, `starts` and `store`, depend on the speed of GitHub's computers and on Flathub. They may fail without stopping the others, so a person reads them before a release.

## Proved with Lean

`make lean` checks the proofs in [proofs](../proofs). Lean's kernel checks each step, no step may be left out, and `scripts/check.sh` refuses the words that would do so.

| Proof | What it says |
| :--- | :--- |
| [Security.lean](../proofs/BeonuxProofs/Security.lean) | A system that did not pass its trial never becomes the one to go back to. When the tries run out, the computer returns to the last good one. An accepted file name in a list of checksums holds no folder; the program that reads the list is in beonux-upgrade |
| [Version.lean](../proofs/BeonuxProofs/Version.lean) | Version numbers compare as people expect, also from 0.0.999 to 0.1.0 |
| [Pin.lean](../proofs/BeonuxProofs/Pin.lean) | A window that stays at one side never covers the others |
| [Gtk3Colours.lean](../proofs/BeonuxProofs/Gtk3Colours.lean) | Every text in the older apps stands out from its ground by at least 7 to 1 |
| [BeonuxGate](../proofs/BeonuxGate) | The sizes, colours and limits that a finished image has to meet before a person tests it |

**These proofs speak about models, not about the programs themselves.** A model is a short description of the rule in Lean. Someone could change the program and leave the model as it is. Two of them cannot drift apart: a test compares the colours with the real style sheets, and the gate reads its facts from the finished image. For the others, ordinary tests and fuzzing check the program.

Where a wrong answer could lose data, the rule itself lives in [beonux-decisions](https://github.com/beonux/beonux-decisions). There the proof is about the code that runs, and [its own page](https://github.com/beonux/beonux-decisions/blob/main/docs/ASSURANCE.md) says how far that goes.

## Tried on the source

Every line of our Rust and Python has to run in a test, and GitHub refuses a change that leaves one out. A line that ran is not a line that was tested for everything. Four fuzz targets feed damaged input to the parsers of this repository: what a person types, what the system says about itself, and the disks and the source of the installer. The files of an update are read by [beonux-upgrade](https://github.com/beonux/beonux-upgrade), which has fuzz targets of its own. Each input that found a fault stays in `fuzz/corpus` and runs again with every change.

## What is not covered

- **Real computers.** A virtual computer has no Wi-Fi, no battery and one kind of graphics. [HARDWARE.md](HARDWARE.md) lists what has to be tried on a real one. No result is recorded there yet.
- **Other people's code.** The kernel, systemd, OpenSSL and the packages of Arch Linux and CachyOS come as they are. The build checks the signatures of the packages. We do not examine or prove what is in them.
- **The signature of `/usr`.** It still carries a throwaway key. Nothing relies on it, because the signed start file holds the hash of `/usr`.
- **An outside look.** Nobody outside the project has examined Beonux for security yet.

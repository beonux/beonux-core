# Threat Model: Beonux OS Core (`beonux-core`)

## Scope and Trust Boundaries

This document defines the STRIDE threat model for `beonux/beonux-core`.
Primary security risks in scope: Tampered `/usr` image, unverified update manifest, malicious CLI arguments, and unauthorized network listeners.

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 48, "rankSpacing": 76}}}%%
flowchart TB
    EXT["<b>Input not trusted</b><br/>Files and downloads"]:::ingress
    READ["<b>Strict reading</b><br/>Refuses the unknown"]:::security
    CORE["<b>beonux-core</b><br/>Rules proven in Lean 4"]:::control
    CI["<b>CI</b><br/>Actions pinned to a commit"]:::control
    OUT["<b>Result</b><br/>Checked files and a report"]:::storage
    EXT --> READ
    READ --> CORE
    CORE --> OUT
    CI -.-> OUT
    classDef ingress fill:#E8F0FE,stroke:#1D4ED8,stroke-width:2px,color:#0F172A
    classDef control fill:#FEF3E2,stroke:#9A4A00,stroke-width:2px,color:#0F172A
    classDef security fill:#E7F6EC,stroke:#166534,stroke-width:2px,color:#0F172A
    classDef storage fill:#EEF2F6,stroke:#334155,stroke-width:2px,color:#0F172A
```

Figure 1. Where trust begins - input is read strictly before beonux-core uses
it, and CI checks the result.

**Legend:** blue is what is not trusted, green is a check, amber is what does
the work, grey is what is kept. A solid line is the way of the data, a dotted
line is a check from outside.

**Terms & units:** CI: continuous integration, the checks GitHub runs. Lean 4: a
language in which a proof is checked by a program. Pinned: fixed to one exact
version by its commit.

## STRIDE Analysis and Control Traceability

| Category | Threat Scenario | Mitigation Control | Verification Evidence |
| :--- | :--- | :--- | :--- |
| **Spoofing** | Forged upstream commits, tags, or CI actions | 40-char SHA-pinned workflows, commits on `main` signed with SSH keys, explicit `permissions` | The pins that `scripts/check.sh` checks, [VERIFYING.md](VERIFYING.md) |
| **Tampering** | Corrupted artifacts, path traversal, or silent drift | SHA-256 verification, SPDX 2.3 SBOM, REUSE 3.3 metadata, strict relative path validation | `scripts/sbom.py`, `Security.lean` (`safe_filename_no_slash`, `safe_filename_no_dotdot`, `valid_sha256_exact_length`) |
| **Tampering** | A forged update | Two signatures on the list of each release, Ed25519 and ML-DSA-87. Without both nothing is installed | `expect_two_signatures` in `scripts/vm_second.py`, on each image |
| **Repudiation** | Unattributed changes or unverifiable build state | Signed git history, and a list of all files that is the same every time | `make sbom`, `git log --show-signature` |
| **Information Disclosure** | Secret leaks, unintended network exposure, active SVG/XSS | No program listens to other computers, except while a person looks for printers. A firewall closes the rest; least-privilege workflow tokens, inert asset validation | `test_nothing_comes_in_by_itself` in `tests/test_system_files.py`, which reads the rules of the firewall; the sign-in test, which looks for open ports; CodeQL |
| **Denial of Service** | Malformed inputs crashing parsers or exhausting resources | Bounded parsing, ClusterFuzzLite continuous fuzzing, benchmark regression suites | `fuzz/`, `.github/workflows/cflite-*.yml`, `make bench` |
| **Elevation of Privilege** | Unsafe shell expansion, unsafe memory, or broken rollback | `#![forbid(unsafe_code)]` (Rust), atomic A/B rollback | `Security.lean` (`exhausted_tries_rolls_back`, `unhealthy_never_changes_blessed`), the rollback test of each image |

## The Computer in Other Hands

| Threat | What Stops It | What Stays Open | Evidence |
| :--- | :--- | :--- | :--- |
| A computer is lost or stolen while it is off | The installer always encrypts the part with your files, with LUKS2. It opens with the passphrase or the recovery key | A short passphrase can be guessed. A computer that sleeps has its files open behind the lock screen | `expect_encrypted` in `scripts/vm_install.py` |
| Somebody changes the start partition, which is not encrypted | With Secure Boot the firmware starts only a signed start menu and a signed system | With Secure Boot off, nothing notices it | `scripts/vm_secure_boot.py` |
| A Mac with a T2 chip | Nothing: it starts Beonux only with "No Security" | Somebody who has the Mac in hand can start another system | [MAC.md](MAC.md) says so |
| A USB stick with Beonux is lost | Nothing: what is saved on it is not encrypted | Everything on it can be read | [LIVE-ISO.md](LIVE-ISO.md#try-it) says so |
| The installer erases the wrong disk | It offers no disk that is in use, names each one, and waits for a typed word | A person can still choose the wrong one | `cli/beonux-install/src/disk.rs`, and the proofs of `may_erase` in beonux-decisions |

## Programs That Look at the Screen

A program of the person who is signed in is not a stranger, and still it may
not do everything.

| Who | What It Gets | What Stops It | Evidence |
| :--- | :--- | :--- | :--- |
| Any program | no picture of the screen | the window manager takes pictures only for the programs that `pictures-by` names in `config.kdl`, and only when no other program started them | `scripts/vm_agent.py` on each image |
| A video call or a recorder | the screen or window that the person chooses | the question of the desktop portal, each time | `scripts/vm_settings.py` |
| An agent, such as Claude Code | pictures of the windows and their list; clicks and letters in them, if the person allows that too | off until a switch in System Settings is on; then a question each time, Stop in the bar, and a pause at every touch, key or movement. It never sees messages, password windows or the lock screen, and never uses terminals, System Settings or the shell. In every other window it can do what the person can, and a page may mislead it: that stays open | `scripts/vm_agent.py` on each image |

What this does not stop: a program that asks systemd to start a named one, and
a program that reads the clipboard. An agent that is allowed to look can send
what it sees to its maker, and the question says so.

## Vulnerability Disclosure

Security vulnerabilities MUST be reported privately via GitHub Private
Vulnerability Reporting as documented in [SECURITY.md](../SECURITY.md).

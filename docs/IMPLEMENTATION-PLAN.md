<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: MIT -->

# beonux-core - Plan

**The image installs with an encrypted disk, signs a person in, updates itself and undoes a broken update, all proved in a virtual machine on every build; what is missing for 0.0.1 is proof on real computers, Secure Boot switched on, and a release that a person can download.**

This plan covers `night/2026-12-31` of the Beonux organisation, on top of `feat/v0.0.1`. The lead repository averages 6.6 on Engineering, as scored on 2026-12-30, and 7.8 on the Repository Standard, as scored on 2027-01-01. The way to 0.0.1 has five parts: Secure Boot and the release key (P0.7), real computers (P1.39, P1.51, P1.52), the apps and pages that a first day needs (P1.37, P1.46, P1.49, P1.53, P1.54), memory and speed (P1.47), and agents that ask first (P1.48). 0.0.1 has no date (D137): it goes out when the owner says that it is ready.

| Field | Value |
| --- | --- |
| Status | Draft |
| As of | 2027-01-01 |
| Baseline | `beonux/beonux-core`, branch `night/2026-12-31`; signed work on `feat/v0.0.1` at `8a0ed5e` (PR #8); main empty (D147); no release |
| Family | beonux-core (lead) and 24 members, section 12 |
| Owner | Sebastien Rousseau |
| Next review | 2027-01-28 |
| Plan version | 5 (history in section 14) |
| View | https://claude.ai/artifact/NxtAh6Lg3tDHNZsb7Wk42t |

**Key Figures:**

| Figure | Value | Source |
| --- | --- | --- |
| Engineering average (lead) | 6.6 / 10, up from 6.2 on the morning of that day | section 5, scored 2026-12-30 |
| Repository Standard average (lead) | 7.8 / 10: Releases 7, Supply Chain 7, the others 8. It was 8.0 on 2026-12-31, before a stricter look | section 5, scored 2027-01-01 |
| Packages in the image | 666, with 245 libraries inside our own programs, each with its licence text | `attributions.tsv` of image 210 |
| Download, x86-64-v3 | 1.8 GB (`raw.zst`) | CI run 52662630309 (image 206) |
| Shell and Python of beonux-core that ships | 862 lines, 9 programs | `wc -l`, 2026-12-29; other members not counted |
| Profiles built in CI | 1 of 4 (x86-64-v3, the default since 2026-12-29) | `mkosi.conf`; 0 registered runners |
| Memory at sign-in | programs and the desktop 432 to 452 MB, so the aim of under 500 MB (D47, D128) is met in a virtual computer; with the kernel's own part 746 to 777 MB of 4 GB | the PSS of all processes added up, three images of 2026-12-30, the last 234; `free -m` |
| Password to desktop | 2.4 to 3.2 s | medians of five on images 207 to 210, two starts on image 234; virtual computers whose speed differs |

**Engineering Scorecard:**

| Category | Score | Gap to 10 |
| --- | --- | --- |
| Architecture and Features | 7 | 3 |
| Performance and Resources | 6 | 4 |
| Security and Supply Chain | 6 | 4 |
| Verification and Reliability | 7 | 3 |
| Product, DX and Observability | 7 | 3 |
| **Average** | **6.6** | |

Scored by Claude on 2026-12-30 for `beonux/beonux-core` on `night/2026-12-30-day`. Not re-scored by the maintainer.

## 1. Status

### Status on 2027-01-01

At 22:00 the owner ordered one plan for every AI that goes on until Tuesday. It is in section 7 under "Work Until 5 January 2027", with work packages, proofs, rules and an order by day. Seven sessions gave their lists for it. New today: 0.0.1 also waits for a Text Editor and a store of our own (D346 to D350). Beonux started on the owner's MacBook Air with a T2 chip from a USB stick: sign-in, Wi-Fi, printing and wallpapers work, sound does not yet.

At 16:15 nothing is signed, merged or released, and 0.0.1 has no date (D332). It waits for the first step of the new Calendar (D338), which is built and green, and whose words the owner still reads, for the desktop with `qrc` (D339), and for the last commit of Terminal. Two faults of the morning are repaired and were seen so on image `bea6863`: at some starts no login screen came (F583), and the layer in memory for a disc was laid over ordinary disks (F584). On that image sign-in, screens, disc, store, update, rollback, trial, tamper, install and Secure Boot passed. The first start without a network card stopped, and showed two more faults: each start waited for the network (F590), and a red test of the starts did not stop the run (F591). Both are repaired, and the start without a network card passed on image `1b63fd0`. On image `d7ed56e` the pill no longer covers a title while Super is held (F588). Its sign-in test was red only because it looked at the strip of the screen where the pill stood before.

What was shown today: the owner registered and signed in with a real security key, in a virtual computer (D327). Beonux started from a virtual disc and installed itself from it (D325). beonux-a9 saw one dock in each of eight changes between one and two virtual screens (D324). The source of a release is whole by its list: 305 recipes, 0 incomplete, read by beonux-qr as well (F582).

What 0.0.1 waits for besides: a green image and a trial release to its last step, and a stick tried on a real computer, with the lid closed for a minute. It also waits for dotfiles 0.2.585 (D341), for the new Calendar (D338) and for `qrc` 0.0.10 (D339), which the owner releases. The words of the release are approved (D330). beonux-qr keeps categories 4 and 7 of this repository at 7 until one image has every case green and its trial release too, so the condition of 8 in every category (D267) is not met.

### Status on 2026-12-31

At 21:55 this repository and 28 others have 8 or more in every category. One does not: beonux-passkey has no page in the handbook until a real security key has been tried. The owner set the rules of main and of release tags in the evening, and chose the contact for reports about behaviour (D308; section 5). Image 0.0.1-dev.275 passed all ten tests, and beonux-a9 found one fault of medium weight in it, which is repaired (F549). The question about a tool was pressed there with the pointer, a finger and the keyboard, in English and French. The session beonux-qr then attacked that question and the program that asks it; what it found is repaired (F548). Image 0.0.1-dev.278 passed all ten tests too. The two images after it, with the repair of the signed start menu, did not: the test of the installer looked for a folder too early, and the test of an update waited for other words than the right refusal gave. Both tests are repaired. No version, update or start from a USB key has been tried on a real computer yet.

At 17:25 the last night before the new year has begun. The guard between agents and their tools is built and has been a part of the image since `01032f7`; five attacks on it came to nothing in a virtual machine, and the image test repeats them (D301). Image `96bdd56` passed every test, and beonux-a9 found no fault of high or medium weight in it so far. Audio Player opens and plays on GitHub's Mac; nobody has heard it there. The findings of section 6 were compared with that image: 23 are closed and one is dropped. A new version, an update and the start from a USB key have not been tried on a real computer.

The owner read the report of the night at 07:50 and did not accept it: too many open faults, and scores that are too low. The work goes on until every category of every repository stands at 8 or more (D267), with beonux-shell first. Two orders came with it: an inventory of all parts, without those that nobody needs (D271), and a fast search over it on the website and in Beonux (D272).

At 10:35 the owner decided that one row of windows runs through all screens side by side, in 0.0.1 (D274). It works on two simulated screens; nobody has tried it on two real ones. 0.0.1 now waits for the scores and not for a date (D276).

At 14:10 the scores of the members stand at 8 or more in every category, except three things. Documentation is 7 where the handbook has no page of the member yet: shell, makiniri, mac, icons, settings, passkey, common, typography, decisions. beonux-makiniri waits for its new score, and beonux-core itself has not been scored again since its new pages. Each score comes from a session that did not build the member. 0.0.1 also waits for Audio Player on the Mac (D293) and for the owner's reading of the French quotes (D294).

The night of 30 to 31 December made the parts look and behave as one system. One standard now says how a button, a field, a switch and a list look and how large they are to touch, and our apps, the shell and System Settings share it (D255). Every symbol of our own interface is a vector drawing (D259). Text that the night measured has a contrast of 7:1 or more in light and dark (D264); read from a screen were the pages of System Settings, the start screen and the menu of the update window, while the launcher, the control centre, the notifications and the apps looked right and were not measured. A window has a small handle at its top that opens its actions, for people who do not know a shortcut (D258). Light and dark follow the sun (D254). Calculator, Calendar and Clock have windows, and the panel under the clock shows the next events and the time in other cities (D231). A security key signs a person in (D221). Our own Terminal replaced the borrowed one.

Image 0.0.1-dev.263 passed every test on GitHub, and beonux-a9 tried it by hand in a virtual machine: the installation on an empty disk, the first account, a start from that disk alone, and a power cut while the computer wrote to the disk. No file was lost, and the start partition was checked and repaired at the next start. Not tried: a real power cut and a real disk.

Complexity was measured for the first time. 553 lines in 13 repositories are over a limit. Each of them is written down in a list that may only get shorter, and a check in each repository refuses a new one (F483).

Image 0.0.1-dev.245 was tried by hand in a virtual computer on the GEEKOM A9, and what was found there is in section 6. Four images that this night made before it could not be built or did not pass, each for a fault of ours that is named there too. Image 0.0.1-dev.259 (`be24512`, CI run 52907556123) passed all ten tests at 05:55. The next one adds two packages that format sticks for other computers (D266); it is the one to review once it has passed. beonux-a9 went through all pages and apps on image 255, the protections on 258, and what is new on 259. It found that private things showed on a shared screen (F514) and that "Clear" left a copy of the clipboard (F521). Both are repaired in this image. Nothing is released, and nothing of tonight has been started on a real computer.

| Item | State | Evidence | What Is Left |
| --- | --- | --- | --- |
| P1.53 Calculator, Calendar, Clock | Partial | the three windows run in our image tests; the sum in the panel under the clock never loaded before tonight and is repaired | a day of use by a person |
| P1.54 Security key | Partial | signing in with a key made in software works on image 250, and the password still works once the key is pulled out | the owner's own key |
| D205, D260 Dotfiles for everybody | Partial | the general part is in the image; a test signs a new account in with three shells | release 0.2.582, which the owner makes; 0.0.1 waits for it |
| P0.2 First release | Partial | building, two signatures, the signed boot file and the check of a download are rehearsed | the tag, and the owner's signature |
| P1.39 Real computers | Next | a guide for the MacBook Air is ready | 31 December: the MacBook Air, then the GEEKOM's own screen for the speed test (D253) |

### Status on 2026-12-30

The night of 29 to 30 December brought Video Player and Audio Player, the page About with every licence, agents that ask before they see the screen, a window that says when the desktop stopped, and one style for all our apps. Images 204, 207, 209 and 211 passed every test, the last in CI run 52688150887: sign-in, two screens with agents, films and songs, starts, an app from Flathub, update, trial, rollback, tampering, installation and Secure Boot with a throwaway key. Image 210 passed all but one line: with a newer Video Player a film opened too small when a second, smaller screen was there. So 0.0.1 keeps the Video Player of image 209, and the newer one, with subtitles, is work for the day (F388). Images 200 to 203 each failed in one or two jobs: a sign-in screen that showed the weather although it is off, a city's name that was asked for on the internet, and faults of the tests. Nothing is released yet.

The day brought ten small tools under their usual names, the page Apps, the general part of the owner's dotfiles for everybody, a list of what agents did, the record of who built a release, and signing a release from KeePassXC. The image for ARM reached the desktop in a virtual machine on a Mac, with a borrowed kernel. The owner decided D199 to D235: among them three small apps of our own, a first release for PCs with our own Secure Boot key, and 9 of 10 in every score. Image 0.0.1-dev.234 (`16ef191`, CI run 52771532863) passed all ten tests: 2.4 to 2.5 s from the password to the desktop, 753 MB used. The image before it did not: Preview ended once with SIGABRT, which is repaired (F421). Nothing of today has been started on a real computer.

| Measure | Value | How It Was Measured |
| --- | --- | --- |
| Release | none; the owner made the release keys on 2026-12-30, and their public halves are in the image (D179) | `gh release list`; `mkosi.extra/usr/share/beonux/keys/` |
| Findings | 598: 405 Done, 122 Partial, 63 Open, 7 Dropped, 1 Blocked | section 6; the open ones of severity High were read once more on 2026-12-31, the others on 2026-12-29 |
| Open alerts | 0 Dependabot, 0 secret scanning; 7 code scanning here, all rules of Scorecard on main | `gh api`, 2026-12-31 |
| Open issues and pull requests | 0 issues; the release pull request (#8) | `gh issue list`, `gh pr list` |
| Tests here | 740 Python tests; every line of the scripts runs in one | `python3 scripts/check_names.py`; `python3 scripts/coverage.py 100` in CI |
| Memory at sign-in | 794 MB used, 735 to 794 on the images of the night: the shell about 260, the kernel's stores 107, the window manager 43 | image 259, `free -m`; the parts from image 258 |
| Five starts (medians) | password to desktop 2.6 s; restart to sign-in screen 9.1; on image 211 the kernel took 1.6, the initrd 1.4 and userspace 4.0 | image 259, virtual computer, 4 processors, 4 GB |

| Item | State | Evidence | What Is Left |
| --- | --- | --- | --- |
| P0.6 Disk encryption | Partial | the installer makes a LUKS2 disk; the test opens it with the passphrase and with the recovery key, on every image | a real computer |
| P0.7 Signing and Secure Boot | Partial | images start with Secure Boot on, with a throwaway key made in the test, and a boot file that was changed is refused; last image 234 | enrolment by a person on a real computer |
| P0.8 Updates | Partial | a signed update installs, a stranger's is refused, a second quantum-safe signature is checked | the place that people download from (D157) |
| P0.9 Health check | Done | a crashed sign-in screen brings the old version back; a desktop that keeps stopping says so in a window, whose button starts it again (image 200) | none |
| P0.11 Virtual machine tests | Partial | ten jobs for every image: sign-in, screens, starts, store, update, trial, rollback, tamper, install, Secure Boot | required on main |
| P1.37 Preview, Video Player, Audio Player | Partial | Preview opens photos of phones and PDFs and prints; Preview shows its whole PDF test set on image 206; Video Player plays MP4 and WebM in the shape of the film; Audio Player plays a song that is opened from Files; media keys reach both (image 209) | forms in PDFs, since Papers left the image (D215) |
| P1.46 About, licences and source | Partial | 666 packages, 245 libraries and 6 pictures, each line leading to its licence texts (image 210) | the approved legal texts; the source beside the first release |
| P1.47 Under 1 GB, 0.1 s | Partial | programs and the desktop 452 MB at sign-in, 753 with the kernel (image 234); a terminal opens in 0.15 s, Settings in 0.23 s, Files in 0.55 s (image 211) | a computer with 16 GB; a real computer; the toolkit and the drawing, which take most of a start |
| P1.48 Agents that ask first | Partial | looking, clicking and typing are proved on image 204, with question, Stop, pause and end | a real agent; the manual; a question before each terminal window |
| P1.52 Beonux on M1 and M2 | Partial | the ARM image reached the desktop in a virtual machine on a Mac, 2026-12-30, with a borrowed kernel | our own kernel; the start chain; a real M1 |
| P1.51 Beonux beside macOS | Partial | the app moves in and out on a disk that is a file, and checks signatures | unpacking, starting, the MacBook Air |
| P1.39 Real computers | Next | nothing yet | the GEEKOM A9 and the MacBook Air (D146) |

**Next:** in this order: the MacBook Air on 31 December (P1.39, D192), our own kernel for ARM (P1.52), Secure Boot with the owner's key and a rehearsal of a release (P0.7, P0.2), Calculator, Clock and Calendar (P1.53), the security key (P1.54), a real agent on the desktop (P1.48), the toolkit's start and the drawing of a window (P1.47).

### Status on 2026-12-29

The owner signed the work of both nights this morning: it is merged into `feat/v0.0.1` in 15 repositories, and GitHub reports every signature valid. Images 171 to 174 passed every test. On 174 the A9 session found that Return in an empty password field counts as a wrong password (F316); the owner signed the repair the same morning, and image 176 is the first with it and passed the whole list of the A9 session. Image 177 brings the four wallpapers. Image 163 must not go onto a real computer: closing the installer's window there stops it halfway (F275). Image 164 failed its sign-in test, because the editor had lost its keys (F292). Image 170 did not pass because a check of ours compared too much. Up to 171 a tap in the launcher opened a menu (F307). The start is about 1.2 seconds shorter (F288). F275 to F323 are what the night and the morning found.

### Status on 2026-12-28

The owner signed the work of the night of 27 to 28 December this morning: it is merged into `feat/v0.0.1` in all 16 repositories, and GitHub reports every signature valid. Nothing is released. niri has left the image: our own window manager runs the desktop, and eight images with it passed every test, the last in run 52234026018. The owner signed a second round the same day: Dux Shell up to `76e9e2cadc`, four updates of GitHub actions, a narrower permission of the fuzzing job in seven repositories, and the lights of the keyboard (F211). A third is on `night/v0.0.1`: the two colours of D80, the menu of the Dock (F210), dragging by a title bar (F216), the place of Welcome (F215), the symbol on the lock screen (F217) and our own test page (F212). The two things that no test has shown are its memory on a real graphics card (F200) and its work on a real computer over days.

| Item | State | Evidence | What Is Left |
| --- | --- | --- | --- |
| P1.35 Window manager | Partial | CI runs 52210025163 and 52213887856: sign-in, update, rollback and a changed `/usr` pass on it | memory on a real card; input methods |
| P1.36 Rings, pills and clusters | Partial | the pill in a real image, CI run 52205595880; 18 test files on a virtual screen | the test of the new pill with people (D89), then: a list of the windows that wait which stands still while the keys are held, keys that never reach the window meanwhile, a number for each question so that an answer cannot meet another one, and whether a change can be undone; Spawn Agent seen in an image (D79: a person names the program under Windows in System Settings); agents that report their status; a real touch screen |
| P1.32 One design | Partial | text on every light panel has 7:1 or more, by calculation and in pictures | the colours of D80 in the icons, press kit and website; the two last pairs (F213) on an image |
| Coverage of Python | Partial | every line runs in a test in beonux-ai, settings, calamares, iso, recovery, upgrade, plymouth, decisions, press, wiki, icons (11,285 lines), fonts (1,841) and here (2,707); CI holds it; fuzz targets are not counted | the shell (QML and Go) has no gate |
| Coverage of the window manager | Partial | its logic has every line and region tested; its Linux part 98.84 % of the lines, and CI holds 97.8 | the lines for a real graphics card, other consoles and faults of the system |

### Status on 2026-12-26

The critical findings of plan version 2 (default root password, default user, autologin, personal dotfiles) are fixed in the code. CI on PR #8 is green. In CI run 52018691105, at `7efc189`, the built image reached the desktop, installed a signed update and kept it, returned to the old version after three failed starts, and refused a changed `/usr`. Sign-in also passed five times out of five in a virtual machine on the GEEKOM A9 Max. No test installs Beonux to a disk yet, it has not started on a physical machine, and nothing is released. The launch merge that `AGENTS.md` sets for 2027-01-01 waits for the image since 2026-12-28 (D84).

| Measure | Value | How It Was Measured |
| --- | --- | --- |
| Release | none in any repository | `gh release list` |
| CI | PR #8 all green; one 24-hour image run on main cancelled for want of a runner | `gh pr checks 8`, `gh run list` |
| Open alerts | 0 Dependabot, 0 secret scanning, 7 code scanning (all Scorecard rules) | `gh api`, after the scanners were enabled on beonux-core on 2026-12-26 |
| Open issues and PRs | 0 issues; 1 PR per repository (the release PR) | `gh issue list`, `gh pr list` |
| OpenSSF Scorecard | 6.8 | Scorecard workflow |
| Rust | 12 tests pass, clippy and rustdoc clean, `cargo audit` clean, 0 dependencies | local runs, section 11 |
| Python | 40 tests pass | `python3 -m unittest discover -s tests` |

**Hygiene.** Dependabot alerts, secret scanning and push protection were off on beonux-core and were turned on during this audit; both show 0 alerts. Since 2026-12-26 they are on for every member except beonux-iso (P0.19). No repository except beonux-icons has a ruleset.

| Item | State | Evidence | What Is Left |
| --- | --- | --- | --- |
| P0.4 Partition layout | Done | ESP 1 GiB, two 4 GiB usr slots, verity and signature partitions; `check-image-layout.py` runs in CI | none |
| P0.13 No default credentials | Partial | the first start makes the account `beonux` with an expired password (D51); unit tests pass; the sign-in test failed on an image because of greetd (F155), which is patched | the sign-in test on an image: the public password opens only the question for a new one |
| P0.14 No personal dotfiles | Done | `make check` asserts it | none |
| P0.15 Green CI, protected main | Partial | PR #8 green | the ruleset |
| P0.8 Updates | Partial | a signed update installs, starts, is approved and stays; a stranger's signature is refused (CI run 52018691105) | the update host (D12) |
| P0.9 Health check | Partial | a crashed login screen is refused approval three times, then the old version returns with files in `/home` unchanged (same run) | report a shell crash loop; name the failed version |
| P0.11 Virtual machine tests | Partial | four of five jobs pass on every image | the install job; the lock screen; required on main |
| P0.7 Signing | Partial | `release.yml` drafts a release from a tag, and `sign-release.sh` signs it | a tag-triggered release; Secure Boot enrolment. Then look again at two red lines on a serial console at the start: the kernel does not know our key yet and says ENOKEY, probably for that reason |
| P0.24 Rust core | Partial | `beonux-decisions` at `581fb8a` holds all six decisions, each proved by Anneal (CI run 52281249964); beonux-upgrade calls three, the new installer two | search calls the last one, which needs its reader in Rust (P0.21) |
| P1.31 Anneal | Partial | Anneal reports `CRATE VERIFIED (3/3)` for `beonux-decisions` ([CI run](https://github.com/beonux/beonux-decisions/actions/runs/51966291233), 2026-12-26) | the same for each new decision |

**Next:** two lines of work that do not wait for each other: the rest of the Rust core (P0.24), each decision proved as it is added (P1.31); and the encrypted install (P0.6) with its test, the last job of P0.11. P0.19, P0.21, P0.16, P0.22 and P0.10 are small and run beside it.

### Earlier Status

- 2026-12-19: first code audit of `sebastienrousseau/beonux` at `e7f6b86`; 2.2 and 2.2, four critical findings.
- 2026-12-18: planning stage; no repository or image.

## 2. Decisions

### Open

| ID | Question | Options | Recommendation | Blocks |
| --- | --- | --- | --- | --- |
| D25 | Local search storage | no index, scan on demand with the shipped `fd` and `ripgrep`; an in-house index; `rusqlite` (new dependency, C code) | an in-house index with the SQLite of Python, in the person's own home folder. It reads no file before the person allows it ([ADR 0021](adr/0021-search-without-an-index.md)) | P0.21, P1.17 |
| D73 | What does our window manager stand on? | Smithay (Rust, MIT; a new dependency with its own packages); our own code for Wayland, graphics and input | decided: Smithay (the owner, 2026-12-27: "Yes only if it is absolutely necessary and the best"). Both were checked in ADR 0003 of beonux-makiniri: 111 packages at its commit `907cdaa774f9`, against 77 for the thin bindings alone; the Rust bindings of wlroots are archived. The commit niri uses is not taken, because it brings `cgmath`, which has two advisories | P1.35 |
| D74 | Build Mesa ourselves, without LLVM? | Arch's Mesa, as now; our own build of the same release without LLVM | after the launch: our own build, if a test on real cards confirms it. The launch uses Arch's, with a limit of 80 MB. Arch's loads LLVM into every program that draws with OpenGL, 24.5 MB in the window manager; 50 MB in total is out of reach with it. The price: Mesa becomes a package to keep up, and a computer without a usable graphics card draws much more slowly. Nothing is built or tested yet | P1.35 |
| D5 | Kernel scheduler | BORE; EEVDF | benchmark both on the certified hardware; no evidence yet | P0.5 |
| D13 | Repository layout | one repository; split | record the split as made: 16 repositories exist. What remains is removing the copies (P1.20) | P1.13, P1.2, P1.6, P1.7 |
| D17 | Criticality | core; standard | core, in `.compliance.yml`; every decision made then needs its own ADR | P0.1 |

### Made

| ID | Decision | Date | Effect on the Plan |
| --- | --- | --- | --- |
| D1 | Hermetic `/usr` image (EROFS + dm-verity); writable state seeded from `/usr/share/factory` | 2026-12-18 | P0.4 ([docs/adr/0001](adr/0001-read-only-system.md)) |
| D2 | Two `/usr` slots of 4 GiB, ESP 1 GiB (matches WB p99) | 2026-12-18 | P0.4 ([docs/adr/0001](adr/0001-read-only-system.md)) |
| D3 | TPM2 unlock bound to PCR 7 plus a signed PCR 11 policy | 2026-12-18 | P0.23; the preview uses a passphrase and recovery key first (D34) ([docs/adr/0003](adr/0003-disk-opens-with-a-passphrase.md)) |
| D4 | A slot is blessed only after a health check of greeter and shell | 2026-12-18 | P0.9 ([docs/adr/0002](adr/0002-health-before-approval.md)) |
| D6 | Three image variants: x86-64-v3, x86-64-v4, znver4 | 2026-12-18 | P0.3 ([docs/adr/0004](adr/0004-three-processor-variants.md)) |
| D7 | Desktop: niri, DankMaterialShell restyled by beonux-shell, its greeter | 2026-12-18 | P0.10, P1.1; WB p8 makes beonux-shell a rebased fork, not an overlay ([docs/adr/0005](adr/0005-own-window-manager.md)) |
| D8 | NVIDIA only through a signed nvidia-open sysext | 2026-12-18 | P1.9 ([docs/adr/0006](adr/0006-nvidia-as-an-extension.md)) |
| D9 | Default terminal: kitty | 2026-12-18 | P1.2 ([docs/adr/0025](adr/0025-apps-from-flathub.md)) |
| D10 | Updates on Cloudflare R2 behind updates.beonux.org, GitHub Releases as mirror | 2026-12-18 | P0.8; not built (D12) ([docs/adr/0007](adr/0007-updates-from-github.md)) |
| D11 | Versioning per AGENTS.md section 3: v0.0.1, steps of 0.0.1 | 2026-12-18 | every release ([docs/adr/0037](adr/0037-release-when-everything-is-ready.md)) |
| D15 | Original Beonux code uses MIT OR Apache-2.0. Artwork and third-party components retain their own terms. | 2026-12-20 | P1.8 implementation starts in beonux-core ([docs/adr/0038](adr/0038-licences-and-legal-texts.md)) |
| D18 | Icon themes take the guide's lower-case names, `Inherits=Papirus,Adwaita,hicolor` | 2026-12-19 | P1.3, P1.12 ([docs/adr/0016](adr/0016-design-from-one-guide.md)) |
| D19 | Ceramic glyph ink reaches 3:1 on both tile stops, against the guide's hue map | 2026-12-19 | P1.3; recorded in beonux-icons docs/DESIGN-DELTA.md ([docs/adr/0016](adr/0016-design-from-one-guide.md)) |
| D20 | The Design Guidelines 0.0.4 and the Build Workbook 0.0.2 rule every Beonux visual and how Beonux is built | 2026-12-19 | every item; conformance audited in section 6 ([docs/adr/0016](adr/0016-design-from-one-guide.md)) |
| D21 | The guide and workbook PDFs are published on cloudcdn.pro, not committed | 2026-12-19 | none ([docs/adr/0016](adr/0016-design-from-one-guide.md)) |
| D22 | Tag beonux-icons v0.0.2 at `96cc264` now; the conformance fixes (F57 to F63) go in v0.0.3 | 2026-12-20 | P1.3 continues on feat/v0.0.3 ([docs/adr/0016](adr/0016-design-from-one-guide.md)) |
| D23 | The installer writes the verified disk image. Calamares is archived, or kept only as a front end that calls it | 2026-12-26 | P1.5, P1.22 ([docs/adr/0029](adr/0029-usb-key-starts-the-same-image.md)) |
| D29 | x86-64-v3 is the default build | 2026-12-26 | P0.22; znver4 returns when a runner builds and boots it ([docs/adr/0028](adr/0028-computers-beonux-is-for.md)) |
| D33 | petitcarnets is the terminal interface of every Beonux tool, and the one third-party crate allowed | 2026-12-26 | P1.28; exact version, never in `core` ([docs/adr/0034](adr/0034-packages-approved-by-name.md)) |
| D34 | 0.0.1 is a preview, and it has disk encryption and tested rollback | 2026-12-26 | P0.6, P0.8, P0.9 and P0.11 move into 0.0.1 ([docs/adr/0003](adr/0003-disk-opens-with-a-passphrase.md)) |
| D35 | First-party Rust is validated in Lean and must be green in [google/anneal](https://github.com/google/anneal) | 2026-12-26 | P1.31; approves `cargo-anneal` as a check tool, not a dependency of any program ([docs/adr/0033](adr/0033-everything-is-tested.md)) |
| D28 | The product name is written as on the website: "Beonux" in text, and the lower-case drawing as the wordmark. Commands, packages, repositories and the account name stay `beonux` | 2026-12-27 | P1.14; changes the decision of 2026-12-26, which had lower case everywhere ([docs/adr/0039](adr/0039-words-and-languages.md)) |
| D24 | The Rust core lives in its own repository, `beonux-decisions` | 2026-12-26 | P0.24, P0.20, P1.17. Programs pin it by commit, so a change to the core needs one more commit in each repository that uses it (P1.21) ([docs/adr/0035](adr/0035-one-repository-for-each-part.md)) |
| D16 | Security problems are reported through GitHub's private form | 2026-12-26 | P0.16; on for all 16 repositories; SECURITY.md here names only the form ([docs/adr/0038](adr/0038-licences-and-legal-texts.md)) |
| D26 | The local model listens on a private Unix socket, never a port | 2026-12-26 | P0.21; whether the packaged `llama-server` supports one is its first test ([docs/adr/0020](adr/0020-offline-assistant-off-at-first.md)) |
| D38 | claude-squad leaves the image | 2026-12-26 | done under P0.3: the package and its line in `mkosi.conf` are gone ([docs/adr/0025](adr/0025-apps-from-flathub.md)) |
| D39 | A rollback never moves to a newer version | 2026-12-26 | P0.24; done in beonux-upgrade `0d32a0d` (F109) ([docs/adr/0027](adr/0027-updates-when-the-person-wants.md)) |
| D40 | Each release series is named after a band, in alphabetical order from Prodigy: `beonux-core 0.0.1 (Prodigy)`. No adjective. Tags and branches keep the version number | 2026-12-26 | the rule is in `AGENTS.md`; the name changes with each minor or major version, so 0.0.1 to 0.0.999 are all Prodigy ([docs/adr/0037](adr/0037-release-when-everything-is-ready.md)) |
| D41 | The image repository is called `beonux-core`, and the library of proved decisions `beonux-decisions` | 2026-12-26 | renamed from `beonux-src` and `beonux-core` on that day, before any release; commit hashes are unchanged. This plan uses the new names throughout ([docs/adr/0035](adr/0035-one-repository-for-each-part.md)) |
| D42 | People add applications with Bazaar, from Flathub. `flatpak`, `bazaar`, `gnome-disk-utility`, `papers`, `neovim` and `nano` join the image. Brave does not, as Chrome is the browser | 2026-12-27 | P1.24; about 65 packages and 357 MB more, estimated on the A9, in a slot with 844 MB left; of that, Bazaar's web engine takes 143 MB. Chrome itself is not in the image: it comes from Flathub, on request ([docs/adr/0025](adr/0025-apps-from-flathub.md)) |
| D43 | Superseded by D77. Every window with a title bar gets red, yellow and green buttons at the top left, with Beonux symbols. Green fills the screen, and resting on it offers places for the window | 2026-12-27 | P1.34, P1.32; told to the A9 session. It replaces the first version, in which only System Settings had them. Only System Settings has them so far. Open: where a window goes when it is put away, and the Terminal, which has no title bar ([docs/adr/0014](adr/0014-window-border-and-pill.md)) |
| D44 | System Settings becomes a program of its own, written in Rust, in beonux-settings. It replaces the Settings in the shell, so there is one. It opens wide, with the list beside the page; 520 x 841 is the narrow layout; the colours are ours | 2026-12-27 | P1.34; the Settings in the shell stay until nothing is missing from the new one ([docs/adr/0019](adr/0019-system-settings-is-a-program.md)) |
| D47 | The desktop uses less than 500 MB at rest. The top bar is built in Rust first and measured; a wider rewrite waits for that figure. Confirmed on 28 December: "500 MB it must be" | 2026-12-27 | P1.10, P1.24; "used" from `free -m`, 4 GB virtual machine, 20 seconds after sign-in, three runs. No protection is removed to reach it without asking the owner ([docs/adr/0031](adr/0031-goals-for-memory-and-power.md)) |
| D48 | Every app has a Beonux icon in one style that reads in light and dark. No letter stands in for a missing icon. Small symbols have one colour that follows the theme | 2026-12-27 | P1.32; the image build checks that each visible entry has a file in our own theme ([docs/adr/0016](adr/0016-design-from-one-guide.md)) |
| D49 | System Settings leads with the assistant: people ask in their own words, get the control itself or a checked repair, and choose what changes. It runs on the computer, sends nothing, and ordinary search works without it | 2026-12-27 | P1.34, P0.21; the model is loaded for a question and then leaves memory, so D47 holds at rest. The model can only name settings and checks from a fixed list; code, not the model, makes the change ([docs/adr/0020](adr/0020-offline-assistant-off-at-first.md)) |
| D45 | System Settings and the test of the top bar use GTK 4 through the `gtk4` crate, alone | 2026-12-27 | P1.34, P1.24; 62 packages in the lockfile, none with an advisory. This is an exception to D33 for these two programs only: an exact version, a committed lockfile, a count that may only go down, and never in a core ([docs/adr/0019](adr/0019-system-settings-is-a-program.md)) |
| D50 | The model for the assistant comes with the installer image and goes on the data partition | 2026-12-27 | P0.21, P1.34; 1.12 GB (Qwen2.5 1.5B, Apache-2.0). It does not fit in the 4 GiB `/usr` slot, which had 524 MB left in run 52085398383 ([docs/adr/0020](adr/0020-offline-assistant-off-at-first.md)) |
| D51 | Every image has the account `beonux` with the password `beonux` and the b logo, and starts at the login screen. The first sign-in asks for a new password and does not go on without one | 2026-12-27 | P0.13, F17; this replaces the page that asks for a name first. The password is public, so it must stop working at the first sign-in, and nothing listens on the network before then ([docs/adr/0026](adr/0026-first-start.md)) |
| D52 | The login picture shows less than 10 seconds after power-on. Closer to 1 second stays the direction | 2026-12-27 | P1.24; told to the A9 session. The firmware and the boot menu count too ([docs/adr/0026](adr/0026-first-start.md)) |
| D53 | All text follows one voice: short, calm and plain, saying what happened and what to do next, in the manner of macOS and in our own words. No internal name and no raw error reaches people | 2026-12-27 | P1.32, P1.14; told to the A9 session. One voice guide, and a review of every message for success and for errors ([docs/adr/0039](adr/0039-words-and-languages.md)) |
| D54 | The offline assistant gets its own repository, `beonux-ai`, and its own page in System Settings, arranged the way Siri's is. It is off until the person says yes, in the setup or when trying the live system | 2026-12-27 | P0.21, P1.34; told to the A9 session. This narrows D50: the model may be on the installer, and nothing is copied or started before the yes. It loads for a question and unloads after it, or D47 cannot hold. The repository exists since 2026-12-27 and holds the assistant as it was; its page in System Settings is not built ([docs/adr/0020](adr/0020-offline-assistant-off-at-first.md)) |
| D56 | The assistant becomes something people can talk to, fully offline, with tools for developers that work with niri and tmux. Its name is Beonux: people say "Hey Beonux", and read "Beonux AI" where it could be confused with the system. The repository and package stay `beonux-ai` | 2026-12-27 | P0.21, P1.34; told to the A9 session. A direction, not yet a plan item: the size of the model and whether a microphone may listen all the time are open. One name then carries everything, so F149 matters more ([docs/adr/0020](adr/0020-offline-assistant-off-at-first.md)) |
| D57 | Apps keep saved passwords in `gnome-keyring`, which the login password opens | 2026-12-27 | F150, P1.34; one new package, 3.5 MB installed without what it needs. The sign-in test checks that it is open after signing in. Its memory is still to be measured ([docs/adr/0025](adr/0025-apps-from-flathub.md)) |
| D58 | macOS decides the arrangement and the order; the golden ratio decides every size: text, spacing, corners and windows. No image goes to the owner for testing before a Lean gate proves the icons, colours, sizes, placement and order, and someone has looked at a picture of every screen | 2026-12-27 | P1.32, P1.34; told to the A9 session. `proofs/BeonuxGate` reads its facts from the finished image and from pictures of it ([docs/adr/0016](adr/0016-design-from-one-guide.md)) |
| D59 | Every app has the same tile. An installed app keeps its own logo on it. Every sidebar in Beonux is arranged as on macOS, in our colours, icons and fonts | 2026-12-27 | P1.32, P1.34, F151; told to the A9 session ([docs/adr/0016](adr/0016-design-from-one-guide.md)) |
| D60 | The image has the firmware for Atheros and Broadcom Wi-Fi, `linux-firmware-atheros` and `linux-firmware-broadcom` | 2026-12-27 | P1.34; about 74 MB of the 524 MB left in the `/usr` slot. It does not cover Macs, whose Wi-Fi needs Apple's own files ([docs/adr/0028](adr/0028-computers-beonux-is-for.md)) |
| D61 | A short welcome opens at the first sign-in, in place of What's New. What's New opens only after an update | 2026-12-27 | P1.32; F169 ([docs/adr/0026](adr/0026-first-start.md)) |
| D62 | Beonux 0.0.1 prints, on paper and to a PDF, and has a PDF reader | 2026-12-27 | P1.34, P1.24; `cups` joins the image: 5 packages and 19.3 MB more, counted from the Arch package database. The print service answers this computer alone ([docs/adr/0030](adr/0030-network-says-little.md)) |
| D63 | `ipp-usb` joins the image for USB printers (6.5 MB). Beonux listens on the network for printers only while the Printers page is open | 2026-12-27 | P1.34, P1.24; `beonux-find-printers.service` opens one rule of the firewall and closes it again, after five minutes at most. avahi's own units are blocked ([docs/adr/0030](adr/0030-network-says-little.md)) |
| D64 | The new System Settings gets eleven settings of the old one before it replaces it: sound devices, night light, keyboard shortcuts, people, the place for the weather, several displays, silenced apps, battery care, pointer size and contrast, a VPN, and wallpapers. Shadows, corner styles, bar thickness, colour generators and animation curves are left out for good | 2026-12-27 | P1.34; Tailscale, firewall zones and input for Chinese and Japanese are left out too. Settings pages that a plugin brings along cannot show in the new app ([docs/adr/0019](adr/0019-system-settings-is-a-program.md)) |
| D65 | Beonux gets a font family of its own with the widths, weights and styles that San Francisco offers, in our own drawings. Beonux Display, nine weights with italics, comes first and sets the large titles. Beonux Edition stays as the brand lettering | 2026-12-27 | P1.34, P1.21; the owner approved the letters of Display. It has every character of Beonux Sans. Still to draw, in this order: Mono in six weights, Compact, Condensed, Compressed and Expanded, Rounded. No Apple font file is opened ([docs/adr/0017](adr/0017-fonts-of-our-own.md)) |
| D66 | The Beonux symbol stands bare, black on light and white on dark, never on a tile or in a circle | 2026-12-27 | P1.34; the rule of the brand kit in beonux-icons. A person without a picture gets this symbol ([docs/adr/0016](adr/0016-design-from-one-guide.md)) |
| D67 | The golden ratio sets the text sizes, the widths, and the curves and the x of the title font. Reading text keeps the heights and spaces of Inter | 2026-12-27 | P1.34, P1.21; the owner, told to the A9 session. A test in beonux-fonts holds the heights, and Lean checks the curves and the x in the finished files ([docs/adr/0017](adr/0017-fonts-of-our-own.md)) |
| D68 | Normal text has a whole x. The four-armed x is for titles only | 2026-12-27 | P1.34, P1.21; the owner, told to the A9 session. It changes Beonux Sans, Caption, Compact and Mono in beonux-fonts `1e24a32`, and no width ([docs/adr/0017](adr/0017-fonts-of-our-own.md)) |
| D76 | The version of Beonux for the browser comes after the launch. The launch is for PCs with Intel or AMD and for Macs with Intel. The owner, word for word, to the A9 session: "browser version after launch" | 2026-12-27 | P2.9 ([docs/adr/0028](adr/0028-computers-beonux-is-for.md)) |
| D78 | What D75 means. "Windows" is PCs that start Beonux instead of Windows. "Browsers" is a version people can try on the website, not the whole system. ARM64 is not needed for the launch. The owner, word for word, to the A9 session: "1) Yes PCs that start Beonux isntead of Windows 2) Yesa version people can try on the website 3) ARM64 no it can be in a future release" | 2026-12-27 | P2.4, P2.9; when each one comes is D76 ([docs/adr/0028](adr/0028-computers-beonux-is-for.md)) |
| D77 | Windows have no buttons for their shape. Their border says how the work in them stands (idle, streaming, awaiting approval, error), a pill offers two to four actions that fit what the window is for, and windows that belong together are one cluster with one header. No window has a title bar of ours. The owner, 2026-12-27: "You must replace traditional window chrome with ambient status indicators and spatial/intent controls" | 2026-12-27 | P1.36; supersedes D43. The buttons of System Settings stay until the pill works, so that a mouse can always close a window ([docs/adr/0014](adr/0014-window-border-and-pill.md)) |
| D75 | Beonux works on more than one kind of machine. The owner, word for word: "beonux OS MUST work on Apple Intel, Windows and Linux x86-64 and ARM64 and browsers (WebAssembly and WebGPU). This MUST be added to the implementation plans" | 2026-12-27 | P2.4, P2.9, D76; told to the A9 session. From today, code that decides something has no system call in it, and nothing that works only on x86 is added without a plain version beside it ([docs/adr/0028](adr/0028-computers-beonux-is-for.md)) |
| D70 | Beonux gets a window manager of its own, built on the layout core of makiniri. The owner's rules hold for it from the first line: every function tested, benchmarks for all of it, proofs with Lean and Anneal. It may use 50 MB of memory in total (RSS), the graphics driver included | 2026-12-27 | P1.35; supersedes D69, answers D32. "yes build the next beonux window manager on makiniri", "beonux one MUST be 50 MB in total". Within that, 25 MB of memory that it writes itself is a firm limit, agreed with the A9 session ([docs/adr/0005](adr/0005-own-window-manager.md)) |
| D71 | makiniri belongs to the Beonux family, as `beonux/beonux-makiniri` | 2026-12-27 | moved from `sebastienrousseau/makiniri` with its branches, pull requests and rules; every member's README lists it. It keeps its Mac app and its own plan ([docs/adr/0035](adr/0035-one-repository-for-each-part.md)) |
| D69 | Superseded by D70. Beonux builds its own niri: upstream's release with a short series of patches, so that windows can be minimised to the dock and niri's own screens follow our design | 2026-12-27 | P1.29, F188, F189; answers D32. The patches are kept in beonux-core, `packages/`, until they need a repository of their own. niri's author does not want pull requests that are mostly written by an LLM, so we carry them ourselves ([docs/adr/0012](adr/0012-window-manager-on-smithay.md)) |
| D55 | Weather starts in London, where Beonux was made. When nothing is connected, the Network page opens by itself; when something is, it stays quiet | 2026-12-27 | P1.34; told to the A9 session. A friendly sentence about the weather needs the assistant, so it shows only to people who turned it on ([docs/adr/0026](adr/0026-first-start.md)) |
| D37 | Anneal is required for the preview, and the Rust core must exist first | 2026-12-26 | P0.24 and P1.31 move into 0.0.1; the image waits for both ([docs/adr/0009](adr/0009-proved-decisions.md)) |
| D36 | One design, one written language and one programming language across the family | 2026-12-26 | P1.32, P1.2, P1.14, P1.17 ([docs/adr/0016](adr/0016-design-from-one-guide.md)) |
| D12 | One address: beonux.com for mail and updates. Updates come from GitHub until there is a server | 2026-12-28 | P0.8, P0.16; replaces the host of D10 ([docs/adr/0007](adr/0007-updates-from-github.md)) |
| D14 | beonux-builder is archived | 2026-12-28 | P0.18; the archiving itself is the owner's step ([docs/adr/0035](adr/0035-one-repository-for-each-part.md)) |
| D27 | The developer tools leave the base image, as add-ons that people can switch on | 2026-12-28 | P1.9, P1.24 ([docs/adr/0025](adr/0025-apps-from-flathub.md)) |
| D31 | Screen sharing: try `xdg-desktop-portal-wlr`, and test a real call first | 2026-12-28 | P1.24, P1.35 ([docs/adr/0022](adr/0022-nothing-looks-without-a-yes.md)) |
| D46 | The network: compare iwd with systemd-networkd and NetworkManager, then move to NetworkManager if it goes well | 2026-12-28 | P1.34 ([docs/adr/0030](adr/0030-network-says-little.md)) |
| D72 | The first image has our own window manager, and waits for all of it: screen sharing, input methods, blur and what else P1.35 lists. This ends the earlier plan to follow with them after the launch | 2026-12-28 | P1.35 ([docs/adr/0012](adr/0012-window-manager-on-smithay.md)) |
| D79 | Spawn Agent starts the program that the person names in Settings | 2026-12-28 | P1.36 ([docs/adr/0014](adr/0014-window-border-and-pill.md)) |
| D80 | The two colours change: quiet text `#4A403A` in light, and a lighter accent in dark, so that text has 7:1 under the pointer | 2026-12-28 | P1.32 ([docs/adr/0016](adr/0016-design-from-one-guide.md)) |
| D81 | `ruff` checks the Python of the other 14 repositories | 2026-12-28 | P0.1; in 13 repositories since 2026-12-28, beonux-press and beonux-wiki are with the website's session ([docs/adr/0033](adr/0033-everything-is-tested.md)) |
| D82 | The two icons of the print window are drawn differently | 2026-12-28 | P1.32 ([docs/adr/0016](adr/0016-design-from-one-guide.md)) |
| D83 | The 80 MB count our share of the memory (PSS); the 25 MB that we write ourselves stay the hard limit | 2026-12-28 | P1.35 ([docs/adr/0012](adr/0012-window-manager-on-smithay.md)) |
| D84 | Nothing goes out on 1 January before the image is ready: source, website and image wait for each other. The owner, word for word: "Everything MUST be ready and 100% complete and validated" | 2026-12-28 | the release map; no new date is set ([docs/adr/0037](adr/0037-release-when-everything-is-ready.md)) |
| D85 | All protection comes before any image, however long it takes: disk encryption, signing with Secure Boot, an enforced signature on `/usr`, a strict policy for search and assistant | 2026-12-28 | P0.6, P0.7, P0.21, P0.23 move into 0.0.1 ([docs/adr/0037](adr/0037-release-when-everything-is-ready.md)) |
| D86 | A window dragged by its own title bar pops out where it is dropped. It is put away only with Super | 2026-12-28 | P1.35 ([docs/adr/0014](adr/0014-window-border-and-pill.md)) |
| D87 | The first start asks for the time zone of the clock: the welcome window lets people choose a city, and the weather moves with it | 2026-12-28 | P1.6, P1.34; built in beonux-shell 1688a44a1, not seen on a screen yet ([docs/adr/0026](adr/0026-first-start.md)) |
| D88 | Superseded by D97. Apps for pictures, videos and music, word for word: "viim for pictures, COSMIC Player for videos, and termusic for music". Each package joins after its size, licence and dependencies are known and the owner approves it by name | 2026-12-28 | P1.24 ([docs/adr/0024](adr/0024-own-apps-for-pictures-films-music.md)) |
| D89 | The place of the action pill: a badge on each window that waits; the full pill on the bar while Super and Alt are held, or as a menu at the badge for pointer and finger. It becomes the default when five to seven people have tried the prototype, choose the wrong window almost never and miss nothing under the badge. Until then the pill stays as it is | 2026-12-28 | P1.36 ([docs/adr/0014](adr/0014-window-border-and-pill.md)) |
| D90 | 0.0.1 waits for the whole Beonux font family | 2026-12-28 | P1.32 ([docs/adr/0017](adr/0017-fonts-of-our-own.md)) |
| D91 | Recovery is made now, not after the launch | 2026-12-28 | P0.9 ([docs/adr/0027](adr/0027-updates-when-the-person-wants.md)) |
| D92 | The first picture on the website shows the laptop behind a row of windows. The owner corrected the first answer (the desktop alone) on the same day | 2026-12-28 | P1.33 ([docs/adr/0041](adr/0041-website-shows-the-real-desktop.md)) |
| D93 | The main branches are protected: checks must pass, and no second review is asked | 2026-12-28 | P0.15; the switch itself is the owner's step ([docs/adr/0035](adr/0035-one-repository-for-each-part.md)) |
| D94 | Opening Document Viewer from the launcher brings back its first window | 2026-12-28 | P1.34 ([docs/adr/0014](adr/0014-window-border-and-pill.md)) |
| D95 | Money: sponsorship for now; paid support is tested after the signed image | 2026-12-28 | section 8 ([docs/adr/0040](adr/0040-money.md)) |
| D96 | The first image also needs, word for word: "Tests for everything ... All must be 100%", and "scorecards, golden ratio in all and translations" | 2026-12-28 | P0.11, P1.30, P1.32 ([docs/adr/0033](adr/0033-everything-is-tested.md)) |
| D97 | Beonux makes its own apps for pictures, videos and music. The owner, word for word: "approved three new public repositories called beonux-preview, beonux-video and beonux-music, all fully done for v0.0.1", "all must share and reuse code as much as possible and be ultra optimised for beonux as well as ready to be decoupled for other distros". What they share is in beonux-common, under `MIT OR Apache-2.0` | 2026-12-28 | P1.37; supersedes D88. The four repositories were created on this day and are empty. New packages (`gstreamer`, `rusqlite`, a PDF library) still need the owner's approval by name ([docs/adr/0024](adr/0024-own-apps-for-pictures-films-music.md)) |
| D98 | Preview has an information button that shows what a PDF or a picture says about itself. In style it is close to GNOME's Image Viewer and Apple's Preview | 2026-12-28 | P1.37 ([docs/adr/0024](adr/0024-own-apps-for-pictures-films-music.md)) |
| D99 | Replaced by D288. The music app was to be built on another player of the owner, once that one was public | 2026-12-28 | P1.37 ([docs/adr/0024](adr/0024-own-apps-for-pictures-films-music.md)) |
| D100 | The website waits for the signed image. The launch has no date | 2026-12-28 | P1.33; follows D84 ([docs/adr/0037](adr/0037-release-when-everything-is-ready.md)) |
| D101 | Beonux is free. No support period is set, and the website says so and advises nobody to rely on Beonux as their only computer. The owner to the website's session | 2026-12-28 | P1.33, section 8 ([docs/adr/0040](adr/0040-money.md)) |
| D102 | The drivers that are missing must be in the image, above all for the keyboard, trackpad and sound, and every missing test belongs in this plan. The owner to the website's session | 2026-12-28 | P1.38, P1.39; each package from outside still needs the owner's yes to its name ([docs/adr/0028](adr/0028-computers-beonux-is-for.md)) |
| D103 | Three packages for drivers are approved by name: `beonux-t2bce`, built from the driver of the t2linux project, `sof-firmware` and `wireless-regdb`. The owner, word for word: "yes, add all three packages and start Beonux from the USB key, I have an intel mac I can test later" | 2026-12-28 | P1.38; `beonux-t2bce` turned out not to be needed (F220) ([docs/adr/0034](adr/0034-packages-approved-by-name.md)) |
| D104 | The USB key starts our own signed image, not a separate live system. Same words as D103 | 2026-12-28 | P1.25; replaces the archiso system of beonux-iso and the shell script on the key ([docs/adr/0029](adr/0029-usb-key-starts-the-same-image.md)) |
| D105 | The network's own server looks up names, and nobody else. Cloudflare is a switch in System Settings, off at first. The owner, through the A9 session, to "use only the router's phone book by default, and to add Cloudflare as a switch in System Settings that is off at first?": "A" | 2026-12-28 | P1.34; "Private lookups" under Privacy & security. When on, the router is not asked, and nothing is asked in the clear ([docs/adr/0030](adr/0030-network-says-little.md)) |
| D106 | The footer of the typography site names the licences instead of "All rights reserved". The owner, through the A9 session: "1) remove all rights reserved. Use the correct license wording" | 2026-12-28 | beonux-typography only ([docs/adr/0038](adr/0038-licences-and-legal-texts.md)) |
| D107 | Beonux 0.0.1 installs no update by itself. The owner, through the website's session, to "Should Beonux ever install updates by itself? I recommend no for 0.0.1.": "no" | 2026-12-28 | P1.5; built that way since beonux-core ab53bdb55 ([docs/adr/0027](adr/0027-updates-when-the-person-wants.md)) |
| D108 | A normal search in the launcher finds files too. The owner, through the website's session, to "Should a normal launcher search find files in 0.0.1, without the ?, if it doesn't delay the image?": "yes" | 2026-12-28 | P0.21; only once "Read your files" is on, which stays off at first ([docs/adr/0020](adr/0020-offline-assistant-off-at-first.md)) |
| D109 | People download Beonux from the releases page of beonux-core. The owner, through the website's session: "yes" | 2026-12-28 | P1.25 ([docs/adr/0029](adr/0029-usb-key-starts-the-same-image.md)) |
| D110 | The minimum product is what answers ten everyday problems of other systems "perfectly". The owner, through the website's session: "Tell @beonux-core that beonux MUST find a way to answers perfectly these 10 pain points this is the MVP" | 2026-12-28 | P1.40; the ten are those of the website's page "Everyday problems" ([docs/adr/0037](adr/0037-release-when-everything-is-ready.md)) |
| D111 | Updates install only when the person starts them, and a clear message says when one is ready. The owner, through the A9 session, to that recommendation: "yes" | 2026-12-28 | P1.40; the notice is on since beonux-shell 1603848c7 ([docs/adr/0027](adr/0027-updates-when-the-person-wants.md)) |
| D112 | The dock always shows a browser, in the order of Apple's: files, launcher, browser, terminal, store, settings. The owner, through the A9 session: "a browser is the minimum to display. Use the same order the way Apple has apps in its dock". Which browser is asked | 2026-12-28 | P1.40; beonux-shell 1ee1afdbb. Until one is installed, its place opens the welcome with the button for Chrome ([docs/adr/0025](adr/0025-apps-from-flathub.md)) |
| D113 | A window that is moved to another screen glides across: it is seen on both screens on its way. Each screen keeps its own row, and the two rows do not scroll together (replaced by D274 on 2026-12-31). The owner, through the website's session, to "Do you want me to tell beonux-core to add the gliding window to 0.0.1, accepting one more image build and a two-screen test": "yes, rewrite the rest of the site the same way but on the hero infinite scrolling is it really the behavious of the window manager?" | 2026-12-28 | P1.36; seen on two virtual screens by `test_a_window_glides_to_the_next_screen` in beonux-makiniri. The row ends at its first and its last window and never goes round ([docs/adr/0014](adr/0014-window-border-and-pill.md)) |
| D114 | The dock's browser and the button in the welcome are Chrome. The owner, through the A9 session: "Chrome, and yes accept the terms in the test machine". The second half is for the throwaway test machine of the A9 only | 2026-12-28 | D42 and D112 stay as they are ([docs/adr/0025](adr/0025-apps-from-flathub.md)) |
| D115 | Windows and the desktop answer to Super and Alt with a key, on Beonux and as Option and Command in the Mac app. Super with a letter is for apps, as Command is on a Mac. The owner: "My choice Option + Command everywhere Users will stay familliar with ⌘ C for copy etc" | 2026-12-28 | P1.41 ([docs/adr/0015](adr/0015-keys-corners-and-touch.md)) |
| D116 | Corners of the screen: lower left shows all windows, lower right the windows of the app in use, upper right the desktop. The windows leave for the desktop along the four arms of the X. The shortcut that was used is shown for a moment, on at first, with a switch. The owner, to the sketch and to that switch: "this is perfect! and yes" | 2026-12-28 | P1.41 ([docs/adr/0015](adr/0015-keys-corners-and-touch.md)) |
| D117 | A password has 8 characters or more, 12 are advised, and there is no upper limit. The owner, through the A9 session: "8-12 characters ideally, it would be great to provide support for passkey" | 2026-12-28 | P1.40, P2.10 ([docs/adr/0026](adr/0026-first-start.md)) |
| D118 | Security keys and passkeys of phones are for websites only in 0.0.1. The owner, through the A9 session: "Yes websites only" | 2026-12-28 | P2.10 ([docs/adr/0042](adr/0042-passkeys-kept-by-beonux.md)) |
| D119 | Every repository follows the standards, has a correct README in the same form that lists the whole ecosystem, 100% coverage by unit tests, benchmarks, and Lean and Anneal for its Rust. The owner: "100% unit tests and benches is MANDATORY no compromise" | 2026-12-28 | P1.31, P1.43 ([docs/adr/0033](adr/0033-everything-is-tested.md)) |
| D120 | The QR library moves to beonux/beonux-qr. The owner: "move the all repo to a new repo called beonux-qr within the beonux organization" | 2026-12-28 | P1.43 ([docs/adr/0035](adr/0035-one-repository-for-each-part.md)) |
| D121 | Everything works by touch. The owner: "you MUST make sure all elements are compliant with touch". The measure is ours: 44 by 44 pixels, and nothing only by hovering, a right click or a key | 2026-12-28 | P1.42 ([docs/adr/0015](adr/0015-keys-corners-and-touch.md)) |
| D122 | Four wallpapers, each dark and light: balloon, peak, bay and gold. Approved by the owner in the website's session. In which image is not said. Three start from photographs that are CC0; the licence of our own work on them is the owner's to choose, and no file ships before. The image takes JPEG, the masters stay PNG | 2026-12-29 | P1.7 ([docs/adr/0018](adr/0018-wallpapers-from-free-photographs.md)) |
| D123 | A laptop on battery turns its screen off after 5 minutes and sleeps after 15. On the cable it does neither by itself. The owner, through the A9 session: "2) yes", and here to the same words | 2026-12-29 | P1.39 ([docs/adr/0031](adr/0031-goals-for-memory-and-power.md)) |
| D124 | GNOME's index service stays out of 0.0.1, and Files does not show "Search Everywhere". Searching inside a folder stays, and the launcher finds files. The owner, through the A9 session: "1) yes search everywhere", and here to the same words | 2026-12-29 | P1.41 ([docs/adr/0020](adr/0020-offline-assistant-off-at-first.md)) |
| D125 | Our own store for passkeys, written completely by us and offered to the credentialsd project only when it is finished and tested. The owner, through the A9 session: "I want to work on my own one, create it completely and when fully finished and tested then propose it to this community" | 2026-12-29 | P2.10 ([docs/adr/0042](adr/0042-passkeys-kept-by-beonux.md)) |
| D126 | The French of System Settings is approved, as listed on 28 December. The owner, through the A9 session: "french translation is sound" | 2026-12-29 | P1.41 ([docs/adr/0039](adr/0039-words-and-languages.md)) |
| D127 | The four wallpaper pairs are in the next image. Dusk and Porcelain stay the standard pair. The owner: "yes to all your recommendations, wallpapers in the next image". Our own work on them is under CC0, through the website session: "Creative Commons Zero" | 2026-12-29 | P1.41 ([docs/adr/0018](adr/0018-wallpapers-from-free-photographs.md)) |
| D128 | The goal of 500 MB counts what programs and the desktop use, without the bookkeeping of the kernel, about 280 MB. The owner: "yes to all your recommendations, wallpapers in the next image" | 2026-12-29 | P1.40 ([docs/adr/0031](adr/0031-goals-for-memory-and-power.md)) |
| D129 | `xdg-desktop-portal-wlr` is approved by name. Input methods for Chinese and Japanese are not in the first image. The owner: "yes to all your recommendations, wallpapers in the next image" | 2026-12-29 | P1.41 ([docs/adr/0022](adr/0022-nothing-looks-without-a-yes.md)) |
| D130 | "Beonux" is a Reserved Font Name: a changed font needs another name. The owner, through the A9 session: "3) yes" | 2026-12-29 | P1.41 ([docs/adr/0017](adr/0017-fonts-of-our-own.md)) |
| D131 | The old copies of settings files in beonux-settings go (F291). The owner: "yes to all your recommendations, wallpapers in the next image" | 2026-12-29 | P1.20 ([docs/adr/0019](adr/0019-system-settings-is-a-program.md)) |
| D132 | Texts say that Beonux should run on Macs with an Intel processor and that we have not tried one yet, until one has passed. The owner: "yes to all your recommendations, wallpapers in the next image" | 2026-12-29 | P1.38 ([docs/adr/0028](adr/0028-computers-beonux-is-for.md)) |
| D133 | A public repository beonux-i18n holds the list of words, the French style rules and one check, ready for 0.0.1. The texts stay beside their code. The owner, through the A9 session: "create beonux-i18n and make it ready for 0.0.1", and that the repository must be public | 2026-12-29 | P1.41 ([docs/adr/0035](adr/0035-one-repository-for-each-part.md)) |
| D134 | A public repository beonux-passkey, under MIT OR Apache-2.0, is built by the A9 session beside 0.0.1. Nothing in the image depends on it, and each package is approved by name first. The owner, through the A9 session: "yes" | 2026-12-29 | P2.10 ([docs/adr/0042](adr/0042-passkeys-kept-by-beonux.md)) |
| D135 | beonux-settings holds System Settings only. Besides the outdated copies (D131), the exact copies and the tuning files that no image had go too. The owner: "yes please" | 2026-12-29 | P1.20 ([docs/adr/0019](adr/0019-system-settings-is-a-program.md)) |
| D136 | Quantum computers: the image tests that SSH and web connections use ML-KEM with X25519, with kyberlib as an independent judge; updates get a second signature with ML-DSA from the OpenSSL in the image; kyberlib comes into our own programs that exchange keys after an outside audit of it, and OpenSSL and OpenSSH keep their own code. The owner: "you MUST make sure that beonux is embedding deep into the OS https://github.com/sebastienrousseau/kyberlib", and to this proposal: "ok proceed with this approach" | 2026-12-29 | P1.44 ([docs/adr/0008](adr/0008-two-signatures-on-updates.md)) |
| D137 | 0.0.1 has no date: it comes out when everything is ready (D84), and 1 January 2027 leaves `AGENTS.md`. Merging to `main` still needs the owner's word. The owner, by form: "Yes, no date" | 2026-12-29 | the release map; `AGENTS.md` ([docs/adr/0037](adr/0037-release-when-everything-is-ready.md)) |
| D138 | Preview, Video and Music are all in 0.0.1, as D97 to D99 say. The owner, by form, to moving them to 0.0.2: "All three in 0.0.1" | 2026-12-29 | P1.37 ([docs/adr/0024](adr/0024-own-apps-for-pictures-films-music.md)) |
| D139 | Approved by name for these apps and beonux-common. Rust: `gtk4`, `poppler-rs`, `gstreamer`, `gstreamer-play`. Image: `poppler-glib`, `gstreamer`, `gst-plugins-base`, `gst-plugins-good`, `gst-libav`, `gst-plugin-gtk4`. Shown to the owner: 62 packages for `gtk4`, 2 more for poppler, 22 more for GStreamer. Not `rusqlite`: Music keeps an index of its own. Papers leaves once Preview shows every PDF of the test set. Four answers by form | 2026-12-29 | P1.37 ([docs/adr/0010](adr/0010-few-named-dependencies.md)) |
| D140 | beonux-preview is GPL-3.0-or-later, because poppler is under the GPL. The owner, by form: "Yes, and GPL for Preview" | 2026-12-29 | P1.37 ([docs/adr/0024](adr/0024-own-apps-for-pictures-films-music.md)) |
| D141 | The bar at the top stays as it is in 0.0.1. The study with five to seven people comes after it and decides about 0.0.2. The owner, by form: "Ship as it is" | 2026-12-29 | P1.41 ([docs/adr/0014](adr/0014-window-border-and-pill.md)) |
| D142 | The password window is never in a shared picture of the screen, whatever the switch for messages says. The owner, by form: "Yes, always hide it" | 2026-12-29 | F329 ([docs/adr/0022](adr/0022-nothing-looks-without-a-yes.md)) |
| D143 | The release key is an encrypted file on a USB stick of the owner, not a security key. The owner chose it knowing that whoever has the file and its password can sign as Beonux | 2026-12-29 | P0.7 ([docs/adr/0036](adr/0036-how-we-work.md)) |
| D144 | Secure Boot with our own key is in 0.0.1. Opening the disk with the TPM comes later; the passphrase stays. The owner, by form: "Secure Boot yes, TPM later" | 2026-12-29 | P0.7; P0.23 leaves 0.0.1 ([docs/adr/0003](adr/0003-disk-opens-with-a-passphrase.md)) |
| D145 | NVIDIA is in 0.0.1, as a signed extension. Somebody must try it on a computer with such a card. The owner, by form: "Yes, in 0.0.1" | 2026-12-29 | P1.9, P1.39 ([docs/adr/0006](adr/0006-nvidia-as-an-extension.md)) |
| D146 | Beside the GEEKOM A9 the owner can test on a Mac with Intel; its model is not named yet. The plan wants four computers and one with NVIDIA, so two or three are missing | 2026-12-29 | P1.39 ([docs/adr/0028](adr/0028-computers-beonux-is-for.md)) |
| D147 | `main` is empty before the first release in every repository but `.github`, whose `main` GitHub shows as the page of the organisation. The owner, by form: "Yes, all seven" | 2026-12-29 | P1.31; beonux-icons and beonux-makiniri remain ([docs/adr/0035](adr/0035-one-repository-for-each-part.md)) |
| D148 | D105 to D114 and D117 to D122, which came through the other sessions, are confirmed. The owner, by form: "Yes, all correct" | 2026-12-29 | none ([docs/adr/0036](adr/0036-how-we-work.md)) |
| D149 | `gst-plugin-va` and `gst-plugin-dav1d` are approved by name too, beside D139, and go into the image together with the Video app. Measured by the A9 session on the GEEKOM, 4K at 60 pictures a second: 5 to 6 % of one core and 78 MB with the graphics chip, 105 to 108 % and 428 to 625 MB without; AV1 shows no picture with D139 alone. `gst-plugin-dav1d` was not tried yet. Not `gst-plugins-ugly`, so .wmv and .wma do not open. The owner, by form: "Yes, both" | 2026-12-29 | P1.37 ([docs/adr/0034](adr/0034-packages-approved-by-name.md)) |
| D150 | The Intel Mac of the tests is a MacBook Air of 2018 to 2020, so it has the T2 chip: MacBookAir9,1 of 2020, Core i5-1030NG7, 16 GB, as the owner said on 2026-12-29. Nobody has a computer with an NVIDIA card to test: the driver is built and marked as not tried, and the owner is asked again before 0.0.1 whether it ships like that. The owner, by form: "MacBook Air 2018 to 2020" and "Nobody yet" | 2026-12-29 | P1.9, P1.38 ([docs/adr/0028](adr/0028-computers-beonux-is-for.md)) |
| D151 | The app for videos is called Video on the screen and on the websites, not Movies. The owner, by form: "Video". Replaced by D155 | 2026-12-29 | P1.37 ([docs/adr/0024](adr/0024-own-apps-for-pictures-films-music.md)) |
| D152 | Beonux keeps passkeys itself in 0.0.1, with our own beonux-passkey, on computers with a security chip. It stays in only if a real sign-in on a website works. This replaces the part of D134 that kept it out of the image. The owner, by form: "Yes, in 0.0.1" | 2026-12-29 | P2.10 ([docs/adr/0042](adr/0042-passkeys-kept-by-beonux.md)) |
| D153 | Names of tests and functions follow one rule in every Beonux repository, after Apple's published guidelines, and the rule goes into the standards for every repository. In beonux-shell every name is changed too, about 1,900 of them from Dux Shell; from then on each update from there is merged by hand. The owner: "maybe apply the way Apple does it and add this rule to the standards globally", and by form: "Every name" | 2026-12-29 | P1.45 ([docs/adr/0033](adr/0033-everything-is-tested.md)) |
| D154 | `plymouth.ignore-serial-consoles` joins the start options, so that a serial port does not turn the picture into text. The owner, by form: "Yes, add it" | 2026-12-29 | P1.41 ([docs/adr/0026](adr/0026-first-start.md)) |
| D155 | In the system the two apps are called Audio Player and Video Player. Their repositories stay `beonux-music` and `beonux-video`. This replaces D151. In French: Lecteur audio and Lecteur vidéo, confirmed by form. The owner: "the Audio Player should be called Audio Player in the OS, name on the github repo can stay consistent. And also the other one MUST be named Video Player." | 2026-12-29 | P1.37 ([docs/adr/0024](adr/0024-own-apps-for-pictures-films-music.md)) |
| D156 | Beonux builds the one faulty library of plymouth with its own small repair, `packages/beonux-plymouthd`, until Arch ships a repaired release. `meson` and `libevdev-dev` are approved for the build only. The owner, by form: "Yes, build with repair" | 2026-12-29 | P1.41 ([docs/adr/0026](adr/0026-first-start.md)) |
| D157 | The source of every part whose licence asks for it is published beside each release | 2026-12-29 | P1.46 ([docs/adr/0038](adr/0038-licences-and-legal-texts.md)) |
| D158 | beonux-typography may use wrangler 4.173.1 | 2026-12-29 | P1.32 ([docs/adr/0034](adr/0034-packages-approved-by-name.md)) |
| D159 | The night plan of 29 December: 9 items for the system, 6 for the A9 session, 5 for the websites, and four more | 2026-12-29 | P1.47 ([docs/adr/0036](adr/0036-how-we-work.md)) |
| D160 | Every fix goes both ways between Dux Shell and beonux-shell. The owner writes the sentences of each pull request to Dux Shell, as that project asks; each fix is fully tested and shown. The owner: "Making sure all dux shell PRs and issues are fully ported to beonux-shell but also any fixes done on beonux-shell that benefits dux-shell are raised as a PR upstream." | 2026-12-29 | P1.50 ([docs/adr/0044](adr/0044-fixes-go-both-ways.md)) |
| D161 | The wallpaper Peacock (Hannes Wolf, CC0) replaces Bay, The Wave is dropped, and System Settings offers all six. In French, Peacock is Paon. This replaces the part of D122 that names Bay | 2026-12-29 | P1.7 ([docs/adr/0018](adr/0018-wallpapers-from-free-photographs.md)) |
| D162 | `libheif` opens the photos of phones in Preview | 2026-12-29 | P1.37 ([docs/adr/0024](adr/0024-own-apps-for-pictures-films-music.md)) |
| D163 | The self-check of the USB key comes after 0.0.1 | 2026-12-29 | P1.39 ([docs/adr/0029](adr/0029-usb-key-starts-the-same-image.md)) |
| D164 | Beonux stays below 1 GB of memory after sign-in and opens a window of its own apps 0.1 s after the click. Agents that speak MCP may see the screen, click and type through the window manager; Beonux asks first, Stop stays in the bar, and they pause when the person touches a key or the pointer. The owner: "Set it up" | 2026-12-29 | P1.47, P1.48 ([docs/adr/0023](adr/0023-agents-ask-every-time.md)) |
| D165 | One waiting terminal is kept for fast windows, if it takes less than 40 MB. By form: "Yes, if under 40 MB". Measured: 111 MB on image 200 and 150 MB on the GEEKOM A9, so there is none | 2026-12-29 | P1.47 ([docs/adr/0031](adr/0031-goals-for-memory-and-power.md)) |
| D166 | Only programs that are named may take pictures of the screen. By form: "Yes, named programs only" | 2026-12-29 | P1.48 ([docs/adr/0022](adr/0022-nothing-looks-without-a-yes.md)) |
| D167 | systemd-homed and systemd-nsresourced are switched off. By form: "Yes, switch them off". P2.3 would switch the first on again | 2026-12-29 | P1.47 ([docs/adr/0031](adr/0031-goals-for-memory-and-power.md)) |
| D168 | balenaEtcher is the first program for writing the USB key that is tested. The website names it once a key written with it has started a computer | 2026-12-29 | P1.39 ([docs/adr/0028](adr/0028-computers-beonux-is-for.md)) |
| D169 | The screen stays awake while a film runs, and the cup in the bar shows it | 2026-12-29 | P1.37 ([docs/adr/0024](adr/0024-own-apps-for-pictures-films-music.md)) |
| D170 | The window of a film takes the shape of the film | 2026-12-29 | P1.37 ([docs/adr/0024](adr/0024-own-apps-for-pictures-films-music.md)) |
| D171 | Sebastien Rousseau is named as responsible in the Privacy Policy, with beonux.com/contact; the launch schedule leaves the website | 2026-12-29 | P1.46 ([docs/adr/0038](adr/0038-licences-and-legal-texts.md)) |
| D172 | Agents that see, click and type are in 0.0.1, off until a person switches them on | 2026-12-30 | P1.48 ([docs/adr/0023](adr/0023-agents-ask-every-time.md)) |
| D173 | The two keys for updates get the strongest settings: ML-DSA-87 beside Ed25519, one password of at least 20 characters. The owner: "I want to make sure that key is pQC ideally or extremly secure" | 2026-12-30 | P0.7, P1.44 ([docs/adr/0008](adr/0008-two-signatures-on-updates.md)) |
| D174 | A check of our own for tests that were lost, skipped or silenced, instead of Skylos: a public repository `sebastienrousseau/nulskip`, without other packages | 2026-12-30 | P1.18 ([docs/adr/0033](adr/0033-everything-is-tested.md)) |
| D175 | The website says that the software is open source, and that icons, logo and name are protected. The icons keep all rights for now | 2026-12-30 | P1.46 ([docs/adr/0038](adr/0038-licences-and-legal-texts.md)) |
| D176 | Terms and Privacy Policy go to the owner for approval once each statement was checked against the finished image | 2026-12-30 | P1.46 ([docs/adr/0038](adr/0038-licences-and-legal-texts.md)) |
| D177 | The button for support leads to GitHub Sponsors | 2026-12-30 | P1.46 ([docs/adr/0040](adr/0040-money.md)) |
| D178 | Agents ask every time. There is no "always allow" | 2026-12-30 | P1.48 ([docs/adr/0023](adr/0023-agents-ask-every-time.md)) |
| D179 | The two keys for updates were made on 2026-12-30 and lie in the owner's KeePassXC database, not on a USB stick. This replaces D143. The fingerprint of the OpenPGP one is `E6A8C8FDEBD4A081C22C58F96BA711AF81E156AE`. The owner: "I would rather to save the keys in my KeePassXC" | 2026-12-30 | P0.7 ([docs/adr/0008](adr/0008-two-signatures-on-updates.md)) |
| D180 | An app for macOS puts Beonux beside it, without a USB key: a real start and not a window, and macOS stays. The owner, by form: "Real start beside macOS", "It stays, side by side", "A Mac app with a window" | 2026-12-30 | P1.51 ([docs/adr/0043](adr/0043-app-for-macos.md)) |
| D181 | The app is in 0.0.1 only once it is proved on the MacBook Air of the owner | 2026-12-30 | P1.51 ([docs/adr/0043](adr/0043-app-for-macos.md)) |
| D182 | It has a repository of its own, `beonux-mac`, public | 2026-12-30 | P1.51 ([docs/adr/0043](adr/0043-app-for-macos.md)) |
| D183 | Whatever a person meets needs no manual. Every new screen, step and text is reviewed in three answers: what is in the way, what to cut, the detail that makes it. The owner asked for it in the standards | 2026-12-30 | section 19 of the standards 0.0.32, which waits for the signature ([docs/adr/0036](adr/0036-how-we-work.md)) |
| D184 | Beonux comes to Macs with an M1 or M2 chip. M3 follows once Linux has accelerated graphics there; M4 and M5 cannot be installed yet. The owner, by form: "M1 and M2 first" | 2026-12-30 | P1.52 ([docs/adr/0011](adr/0011-macs-with-apple-chips.md)) |
| D185 | It is part of 0.0.1, which waits for it. The owner chose this knowing that the first release comes much later | 2026-12-30 | P1.52, P1.40 ([docs/adr/0011](adr/0011-macs-with-apple-chips.md)) |
| D186 | The image for ARM takes its packages from Arch Linux ARM and from asahi-alarm. Approved by name: `linux-asahi`, `m1n1`, `uboot-asahi`, `asahi-scripts`, `asahi-fwextract`, `asahi-audio`, `speakersafetyd`. Who publishes them is looked at before the first use | 2026-12-30 | P1.52 ([docs/adr/0011](adr/0011-macs-with-apple-chips.md)) |
| D187 | The Mac for these tests is a used MacBook Air with M1, bought once Beonux starts in a virtual machine. The MacBook Pro of the owner is not used for it | 2026-12-30 | P1.52, P1.39 ([docs/adr/0028](adr/0028-computers-beonux-is-for.md)) |
| D188 | The day of 30 December 2026 is worked on `night/2026-12-30-day`, unsigned until the owner signs. Its 24 items were approved one by one by form, and the owner added: "You also MUST bring scores to >= 9 everywhere" | 2026-12-30 | section 5 ([docs/adr/0036](adr/0036-how-we-work.md)) |
| D189 | Films and songs in patented formats play from the start, as in Arch Linux. A format is taken out quickly if somebody with a right to it objects. No lawyer has looked at this. The owner, by form: "Do as Arch does" | 2026-12-30 | P1.37 ([docs/adr/0024](adr/0024-own-apps-for-pictures-films-music.md)) |
| D190 | `main` is protected in every repository of Beonux, by a script that the owner runs | 2026-12-30 | P0.15, P0.19 ([docs/adr/0035](adr/0035-one-repository-for-each-part.md)) |
| D191 | beonux-calamares and beonux-iso are archived, by a script that the owner runs. What is still used moves first | 2026-12-30 | P1.22 ([docs/adr/0035](adr/0035-one-repository-for-each-part.md)) |
| D192 | The owner tests on the MacBook Air on 2026-12-31, from a USB stick | 2026-12-30 | P1.39 ([docs/adr/0028](adr/0028-computers-beonux-is-for.md)) |
| D193 | GitHub's action `attest-build-provenance` is approved by name for the release build | 2026-12-30 | P0.2 ([docs/adr/0034](adr/0034-packages-approved-by-name.md)) |
| D194 | `cargo-deny` is approved by name for the checks of the four repositories without it | 2026-12-30 | P0.19 ([docs/adr/0034](adr/0034-packages-approved-by-name.md)) |
| D195 | Every repository gets the OpenSSF Best Practices badge. The owner: "you need to do it and fill everything using this laptop chrome and for all beonux repositories" | 2026-12-30 | P0.19 ([docs/adr/0036](adr/0036-how-we-work.md)) |
| D196 | An agent asks each time before it sees or types into a terminal window | 2026-12-30 | P1.48 ([docs/adr/0023](adr/0023-agents-ask-every-time.md)) |
| D197 | The launcher keeps no questions to Beonux AI in its history, and Beonux keeps a list of what agents did, without texts or pictures. Both by form | 2026-12-30 | P1.48 ([docs/adr/0020](adr/0020-offline-assistant-off-at-first.md)) |
| D198 | `llama.cpp` and `mise` are built from source for ARM, and the kernel for ARM is built by us with lockdown on once the image starts. Both by form | 2026-12-30 | P1.52 ([docs/adr/0034](adr/0034-packages-approved-by-name.md)) |
| D30 | Lean stays only where it models code that ships; copied proofs leave the sibling repositories. By form | 2026-12-30 | P1.18 ([docs/adr/0033](adr/0033-everything-is-tested.md)) |
| D199 | Audio Player and Video Player share one frame, with the menu under the "b" | 2026-12-30 | P1.37 ([docs/adr/0046](adr/0046-our-apps-look-like-one.md)) |
| D200 | Audio Player has colours in place of skins: Beonux, From the cover, Amber, Paper and Meadow. The small Video Player is always dark | 2026-12-30 | P1.37 ([docs/adr/0046](adr/0046-our-apps-look-like-one.md)) |
| D201 | The "b" is the menu in every app of ours | 2026-12-30 | P1.32 ([docs/adr/0046](adr/0046-our-apps-look-like-one.md)) |
| D202 | `sd`, `git-delta`, `alacritty`, `bottom`, `dust`, `gitui`, `tealdeer`, `hyperfine`, `bandwhich` and `xh` are approved by name and in the image. Alacritty left again (D298) | 2026-12-30 | P1.49 ([docs/adr/0045](adr/0045-everyday-tools-and-one-click.md)) |
| D203 | Zed, Nushell, Helix, Zellij, Atuin and RustDesk install by one click and are not in the image | 2026-12-30 | P1.49 ([docs/adr/0045](adr/0045-everyday-tools-and-one-click.md)) |
| D204 | WordCraft, GridCraft, DeckCraft and PdfCraft install by one click | 2026-12-30 | P1.49 ([docs/adr/0045](adr/0045-everyday-tools-and-one-click.md)) |
| D205 | The general part of the owner's dotfiles is on for everybody. Nothing private goes into an image | 2026-12-30 | P1.49 ([docs/adr/0045](adr/0045-everyday-tools-and-one-click.md)) |
| D206 | The commands people type are the ones written in Rust (uutils), "Rust everywhere" | 2026-12-30 | P2.6 ([docs/adr/0045](adr/0045-everyday-tools-and-one-click.md)) |
| D207 | X11 stays out: no `xwayland-satellite` | 2026-12-30 | P1.49 ([docs/adr/0045](adr/0045-everyday-tools-and-one-click.md)) |
| D208 | `paru` is not in the image | 2026-12-30 | P1.49 ([docs/adr/0045](adr/0045-everyday-tools-and-one-click.md)) |
| D209 | `xdg-desktop-portal-gnome` stays out | 2026-12-30 | P1.47 ([docs/adr/0045](adr/0045-everyday-tools-and-one-click.md)) |
| D210 | The answers for the OpenSSF badge are given under CDLA-Permissive-2.0, for every entry | 2026-12-30 | P0.19 ([docs/adr/0036](adr/0036-how-we-work.md)) |
| D211 | The owner answers for the two questions of the badge about knowledge of security | 2026-12-30 | P0.19 ([docs/adr/0036](adr/0036-how-we-work.md)) |
| D212 | dotfiles 0.2.581 on the owner's Mac | 2026-12-30 | P1.49 ([docs/adr/0036](adr/0036-how-we-work.md)) |
| D213 | Standards 0.0.33 on every machine | 2026-12-30 | P1.18 ([docs/adr/0036](adr/0036-how-we-work.md)) |
| D214 | Files keeps the menu of GNOME in 0.0.1; our own apps have the "b" | 2026-12-30 | P1.49 ([docs/adr/0046](adr/0046-our-apps-look-like-one.md)) |
| D215 | Preview is the only app for PDFs, so Papers leaves the image | 2026-12-30 | P1.37 ([docs/adr/0046](adr/0046-our-apps-look-like-one.md)) |
| D216 | After a touch an agent waits until the person presses Continue | 2026-12-30 | P1.48 ([docs/adr/0023](adr/0023-agents-ask-every-time.md)) |
| D217 | The lock screen names the song or film that plays | 2026-12-30 | P1.37 ([docs/adr/0030](adr/0030-network-says-little.md)) |
| D218 | The website shows how often Beonux was downloaded, once there is a release | 2026-12-30 | P1.33 ([docs/adr/0041](adr/0041-website-shows-the-real-desktop.md)) |
| D219 | Beonux AI opens apps in 0.0.1, and asks before it opens anything | 2026-12-30 | P1.48 ([docs/adr/0020](adr/0020-offline-assistant-off-at-first.md)) |
| D220 | A clock with alarms, a calculator and a calendar are in 0.0.1 and written by us. The calendar keeps its events on this computer only | 2026-12-30 | P1.53 ([docs/adr/0046](adr/0046-our-apps-look-like-one.md)) |
| D221 | `fprintd` and `libfprint` are approved. Fingerprint is built and stays hidden until it has worked with a real reader; 0.0.1 does not wait for it | 2026-12-30 | P1.54 ([docs/adr/0047](adr/0047-sign-in-with-a-key-or-a-finger.md)) |
| D222 | A security key can sign in and unlock: `pam-u2f` and `libfido2` are approved. Off at first, and the password always works | 2026-12-30 | P1.54 ([docs/adr/0047](adr/0047-sign-in-with-a-key-or-a-finger.md)) |
| D223 | `libgusb` and `libcbor` are approved: the drivers for fingerprint readers and the library for security keys need them | 2026-12-30 | P1.54 ([docs/adr/0047](adr/0047-sign-in-with-a-key-or-a-finger.md)) |
| D224 | Three public repositories for the small apps: beonux-clock, beonux-calculator and beonux-calendar. "these apps MUST be in Rust" | 2026-12-30 | P1.53 ([docs/adr/0046](adr/0046-our-apps-look-like-one.md)) |
| D225 | The clock, calendar and calculator work like the ones of macOS, and each also opens from the top bar, "like Dato on macOS" | 2026-12-30 | P1.53 ([docs/adr/0046](adr/0046-our-apps-look-like-one.md)) |
| D226 | The release aimed at 1 January 2027 is Beonux for PCs and Intel Macs, by USB key. The Mac app and the image for M1 and M2 follow. This changes D181 and D184 | 2026-12-30 | P1.51, P1.52 ([docs/adr/0048](adr/0048-first-release-for-pcs-with-our-own-key.md)) |
| D227 | Calculator, Calendar and Clock go into the release only if they pass in the image; if not, they come with the next version | 2026-12-30 | P1.53 ([docs/adr/0046](adr/0046-our-apps-look-like-one.md)) |
| D228 | The first release does not ask people to turn Secure Boot off. The owner builds and signs the image, and each person adds our key once. A signature through Microsoft was not chosen | 2026-12-30 | P0.7 ([docs/adr/0048](adr/0048-first-release-for-pcs-with-our-own-key.md)) |
| D229 | Calculator as drawn: ready to type; Scientific, Programmer and Units under the "b"; the last sums stay in sight | 2026-12-30 | P1.53 ([docs/adr/0046](adr/0046-our-apps-look-like-one.md)) |
| D230 | Calendar as drawn: drag over an empty hour, type a name, press Enter; no small month beside the large one | 2026-12-30 | P1.53 ([docs/adr/0046](adr/0046-our-apps-look-like-one.md)) |
| D231 | The top bar as drawn: a click on the time shows the month, the next events and the world times; a timer shows while it runs; a small calculator opens beside it | 2026-12-30 | P1.53 ([docs/adr/0046](adr/0046-our-apps-look-like-one.md)) |
| D232 | The help pages of the tldr project (CC BY 4.0) go into the image, so that help works offline, and are named in Attributions | 2026-12-30 | P1.46 ([docs/adr/0034](adr/0034-packages-approved-by-name.md)) |
| D233 | The exact package files of a release are kept beside our build, so that it can be built again | 2026-12-30 | P0.3 ([docs/adr/0034](adr/0034-packages-approved-by-name.md)) |
| D234 | Release, website, handbook and press go online together, with real pictures. "All must be in sync as part as the same ecosystem" | 2026-12-30 | P1.49 ([docs/adr/0041](adr/0041-website-shows-the-real-desktop.md)) |
| D235 | "All scores must be at 9/10 in all categories no exceptions. All must be 100% unit tested, LEAN tested, benchmark at 100%, all metrics, golden ratio algorithm must be validated everywhere" | 2026-12-30 | P1.42 ([docs/adr/0037](adr/0037-release-when-everything-is-ready.md)) |
| D236 | A Mac with a T2 chip stays in 0.0.1. The guide says plainly that it needs "No Security" in Apple's own menu, and how to undo it | 2026-12-30 | P0.7 ([docs/adr/0051](adr/0051-sign-the-tested-image.md)) |
| D237 | The Terms and the Privacy Policy are approved in English and French, and are in the image | 2026-12-30 | P1.46 ([docs/adr/0038](adr/0038-licences-and-legal-texts.md)) |
| D238 | Beonux Terminal, our own, is the terminal of 0.0.1. "The release waits for it" | 2026-12-30 | P1.49 ([docs/adr/0049](adr/0049-terminal-of-our-own.md)) |
| D239 | beonux-terminal is a public repository, may use the crate `rustix`, and its part for macOS may hold the unsafe code of a C interface | 2026-12-30 | P1.49 ([docs/adr/0049](adr/0049-terminal-of-our-own.md)) |
| D240 | Every Rust crate begins with `#![forbid(unsafe_code)]` and `#![warn(missing_docs)]`. The exceptions are named one by one | 2026-12-30 | P1.42 ([docs/adr/0050](adr/0050-no-unsafe-code.md)) |
| D241 | All Rust code has fuzz targets under ClusterFuzzLite, and tests that reach all of it | 2026-12-30 | P1.42 ([docs/adr/0050](adr/0050-no-unsafe-code.md)) |
| D242 | The release is the image that GitHub built and tested. The owner signs its start files afterwards | 2026-12-30 | P0.7 ([docs/adr/0051](adr/0051-sign-the-tested-image.md)) |
| D243 | The work reaches `main` as one signed commit for each repository, by pull request | 2026-12-30 | P0.15 ([docs/adr/0051](adr/0051-sign-the-tested-image.md)) |
| D244 | A computer whose firmware cannot add our key is not supported in 0.0.1. Nobody is asked to turn Secure Boot off | 2026-12-30 | P0.7 ([docs/adr/0051](adr/0051-sign-the-tested-image.md)) |
| D245 | The owner made the key for Secure Boot on 2026-12-30. Its secret half is only in their KeePassXC | 2026-12-30 | P0.7 ([docs/adr/0051](adr/0051-sign-the-tested-image.md)) |
| D246 | The oldest Rust that our code promises is that of Debian Stable, 1.85 now. Apps with windows need 1.92, as GTK's Rust crate has a fault before that | 2026-12-30 | P1.23 ([docs/adr/0036](adr/0036-how-we-work.md)) |
| D247 | All our Rust crates get ready for crates.io and come out together as parts of Beonux, except the installer and the updater. The owner publishes them | 2026-12-30 | P1.23 ([docs/adr/0035](adr/0035-one-repository-for-each-part.md)) |
| D248 | makiniri for macOS is a direct download, not in the App Store | 2026-12-30 | P1.35 ([docs/adr/0035](adr/0035-one-repository-for-each-part.md)) |
| D249 | Proofs that were copied from another repository and check nothing there leave it. Proofs about code that ships stay | 2026-12-30 | P1.18 ([docs/adr/0009](adr/0009-proved-decisions.md)) |
| D250 | The website shows real windows of Beonux | 2026-12-30 | P1.49 ([docs/adr/0041](adr/0041-website-shows-the-real-desktop.md)) |
| D251 | Approved by name: Shaderc, glslang and SPIRV-Tools for the graphics of the ARM image after 0.0.1, ruff in the checks of `.github`, govulncheck in those of the shell, and zstd from the public packages of Arch | 2026-12-30 | P1.23 ([docs/adr/0034](adr/0034-packages-approved-by-name.md)) |
| D252 | Clock as drawn | 2026-12-30 | P1.53 ([docs/adr/0046](adr/0046-our-apps-look-like-one.md)) |
| D253 | The time from a key to the picture is measured on the real screen of the GEEKOM on 2026-12-31, after 08:00 | 2026-12-30 | P1.21 ([docs/adr/0033](adr/0033-everything-is-tested.md)) |
| D254 | Light and dark change with sunrise and sunset, and the wallpaper with them. The warmth of the screen is a slider down to deep red. Our own, without a new package | 2026-12-30 | P1.49 ([docs/adr/0016](adr/0016-design-from-one-guide.md)) |
| D255 | One standard for buttons, fields, choices, lists and tabs in all of Beonux, and on its website. It is learnt from Apple's guidelines and written in our own words. The owner: "this is everywhere in the beonux OS. You must enhance the beonux design and UX standards and its website as well" | 2026-12-30 | P1.53, P1.49 ([docs/adr/0046](adr/0046-our-apps-look-like-one.md)) |
| D256 | Timer, alarms and stopwatch of Clock come closer to the layout of the clock on the owner's phone. This changes D252 | 2026-12-30 | P1.53 ([docs/adr/0046](adr/0046-our-apps-look-like-one.md)) |
| D257 | The guide for the Secure Boot key is approved: "Add the Beonux key once" | 2026-12-30 | P0.7 ([docs/adr/0008](adr/0008-two-signatures-on-updates.md)) |
| D258 | Each window has a handle in the middle of its top edge. A click, a tap or the key opens the pill, which has six dots to move the window by and plain words: Width, Keep in view, Hide, Close. This changes D141 for the pill, not for the bar. The owner: "there are still a too big assumptions that any users will know how to control Windows", and by form "Yes, build it" | 2026-12-30 | P1.41 ([docs/adr/0052](adr/0052-a-handle-on-every-window.md)) |
| D259 | Every symbol and every control of the interface is an SVG, drawn at the size and scale of the screen. The owner: "all UI elements MUST be svg only". Photos and wallpapers are pictures. The start screen before the desktop reads only PNG | 2026-12-30 | P1.49 ([docs/adr/0053](adr/0053-the-interface-is-svg.md)) |
| D260 | The dotfiles of D205 are in 0.0.1, from the owner's release 0.2.582, and 0.0.1 waits for it. The owner by form: "Yes, 0.0.1 waits for them" | 2026-12-30 | P1.49 ([docs/adr/0045](adr/0045-everyday-tools-and-one-click.md)) |
| D261 | The library of our look goes to crates.io with the mark in it and a note that the mark is not free to use. System Settings does not go there: it works only on Beonux | 2026-12-30 | P1.49 ([docs/adr/0046](adr/0046-our-apps-look-like-one.md)) |
| D262 | GitHub looks for secrets, and stops a push that holds one, in the four newest repositories too: Terminal, Calculator, Calendar and Clock | 2026-12-30 | P1.53 ([docs/adr/0035](adr/0035-one-repository-for-each-part.md)) |
| D263 | Calendar says in new words that a change could not be saved, and that the old file is kept | 2026-12-30 | P1.53 ([docs/adr/0046](adr/0046-our-apps-look-like-one.md)) |
| D264 | Every text of Beonux has 7 to 1, light and dark, measured against the ground it stands on. Terminal has a solid ground for it. The owner: "You MUST ensure 100% AAA. and color ratio compliance everywhere!" | 2026-12-31 | P1.49 ([docs/adr/0054](adr/0054-every-text-reaches-aaa.md)) |
| D265 | Video Player and Audio Player take the shared controls of D255 for 0.0.1, as shown to the owner | 2026-12-30 | P1.53 ([docs/adr/0046](adr/0046-our-apps-look-like-one.md)) |
| D266 | `dosfstools` and `exfatprogs` come into 0.0.1, so that Beonux formats a stick that other computers read. The recommendation was to wait until after 0.0.1 | 2026-12-31 | P1.11 ([docs/adr/0055](adr/0055-sticks-for-other-computers.md)) |
| D267 | Every category of every repository reaches 8 before 0.0.1. Each release is rehearsed to its last step, and the release itself waits for the owner's word, so category 4 says what it still needs | 2026-12-31 | P1.54 ([docs/adr/0056](adr/0056-every-repository-reaches-eight.md)) |
| D268 | Every repository has a workspace in a container, on the official image of Ubuntu 26.04, fixed by its digest | 2026-12-31 | P1.54 ([docs/adr/0056](adr/0056-every-repository-reaches-eight.md)) |
| D269 | The official images of Debian, Fedora and Arch Linux are used in tests on GitHub, fixed by their digests, and nowhere else | 2026-12-31 | P1.54 ([docs/adr/0056](adr/0056-every-repository-reaches-eight.md)) |
| D270 | Whoever reports a security fault gets an answer within 14 days, in every repository, and no other term is promised | 2026-12-31 | P1.54 ([docs/adr/0056](adr/0056-every-repository-reaches-eight.md)) |
| D271 | An inventory of all parts. What nobody needs leaves the image, and each part that we ask for has a reason that a person can read. The owner: "making sure we have a cohesive system that has a true sense of all the components and functions" | 2026-12-31 | P1.24 ([docs/adr/0057](adr/0057-a-list-of-what-beonux-is-made-of.md)) |
| D272 | A fast search over that inventory, by words, category, licence and source, on the website and in Beonux, there without a network and with the local assistant. Its home is the public repository `beonux-inventory` | 2026-12-31 | P1.24 ([docs/adr/0057](adr/0057-a-list-of-what-beonux-is-made-of.md)) |
| D273 | Beonux fetches a newer list only when a person presses a button for it, or with an update that they asked for | 2026-12-31 | P1.24 ([docs/adr/0057](adr/0057-a-list-of-what-beonux-is-made-of.md)) |
| D274 | One row of windows runs through all screens that stand side by side, on from the start, with a switch in System Settings, Displays. It is in 0.0.1. This replaces the rule of D113 that each screen keeps its own row | 2026-12-31 | P1.36 ([docs/adr/0058](adr/0058-one-row-across-the-screens.md)) |
| D275 | A quarter of the screen is one of the widths of a window, in 0.0.1 | 2026-12-31 | P1.36 ([docs/adr/0058](adr/0058-one-row-across-the-screens.md)) |
| D276 | 0.0.1 waits until every repository has 8 in all eight categories, also after 1 January. Releases can reach 8 before the first one when the whole way is automatic and rehearsed up to its last step | 2026-12-31 | P0.2 ([docs/adr/0059](adr/0059-the-scores-come-before-the-date.md)) |
| D277 | Podman and Distrobox stay for now, and leave the image once Beonux can add them with one click. The two pictures without a known maker are out | 2026-12-31 | P1.24 ([docs/adr/0059](adr/0059-the-scores-come-before-the-date.md)) |
| D278 | Two files of the public font Inter 4.1, fixed by their checksums, are read when Beonux Sans is built and tested | 2026-12-31 | P1.24 ([docs/adr/0059](adr/0059-the-scores-come-before-the-date.md)) |
| D279 | The dotfiles for everybody come with 0.0.1 in version 0.2.585. Told by the session that owns them | 2026-12-31 | P0.2 ([docs/adr/0059](adr/0059-the-scores-come-before-the-date.md)) |
| D280 | The manuals go online at docs.beonux.com together with 0.0.1. Until then one that is built and tested can count as 8 for documents | 2026-12-31 | P1.24 ([docs/adr/0060](adr/0060-manuals-come-with-the-release.md)) |
| D281 | `make uninstall` of beonux-shell, -plymouth, -icons and -ai deletes the files that `make install` put there, each by its exact name | 2026-12-31 | P1.54 ([docs/adr/0060](adr/0060-manuals-come-with-the-release.md)) |
| D282 | Lighthouse, axe-core, picosvg, reuse and chardet stay as tools for checks and builds | 2026-12-31 | P1.24 ([docs/adr/0060](adr/0060-manuals-come-with-the-release.md)) |
| D283 | The Wiser One is in 0.0.1: a small tree in the bar opens a card with the quote of the day beside the clock and the month. The owner: "if no break timer user can just click on the tray icon and see the quote of the day in the card of the clock, without a timer" | 2026-12-31 | P1.55 ([docs/adr/0061](adr/0061-the-wiser-one-and-breaks.md)) |
| D284 | The break timer has the usual rhythm: 25 minutes of work, 5 of break, 15 after the fourth round. It is off at first, and replaces three plans of the shell | 2026-12-31 | P1.55 ([docs/adr/0061](adr/0061-the-wiser-one-and-breaks.md)) |
| D285 | No quote in Beonux speaks of death. Nine of 228 places stay empty. The owner, by form: "Remove them no mention of death" | 2026-12-31 | P1.55 ([docs/adr/0061](adr/0061-the-wiser-one-and-breaks.md)) |
| D286 | The photograph by Vitalis Hirschmann, under the Unsplash License, stands behind the quote and nowhere else, with credit | 2026-12-31 | P1.55 ([docs/adr/0061](adr/0061-the-wiser-one-and-breaks.md)) |
| D287 | The French of the quotes goes into a release only after the owner has read it | 2026-12-31 | P1.55 ([docs/adr/0061](adr/0061-the-wiser-one-and-breaks.md)) |
| D288 | Nothing in Beonux comes from a private repository. The owner: "Do not use any private repos by the way in beonux" | 2026-12-31 | P1.37 ([docs/adr/0062](adr/0062-only-public-work-goes-in.md)) |
| D289 | Audio Player keeps its ten looks, and no page names the private player that they follow | 2026-12-31 | P1.37 ([docs/adr/0062](adr/0062-only-public-work-goes-in.md)) |
| D290 | draft and the password generator are not in 0.0.1. Twoofy comes in 0.0.2, once the rights to its pictures, fonts and music are proved | 2026-12-31 | P1.37 ([docs/adr/0062](adr/0062-only-public-work-goes-in.md)) |
| D291 | Every public repository shows its website and its topics on GitHub | 2026-12-31 | P1.24 ([docs/adr/0062](adr/0062-only-public-work-goes-in.md)) |
| D292 | The manuals of Beonux AI, the window manager and the Mac app are in the handbook too, so it has sixteen | 2026-12-31 | P1.24 ([docs/adr/0062](adr/0062-only-public-work-goes-in.md)) |
| D293 | Audio Player works on Linux and macOS, and 0.0.1 waits for the Mac. The owner: "the beonux version must become the official audio player that MUST work on macOS and Linux" | 2026-12-31 | P1.56 ([docs/adr/0063](adr/0063-the-release-waits-for-the-mac-player.md)) |
| D294 | 0.0.1 waits until the owner has read the French quotes of The Wiser One | 2026-12-31 | P1.55 ([docs/adr/0063](adr/0063-the-release-waits-for-the-mac-player.md)) |
| D295 | Media keys and the song in the control centre of a Mac are in 0.0.1. `objc2-media-player`, `objc2`, `objc2-foundation`, `objc2-encode` and `block2` are approved by name, for the Mac only, and one named file may use unsafe code | 2026-12-31 | P1.56 ([docs/adr/0064](adr/0064-how-audio-player-comes-to-the-mac.md)) |
| D296 | We build GTK and GStreamer for the Mac app from source. Homebrew is for trials only, and each tool for the build needs a yes by name. Meson has it, for building only, and FFmpeg and gst-libav with nothing but their sound decoders | 2026-12-31 | P1.56 ([docs/adr/0064](adr/0064-how-audio-player-comes-to-the-mac.md)) |
| D297 | Audio Player on the Mac is for macOS 26 and later, on Apple processors only | 2026-12-31 | P1.56 ([docs/adr/0064](adr/0064-how-audio-player-comes-to-the-mac.md)) |
| D298 | Alacritty leaves Beonux. Terminal is the only one with a window | 2026-12-31 | P1.37 ([docs/adr/0065](adr/0065-one-terminal-with-a-window.md)) |
| D299 | beonux-icons may use `uv` in its checks and its release. No other repository gets it by this | 2026-12-31 | P1.24 ([docs/adr/0010](adr/0010-few-named-dependencies.md)) |
| D300 | Windows move along one even curve in golden times, and a window that comes does so with a small pop | 2026-12-31 | P1.37 ([docs/adr/0066](adr/0066-one-even-movement-and-a-small-pop.md)) |
| D301 | A guard from Tunnelward stands between an agent and each of its tools, and 0.0.1 waits for it. The connector may follow later, off at first. The gateway stays out of the image | 2026-12-31 | P1.57 ([docs/adr/0067](adr/0067-a-guard-between-agents-and-their-tools.md)) |
| D302 | `passmcp` 0.0.11 checks `beonux-agent` in the tests of beonux-ai on GitHub. It is not in the image | 2026-12-31 | P1.57 ([docs/adr/0067](adr/0067-a-guard-between-agents-and-their-tools.md)) |
| D303 | At midnight beonux.com shows one small page, "coming soon". No image is published then | 2026-12-31 | P0.2 ([docs/adr/0068](adr/0068-what-the-last-night-decides.md)) |
| D304 | The guard for the tools of agents and Audio Player for the Mac both have to be in 0.0.1 | 2026-12-31 | P1.57 ([docs/adr/0068](adr/0068-what-the-last-night-decides.md)) |
| D305 | Beonux Passkey leaves 0.0.1 if nobody can try it with a real security key before the release | 2026-12-31 | P1.54 ([docs/adr/0068](adr/0068-what-the-last-night-decides.md)) |
| D306 | `objc2-app-kit` and `objc2-core-foundation` are approved, for Audio Player on the Mac only | 2026-12-31 | P1.37 ([docs/adr/0068](adr/0068-what-the-last-night-decides.md)) |
| D307 | A page about one app may have 100 words instead of 150 | 2026-12-31 | P1.46 ([docs/adr/0068](adr/0068-what-the-last-night-decides.md)) |
| D308 | Whoever reports bad behaviour writes to contact@beonux.com or finds the other addresses on beonux.com/contact, in every repository | 2026-12-31 | P1.46 ([docs/adr/0069](adr/0069-what-the-owner-answered-on-the-last-evening.md)) |
| D309 | Beonux Icons starts at 0.0.1 as every other member does. No version of it was released before | 2026-12-31 | P0.7 ([docs/adr/0069](adr/0069-what-the-owner-answered-on-the-last-evening.md)) |
| D310 | A day in Beonux Calendar may be 43 points wide instead of 44 when its window takes a quarter of a screen that is 1280 wide, and nothing else may | 2026-12-31 | P1.54 ([docs/adr/0069](adr/0069-what-the-owner-answered-on-the-last-evening.md)) |
| D311 | In 0.0.1 no notice says that the list of updates is old. Later Beonux tells a person after some months without a new version | 2026-12-31 | P0.8 ([docs/adr/0069](adr/0069-what-the-owner-answered-on-the-last-evening.md)) |
| D312 | The repair of the memory of Beonux Terminal is in 0.0.1, and the image waits for it. In the owner's words: "Terminal must be repaired for 0.0.1 no matter what" | 2027-01-01 | P0.8 ([docs/adr/0070](adr/0070-terminal-is-repaired-before-the-release.md)) |
| D313 | Every known fault that code can repair is repaired in 0.0.1, in every repository of Beonux. New features stay out. The owner, by form: "Yes, everywhere" | 2027-01-01 | P0.8 ([docs/adr/0071](adr/0071-known-faults-are-repaired-before-the-release.md)) |
| D314 | Quality goes before the hour: the image is frozen when the repairs have passed all tests. The owner, by form: "Quality, later that day" | 2027-01-01 | P0.8 ([docs/adr/0071](adr/0071-known-faults-are-repaired-before-the-release.md)) |
| D315 | An image is built from packages that the repository names with their sums. The owner, by form: "Freeze the packages now" | 2027-01-01 | P0.3 ([docs/adr/0071](adr/0071-known-faults-are-repaired-before-the-release.md)) |
| D316 | NVIDIA is not in 0.0.1, and every list of computers says so. It takes the place of D145. The owner, by form: "Leave it out, say so" | 2027-01-01 | P1.9, P1.39 ([docs/adr/0071](adr/0071-known-faults-are-repaired-before-the-release.md)) |
| D317 | dotfiles 0.2.583 and its four programs may be published once all checks are green, and the owner starts that. The owner, by form: "Yes, when all is green" | 2027-01-01 | P0.2 ([docs/adr/0072](adr/0072-what-may-go-out-before-the-release.md)) |
| D318 | 0.0.1 is signed on 1 January 2027 and published on 2 January. The owner, by form: "Sign today, publish tomorrow" | 2027-01-01 | P0.2 ([docs/adr/0073](adr/0073-what-the-owner-decided-on-the-morning-of-the-release.md)) |
| D319 | The image for a stick is called `beonux-v0.0.1.raw.xz`. The owner, by form: "No file name MUST be beonux-v0.0.1.raw.xz" | 2027-01-01 | P0.2 ([docs/adr/0073](adr/0073-what-the-owner-decided-on-the-morning-of-the-release.md)) |
| D320 | No text of 0.0.1 promises that an update can be taken back; what was tried stays. The owner, by form: "No, take the sentences out" | 2027-01-01 | P0.2 ([docs/adr/0073](adr/0073-what-the-owner-decided-on-the-morning-of-the-release.md)) |
| D321 | The first password on the sign-in screen, the French line in the welcome window, the French start screen and four texts in System Settings, as written. The owner, by form: yes to each | 2027-01-01 | P0.2 ([docs/adr/0073](adr/0073-what-the-owner-decided-on-the-morning-of-the-release.md)) |
| D322 | The fourth highlight says what was not tried and what is not supported. The owner, by form: "Yes, as written" | 2027-01-01 | P0.2 ([docs/adr/0073](adr/0073-what-the-owner-decided-on-the-morning-of-the-release.md)) |
| D323 | Adding a security key in System Settings is repaired in 0.0.1. The owner: "this repair must go in this release" | 2027-01-01 | P0.2 ([docs/adr/0073](adr/0073-what-the-owner-decided-on-the-morning-of-the-release.md)) |
| D324 | With two screens there is one dock, on the main screen, and a person chooses that screen in System Settings. The owner: "the second plug screen extends the main screen by default" | 2027-01-01 | P0.2 ([docs/adr/0073](adr/0073-what-the-owner-decided-on-the-morning-of-the-release.md)) |
| D325 | The image also starts from a disc drive, and the release has it a second time as `beonux-v0.0.1.iso.xz`. The owner, by form: "In 0.0.1" | 2027-01-01 | P0.2 ([docs/adr/0074](adr/0074-what-the-owner-decided-on-the-day-of-signing.md)) |
| D326 | The website says plainly that Macs with an M chip come later, and the privacy text names what an app store learns. The owner, by form: yes to both | 2027-01-01 | P0.2 ([docs/adr/0074](adr/0074-what-the-owner-decided-on-the-day-of-signing.md)) |
| D327 | Passkey stays in 0.0.1: the owner registered, signed in and unlocked with a real security key on image dev.299, in a virtual computer | 2027-01-01 | P0.2 ([docs/adr/0074](adr/0074-what-the-owner-decided-on-the-day-of-signing.md)) |
| D328 | Every app has an icon of the same width and height, in every list. The owner: "All icons MUST have the same size (width and height)" | 2027-01-01 | P0.2 ([docs/adr/0074](adr/0074-what-the-owner-decided-on-the-day-of-signing.md)) |
| D329 | Players stand in the row like every app, and a film floats; Calculator opens as wide as its keys, in the order the owner knows; Calendar has large days and a small month on the right; Preview has our menu. The owner, by form and by message while looking at dev.299 | 2027-01-01 | P0.2 ([docs/adr/0074](adr/0074-what-the-owner-decided-on-the-day-of-signing.md)) |
| D330 | The 76 wordings for the release are approved, with the French subtitle "Un bureau libre et gratuit, pensé pour les esprits bien occupés." and the first sentence of the handbook: "Beonux is a free Linux desktop, used in place of Windows or macOS." They go in when the owner says "ready" | 2027-01-01 | P0.2 ([docs/adr/0074](adr/0074-what-the-owner-decided-on-the-day-of-signing.md)) |
| D331 | Terminal gets a new layout in 0.0.1, and the release waits for it: a list of its sessions at the left, grouped by project, and each shell on a card of its own. The owner answered a form of beonux-terminal: "In 0.0.1, wait for it". So 2 January 2027 (D318) no longer holds | 2027-01-01 | P0.2 ([docs/adr/0074](adr/0074-what-the-owner-decided-on-the-day-of-signing.md)) |
| D332 | 0.0.1 has no date: it comes when it is ready, and the owner names the day once the last image is green. The owner, by form: "When it is ready" | 2027-01-01 | P0.2 ([docs/adr/0075](adr/0075-what-the-owner-decided-after-the-freeze-of-the-words.md)) |
| D333 | Clock says under its alarms: "Alarms ring only while you are signed in and the computer is awake." The sentence on timers after sleep goes in only once that was seen | 2027-01-01 | P0.2 ([docs/adr/0075](adr/0075-what-the-owner-decided-after-the-freeze-of-the-words.md)) |
| D334 | Sessions in Terminal can be dragged into an order and renamed in 0.0.1. Six words say how each stands: Sessions, Needs you, Working, Waiting, Done, Failed, and the same in French | 2027-01-01 | P0.2 ([docs/adr/0075](adr/0075-what-the-owner-decided-after-the-freeze-of-the-words.md)) |
| D335 | Packaging stays at 7 for beonux-shell, with a recipe for Arch alone, and for beonux-common until its crates are on crates.io. Both are accepted exceptions to the 8 of D267 | 2027-01-01 | P0.2 ([docs/adr/0075](adr/0075-what-the-owner-decided-after-the-freeze-of-the-words.md)) |
| D336 | The list of changes of System Settings no longer speaks of going back to an older version | 2027-01-01 | P0.2 ([docs/adr/0075](adr/0075-what-the-owner-decided-after-the-freeze-of-the-words.md)) |
| D337 | An open pill covers nothing of its window, and the symbols in Files have one line, both in 0.0.1. The owner: "handle covering a window's title when it's opened, and symbols of different thickness in Files MUST be fixed for 0.0.1!" This changes D258 | 2027-01-01 | P0.2 ([docs/adr/0075](adr/0075-what-the-owner-decided-after-the-freeze-of-the-words.md)) |
| D338 | 0.0.1 waits for the new Calendar, built as drawn. 0.0.1 gets the first step alone: the week, the plan for tasks, and the windows that come back, without AI and without an account. The owner, by form of beonux-a9: "Plan and windows". Without the windows since D340 | 2027-01-01 | P0.2 ([docs/adr/0075](adr/0075-what-the-owner-decided-after-the-freeze-of-the-words.md)) |
| D339 | The desktop draws QR codes with `qrc` 0.0.10 in 0.0.1. The owner answered a form of beonux-qr: "In Beonux 0.0.1" | 2027-01-01 | P0.2 ([docs/adr/0075](adr/0075-what-the-owner-decided-after-the-freeze-of-the-words.md)) |
| D340 | No app asks the window manager, Calendar neither: D97 to D104 stay without an exception. So the windows of a task do not come back in 0.0.1, and the card only tells that a task begins. Changes D338. The owner, by form of beonux-a9: "No exception" | 2027-01-01 | P0.2 ([docs/adr/0076](adr/0076-no-app-asks-the-window-manager.md)) |
| D341 | 0.0.1 waits for dotfiles 0.2.585, so 0.2.584 alone is not enough. Confirms D279. The owner on the page for the night: No to shipping 0.2.584 | 2027-01-01 | P0.2 ([docs/adr/0077](adr/0077-what-the-owner-decided-for-the-night-to-2-january.md)) |
| D342 | The store fetches its list of apps in the background after the first sign-in. The privacy text says so, in words that the owner approves first. The owner on the page for the night: No to leaving it as it is | 2027-01-01 | P0.2 ([docs/adr/0077](adr/0077-what-the-owner-decided-for-the-night-to-2-january.md)) |
| D343 | Calendar's colours and labels go into 0.0.1 only if they are proven by 04:00 on 2 January, otherwise into 0.0.2. The owner on the page for the night: Yes | 2027-01-01 | P0.2 ([docs/adr/0077](adr/0077-what-the-owner-decided-for-the-night-to-2-january.md)) |
| D344 | Terminal stops changing for 0.0.1 after the repair for a computer without free files. After that only faults are repaired. The owner on the page for the night: Yes | 2027-01-01 | P0.2 ([docs/adr/0077](adr/0077-what-the-owner-decided-for-the-night-to-2-january.md)) |
| D345 | If the real model is not shown answering without a network, the texts say "The assistant whose model stays on your computer." The owner on the page for the night: Yes | 2027-01-01 | P0.2 ([docs/adr/0077](adr/0077-what-the-owner-decided-for-the-night-to-2-january.md)) |
| D346 | Beonux gets a Text Editor of its own, in Rust: `beonux/beonux-text-editor`. 0.0.1 waits for it. The owner, by form: "0.0.1, Codex starts now" | 2027-01-01 | P0.2 ([docs/adr/0078](adr/0078-a-store-and-a-text-editor-of-our-own.md)) |
| D347 | The page Apps is sorted by what a person does. Zed, Helix, Nushell, Zellij and Atuin leave it. Apps are also offered in the launcher, when a file needs one, and on the first day. Changes D203 and D204. The owner, by form: "By what you do", "Take out all five" | 2027-01-01 | P0.2 ([docs/adr/0078](adr/0078-a-store-and-a-text-editor-of-our-own.md)) |
| D348 | Beonux gets a store of its own, `beonux/beonux-app-store`: a signed list of about 25 apps, mostly in Rust, each tried on Beonux; Flathub keeps building and hosting them. 0.0.1 waits for it. Bazaar leaves the image, and the store shows only the apps of the list. Replaces the store of D42 and ends D342 once Bazaar is gone. The owner, by form: "Our list, Flathub's files", "In 0.0.1", "Out, only our apps" | 2027-01-01 | P0.2 ([docs/adr/0078](adr/0078-a-store-and-a-text-editor-of-our-own.md)) |
| D349 | 0.0.1 waits for the Text Editor and the store, also when the day moves. No work on dotfiles 0.2.584 and 0.2.585 before Tuesday, 5 January. The owner, by form: "Wait for both", "No, wait until Tuesday" | 2027-01-01 | P0.2 ([docs/adr/0078](adr/0078-a-store-and-a-text-editor-of-our-own.md)) |
| D350 | The store is called "Apps". In 0.0.1 its list is only inside the image: no list from the internet, no key of its own. beonux-a9 builds it. Changes D348. The owner's answers to beonux-a9 | 2027-01-01 | P0.2 ([docs/adr/0078](adr/0078-a-store-and-a-text-editor-of-our-own.md)) |
| D351 | The apps, Terminal, System Settings, Recovery and Upgrade are under GPL-3.0-or-later. Their libraries without a window stay under MIT or Apache-2.0. The owner to beonux-a9 and, by form, to beonux-terminal: "All four programs" | 2027-01-02 | P0.2 ([docs/adr/0079](adr/0079-one-licence-for-the-programs-a-person-opens.md)) |
| D352 | The b menu of every Beonux app ends with "About" and its name | 2027-01-02 | P0.2 ([docs/adr/0079](adr/0079-one-licence-for-the-programs-a-person-opens.md)) |
| D353 | Apps updates the installed apps by itself once a day, and asks when an update wants more rights. Bazaar leaves only together with that. RustDesk and Signal are not on the list | 2027-01-02 | P0.2 ([docs/adr/0078](adr/0078-a-store-and-a-text-editor-of-our-own.md)) |
## 3. Snapshot

**What it does.** beonux-core builds a Linux workstation as one read-only disk image: Arch and CachyOS packages assembled by mkosi 27.1 into an EROFS `/usr` under dm-verity, booted as a unified kernel image, with two slots for updates. The desktop is our own window manager, beonux-makiniri, with beonux-shell (a fork of Dux Shell) and System Settings in Rust.

**Data model.** One release is a set of files that share a version: the usr image, its verity tree, its signature and a UKI carrying the root hash. A machine holds two such sets, one booted and one idle, plus one writable `/var`. An update writes the idle set and changes nothing else.

**Stack on 2026-12-29.** One mkosi configuration with 16 local packages, each at a pinned commit; two Rust programs here (`beonux-ctl` and `beonux-install`); 8 files of fuzz targets; Lean proofs of models and of the finished image; 440 Python tests; build scripts in shell and Python.

### What Runs and What Is Tested

| Job | Runs in the image | Tested, fuzzed or modelled | Same code? |
| --- | --- | --- | --- |
| Applying updates | `beonux-update` (Python), which calls `beonux-upgrade` (Rust) | unit tests of both; update, trial and rollback on every image | Yes |
| System status, power mode | `beonux-ctl`, in Rust | unit tests, fuzzed | Yes, since image 197 |
| Decisions on versions, rollback, trial and disks | beonux-upgrade and beonux-install call `beonux-decisions` | Anneal checks the Rust itself | Yes |
| First account | `beonux-create-account`, bash | unit tests and the sign-in test | Yes |
| Installer | `beonux-install`, in Rust | unit tests, fuzzed, a whole installation on every image | Yes |
| Health check | `beonux-upgrade health` | the rollback test | Yes; `BootHealth` in Lean has the same four facts |
| Search | `beonux-search`, Python | unit tests only | Not fuzzed (F78) |

### Drift Between the Plan and the Code

| Plan or Document Says | Code or Repository Says | Action |
| --- | --- | --- |
| The signature on `/usr` protects a start | the kernel does not hold our certificate, so `/usr` opens without the signature (F120) | P0.7 |
| One installer | beonux-calamares still installs a different system with pacstrap (F85) | P1.22 |
| Developer tools leave the image (D27) | mise, chezmoi and others are still in it (F88) | P1.24 |
| The Settings page shows plugins to add | the address it asks belongs to Dux Shell | P1.50, before the Privacy Policy |
| Steam can be installed from the launcher | nobody has seen a game run | P1.49 |

## 4. Commercial Lens

| Pillar | Answer |
| --- | --- |
| What | A Linux workstation that boots only verified code and undoes a broken update by itself. Free core: image, tools, shell. A paid tier could start at fleet update channels and enterprise key custody; nothing is built for it. |
| Why us | One owner holds the design system, the icons and the build. The moat is the finish and a boot chain anyone can check, not the package set. |
| Why now | KDE Linux already ships an image-based, Arch-derived desktop with atomic updates (Read, 2026-12-26). The update model alone no longer sets Beonux apart; a verified boot chain with proof behind it still can. |
| Why this investment | P0 decides whether the product's main claim is true. The Rust work is justified by one tested code path and fewer places to fail, not by speed. |
| Expected returns | Adoption among developers on recent AMD and Intel machines. No revenue planned in 2027. |

**Advice against scope.** Rewriting working third-party tools in Rust does not win users. The plan replaces first-party shell and Python, removes what nobody needs, and leaves the rest to P2.6, where a benchmark decides.

### The 2027 Horizon

- **Image-based desktops are now ordinary.** Beonux has to be judged on verified boot, rollback and finish.
- **Rust core tools are in mainstream distributions.** Ubuntu ships uutils as its default and kept GNU cp, mv and rm in 26.04 (search results, 2026-12-26, not opened). Beonux installs both `uutils-coreutils` and `coreutils`; `base`, `pacman`, `util-linux` and others need the GNU package, so it cannot simply be removed.

### Competitors

Adoption was not measured.

| Tool | Adoption | Best At | Where Beonux Stands |
| --- | --- | --- | --- |
| KDE Linux | not measured | Arch packages, read-only `/usr`, atomic updates with cached older images | closest rival; its site makes no Secure Boot or verified-boot claim, which is Beonux's opening |
| Fedora Atomic, Bazzite | not measured | container-built images, hardware support, NVIDIA | ahead on installation and users; Unverified, general knowledge |
| Herizon Linux | 7 GitHub stars on 2026-12-26 | an offline assistant in the terminal, search and forms; manuals in many languages | Debian packages, no image or verified `/usr`; ahead of Beonux on the assistant and on offline help |
| macOS | not measured | sealed system volume, finish | the reference for finish; Unverified, general knowledge |

**Table stakes Beonux lacks:** a release, proof on real computers, Secure Boot switched on, unlocking with the TPM. Encryption, installation, update and rollback pass in a virtual machine.

**Advantages Beonux can own:** a public test that breaks an update and shows the rollback; an SBOM that accounts for every megabyte; no listening socket, checked on every build; agents that can only see the screen after a person says yes, enforced by the window manager.

### Research Baseline

| Work | Idea | Use in Beonux | Mark |
| --- | --- | --- | --- |
| Discoverable Partitions Specification | self-describing partitions | the layout (P0.4) | Kept |
| systemd boot counting | fall back after failed boots | P0.9 | Kept |
| Anneal (Google) | checks a Lean proof against the compiler's own form of a Rust function | P1.31, the decision code only; alpha, x86-64 Linux, a subset of Rust | Added |
| Aeneas and Charon | translate safe Rust to Lean 4 | none; Anneal does this job (D35) | Cut |
| Differential testing | run model and code on the same inputs | P1.18 | Added |

## 5. Scored Audit

### Engineering Scorecard

| Category | Score | Primary Bottleneck | Key Unlock to 10 |
| --- | --- | --- | --- |
| Architecture and Features | 7/10 | a second installer; defaults copied into each home; Python and shell still ship | P1.17, P1.22, P1.27, P1.37 |
| Performance and Resources | 6/10 | a window needs 0.15 to 0.55 s against 0.1; two of four profiles are never built | P1.10, P1.24, P1.26, P1.47 |
| Security and Supply Chain | 6/10 | Secure Boot is not on; the signature on `/usr` is not enforced; Arch packages are not frozen; no release has gone through the new pipeline | P0.3, P0.7, P0.19, P0.23 |
| Verification and Reliability | 7/10 | nothing proved on a real computer | P0.11, P0.15, P1.18, P1.39 |
| Product, DX and Observability | 7/10 | no release; nobody but us has used it for a day | P1.46, P1.49, P1.53 |

#### Architecture and Features: 7 to 10

**Strong.** EROFS `/usr` under dm-verity with two slots. LUKS2 made by our own installer. One `beonux-ctl`, in Rust. Our own window manager, System Settings, Preview and Video Player. Every member arrives as a package at a pinned commit.

**Blockers.**

- F85: Calamares installs a different system.
- F104: some defaults are copied into each home once, so no update can improve them.
- F21: no unlocking with the TPM yet (P0.23).

**Plan blind spots.** Version 3 did not ask what a person misses on the first day (P1.49).

**The 10/10 bar.** 1. One implementation per job, in one Rust workspace. 2. LUKS2 with TPM2 and a recovery key. 3. Every first-party file in the image comes from a package at a pinned commit. 4. One installer. **Gate:** the virtual machine jobs (P0.11) and `check-image-origin` (P1.20), all required.

#### Performance and Resources: 6 to 10

**Strong.** Every image writes down its memory by program and the times of five starts. The default profile is the one that CI builds. The start file fell from 205.7 to 181.1 MiB. Since 2026-12-30 CI stops an image that is too large, too hungry or too slow (`budgets.toml`), and every package has its size.

**Blockers.**

- A window needs 0.12 to 0.3 s on the GEEKOM A9 against an aim of 0.1 (P1.47). The memory meets its aim: 437 MB for programs and desktop, against 500.
- F88: 462 MB of developer tools are still inside.
- F72: znver4 and x86-64-v4 have no runner that builds them.

**Measured on a real screen.** GEEKOM A9, AMD graphics, 3840 by 2160, nine starts each, 2026-12-30, middle and range. System Settings 157 ms with the graphics card (98 to 446) and 123 without (110 to 154); Video Player 153 (110 to 166) and 74 (66 to 178); Audio Player 107 (105 to 287) and 95 (90 to 115). A film of 640 by 480 takes 8 % of one core with the card and 161 % without, so the card stays on for all three. That was under niri, not makiniri. How evenly they scroll was not measured.

**Plan blind spots.** The time from a key to the picture under makiniri has never been measured (D253).

**The 10/10 bar.** 1. Every published profile is built and booted in CI. 2. Size, boot, memory, process and socket budgets fail the build. 3. Every megabyte is attributed to a package. 4. Each tuning choice has a before and after measurement. **Gate:** the budget job (P1.10), required.

#### Security and Supply Chain: 6 to 10

**Strong.** No default credentials. No listening port, checked on every image. An update needs two signatures, one of them quantum-safe. A changed `/usr` is refused. Only named programs may take a picture of the screen, and only the desktop may draw the question that an agent asks.

**Blockers.**

- F120: the kernel does not hold our certificate, so the signature on `/usr` is not enforced.
- F20: the keys and the pipeline exist since 2026-12-30, but no release has used them.
- Inputs from Arch are not frozen (P0.3).

**Plan blind spots.** Version 3 did not think of programs that look at the screen.

**The 10/10 bar.** 1. Every security decision fails closed, with a test. 2. All inputs come from a dated snapshot and hashes. 3. Images, UKI and verity are signed with keys CI cannot read. 4. Scorecard 9, or the ceiling recorded below. **Gate:** `make check`, the release preflight and an organisation settings audit (P0.19).

#### Verification and Reliability: 7 to 10

**Strong.** Ten jobs test every built image: sign-in, screens, starts, an app from the store, update, trial, rollback, tampering, installation and Secure Boot with a throwaway key. Every line of the scripts runs in a test, and each command of an image test is seen to fail. Anneal checks the decisions in the Rust that ships.

**Blockers.**

- Nothing is proved on a real computer (P1.39).
- F75: the other Lean models have no link to code.
- F79: the inputs are replayed since 2026-12-30, but the runs in CI keep none that they find.

**Plan blind spots.** Tests in a virtual computer hide what depends on a graphics card, a radio or a lid.

**The 10/10 bar.** 1. Install, sign in, update, break, roll back, all in a virtual machine on every PR and on two real computers for each release. 2. Each proof names the function it models, and a differential test compares the two. 3. Each parser of untrusted input that ships has a fuzz target and a replayed corpus. 4. Mutation testing holds a threshold. **Gate:** required checks on main.

#### Product, DX and Observability: 7 to 10

**Strong.** An installer in a window, System Settings with search, an assistant that is off until asked for, keyboard layouts everywhere, French, touch, and a window that says when the desktop stopped.

**Blockers.**

- No release, so nobody can use it yet.
- Calculator, Calendar and Clock have been used by our tests only (P1.53).
- F44: the 68 rules of the design guide have not been counted again.

**Plan blind spots.** Nobody but us has used Beonux for a day.

**The 10/10 bar.** 1. USB stick to desktop with no terminal. 2. Every `make` target works or does not exist. 3. `beonux-ctl doctor` reports what it could not check. 4. Keyboard and screen reader reach every control. **Gate:** screen tests (P1.6) and a target smoke test (P1.25).

### Repository Standard

| # | Category | Score | Evidence | Path to 10 | Gate That Holds It |
| --- | --- | --- | --- | --- | --- |
| C1 | Identity and README | 8 | one form for every member, held by `check-readme.py`; the README names the oldest Rust and its rule, and what is not proved yet | install snippets run in CI against a release | `make check` |
| C2 | Documentation | 8 | 68 decision records, those that fit the code accepted; a manual, benchmarks and a comparison whose numbers name their run; broken links and wrong headings are refused | P1.30: the manual in the image and on the web | `test_text_keys.py`, `test_canonical_files.py`, `check_links.py` |
| C3 | Build and Install UX | 8 | `make check`, `make test`, `make install` and `make uninstall` tried in an empty folder and on a second computer | P1.25, P1.17 | `test_command_files.py` |
| C4 | Releases and Pre-built Binaries | 7 | trial 53143761924 at `bea6863` is green to its last step: 18 files with their sums, notes, and a source list of 2,839 lines. Not above 7 until one image has every case green but `store` | the first release, P0.2, P0.7 | signing tests in CI |
| C5 | Packaging and Distribution | 8 | 26 packages at pinned commits, and `beonux-ctl` built, installed and removed on Debian, Ubuntu, Fedora and Arch Linux | recipes that others use, P0.3, P1.21 | the job "Packages of beonux-ctl" |
| C6 | Quality Gates in CI | 8 | the whole gate, coverage of every script line, CodeQL, Lean, fuzzing and ten tests of each image; the ten passed on image `01032f7` | P0.11, P0.15 | required on main since 2026-12-30 |
| C7 | Supply Chain and Security | 7 | licences and hashes in the SBOM, provenance, advisories asked for in CI, a list of dependencies that only gets shorter; every row of section 6 with weight High says what is true of it today. The rest is missing because the signature on `/usr` is not enforced (F120), no file locks all versions (F84), and no program checks the settings of the repositories (F70) | P0.19, P1.8, P1.23 | `dependency-baseline.txt` |
| C8 | Community and Governance | 8 | governance files, templates, CITATION.cff, KEYS.asc, a development container that CI builds | an answer to a first person from outside | `test_canonical_files.py` |
| | **Average** | **7.8** | | | |

Scored by the session beonux-a9 on 2026-12-31 at commit e1bece4, and Supply Chain again at ee4b0fa, with one line of evidence for each number. It builds none of this repository. Releases and Supply Chain are the later and lower scores of beonux-qr, of the night to 2027-01-01, which builds none of it either. It scored Releases again on the afternoon of that day.

### Repository Standard of Every Member

The same eight categories, scored by beonux-qr in the night to 2027-01-01. It is stricter than the scores of the day before, which were 8 or more everywhere but in one place. The owner's condition for 0.0.1 is 8 or more in each. What is below it is named after the table.

| Repository | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | Average | Scored By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `beonux-wallpapers` | 8 | 8 | 8 | 7 | 8 | 8 | 7 | 8 | 7.8 | beonux-qr |
| `beonux-inventory` | 8 | 8 | 8 | 7 | 8 | 7 | 7 | 8 | 7.6 | beonux-qr |
| `.github` | 8 | 8 | 8 | 7 | n/a | 8 | 7 | 8 | 7.7 | beonux-qr |
| `beonux-press` | 8 | 8 | 8 | 7 | n/a | 8 | 7 | 8 | 7.7 | beonux-qr |
| `beonux-wiki` | 8 | 8 | 8 | 7 | n/a | 8 | 7 | 8 | 7.7 | beonux-qr |
| `beonux.github.io` | 8 | 8 | 8 | 7 | n/a | 8 | 7 | 8 | 7.7 | beonux-qr |
| `beonux-decisions` | 8 | 8 | 8 | 7 | 8 | 8 | 7 | 8 | 7.8 | beonux-qr |
| `beonux-makiniri` | 8 | 8 | 8 | 7 | 8 | 8 | 7 | 8 | 7.8 | beonux-qr |
| `beonux-typography` | 8 | 8 | 8 | 7 | n/a | 8 | 7 | 8 | 7.7 | beonux-qr |
| `beonux-ai` | 8 | 8 | 8 | 7 | 8 | 8 | 7 | 8 | 7.8 | beonux-qr |
| `beonux-common` | 8 | 8 | 8 | 7 | 7 | 8 | 7 | 8 | 7.6 | beonux-qr |
| `beonux-core` | 8 | 8 | 8 | 7 | 8 | 8 | 7 | 8 | 7.8 | beonux-qr |
| `beonux-settings` | 8 | 8 | 8 | 7 | 8 | 8 | 7 | 8 | 7.8 | beonux-qr |
| `beonux-calculator` | 8 | 8 | 8 | 7 | 8 | 8 | 7 | 8 | 7.8 | beonux-qr |
| `beonux-calendar` | 8 | 8 | 8 | 7 | 8 | 8 | 7 | 8 | 7.8 | beonux-qr |
| `beonux-clock` | 8 | 8 | 8 | 7 | 8 | 8 | 7 | 8 | 7.8 | beonux-qr |
| `beonux-fonts` | 8 | 8 | 8 | 7 | 8 | 8 | 7 | 8 | 7.8 | beonux-qr |
| `beonux-mac` | 8 | 8 | 7 | 6 | 5 | 7 | 7 | 8 | 7.0 | beonux-qr |
| `beonux-passkey` | 8 | 8 | 8 | 7 | 8 | 8 | 7 | 8 | 7.8 | beonux-qr |
| `beonux-plymouth` | 8 | 8 | 8 | 7 | 8 | 8 | 7 | 8 | 7.8 | beonux-qr |
| `beonux-preview` | 8 | 8 | 8 | 7 | 8 | 8 | 7 | 8 | 7.8 | beonux-qr |
| `beonux-qr` | 8 | 9 | 9 | 8 | 5 | 8 | 8 | 8 | 7.9 | itself, not yet judged by another session |
| `beonux-recovery` | 8 | 8 | 8 | 7 | 8 | 8 | 7 | 8 | 7.8 | beonux-qr |
| `beonux-shell` | 8 | 8 | 8 | 7 | 7 | 8 | 7 | 8 | 7.6 | beonux-qr |
| `beonux-upgrade` | 8 | 8 | 8 | 7 | 8 | 8 | 7 | 8 | 7.8 | beonux-qr |
| `beonux-i18n` | 8 | 8 | 8 | 7 | 8 | 8 | 7 | 8 | 7.8 | beonux-qr |
| `beonux-icons` | 8 | 8 | 8 | 7 | 8 | 8 | 7 | 8 | 7.8 | beonux-qr |
| `beonux-music` | 8 | 8 | 8 | 7 | 8 | 8 | 7 | 8 | 7.8 | beonux-qr |
| `beonux-terminal` | 8 | 8 | 8 | 7 | 8 | 8 | 7 | 8 | 7.8 | beonux-qr |
| `beonux-video` | 8 | 8 | 8 | 7 | 8 | 8 | 7 | 8 | 7.8 | beonux-qr |

What is below 8, and what lifts it: C4 and C7 everywhere need the release branch on main and a trial release that is green to its last step. C5 of common and shell waits for two answers of the owner. C6 of the inventory needs its first main branch, whose checks GitHub can then ask for. beonux-mac is not a part of 0.0.1.

### What Each Score Needs for 9

The owner asked on 2026-12-30 for 9 or more everywhere. This is what stands between each score and a 9, and who can do it.

| Category | Now | What a 9 Needs | Who |
| --- | --- | --- | --- |
| Architecture and Features | 7 | defaults that updates can change (P1.27); the recovery tool and the rest of Python in Rust (P1.17); beonux-calamares archived | the sessions; the owner archives |
| Performance and Resources | 6 | a window in 0.1 s (P1.47); under 500 MB is met in a virtual computer; both measured on a real computer; developer tools out (P1.24) | the sessions; the owner's computers |
| Security and Supply Chain | 6 | Secure Boot on with the owner's key (P0.7); Arch packages frozen (P0.3); one release signed | the owner's key and yes; the sessions |
| Verification and Reliability | 7 | the image tests on two real computers (P1.39); checks required on `main` (P0.15) | the owner |
| Product, DX and Observability | 7 | a release, a day of use by a stranger, P1.53 and P1.54 | the owner; the sessions |
| C1 Identity and README | 6 | the install lines run in CI, which needs a release to install | after the release |
| C2 Documentation | 7 | the manual in the image, in English and French (P1.30) | the sessions |
| C3 Build and Install UX | 7 | the build scripts under the ceiling, a devcontainer (P1.25) | the owner's yes to a base image |
| C4 Releases and Pre-built Binaries | 5 | one whole release (P0.2) | the owner |
| C5 Packaging and Distribution | 4 | frozen inputs, one lock file, two builds with the same result (P0.3, P1.21) | the sessions |
| C6 Quality Gates in CI | 6 | an image with ten green tests; checks required on `main` (P0.15) | the owner's script |
| C7 Supply Chain and Security | 5 | a licence in every file (P1.8), advisories in CI; `main` filled and protected, so that Scorecard sees it; a second reviewer lifts the rest | the owner |
| C8 Community and Governance | 6 | a check of the prose; the devcontainer (P1.25) | the owner's yes to a base image |

### Score History

| Date | Engineering | Repository | Change and Reason |
| --- | --- | --- | --- |
| 2026-12-31 (evening) | 6.6, not scored again | 8.0 | the same session scored again: pages of the manual, a rehearsed release, packages for four other systems, required checks, and rows of section 6 that say what is true |
| 2026-12-31 | 6.6, not scored again | 5.8 | the eight categories were scored by a session that does not build this repository, with evidence for each |
| 2026-12-30 (day) | 6.6 | 7.0 | limits stop the build; a record for each decision; release pipeline with provenance and rehearsed signing; hashes in the SBOM; fuzz inputs replayed; badge entries for 25 repositories; the players and the page Apps |
| 2026-12-30 | 6.2 | 6.0 | encrypted installation, trial and rollback on every image; one `beonux-ctl` in Rust; our own window manager; memory and starts measured on each image; still no release and no real computer |
| 2026-12-26 (evening) | 4.4 | 5.2 | the built image signs in, updates, rolls back and refuses a changed `/usr` in CI run 52018691105 |
| 2026-12-26 | 4.2 | 5.1 | critical credential findings fixed, CI green, two-slot layout; Rust, Lean and fuzzing found not to cover shipped code |
| 2026-12-19 | 2.2 | 2.2 | first audit of code |
| 2026-12-18 | 1.5 | 0.0 | plan 1, inferred from designs |

### Ceilings Code Cannot Lift

| Item | Today | Ceiling Now | What Lifts It |
| --- | --- | --- | --- |
| Scorecard Code-Review | 0 | 0 with one maintainer | a second maintainer who approves pull requests |
| Scorecard Maintained | 0 | 0 until the repository is 90 days old | time |
| Scorecard CII-Best-Practices | 0 on the last run | passing needs a release | the first release; the entries are filled in since 2026-12-30 |
| Scorecard Branch-Protection | 0 | partial with one maintainer | P0.15, then required approvals |
| znver4 image | never built in CI | n/a on hosted runners | a self-hosted Zen 4 or Zen 5 machine |
| Real computers | none | n/a | the GEEKOM A9 and the MacBook Air (P1.39), then certified machines (P1.11) |

A literal 10 in Security and in C7 therefore needs a second maintainer. No code change replaces that.

## 6. Findings

Every finding keeps its ID. "State" is the state on 2026-12-29, when all older findings were checked against the code again; the evidence then says "Checked 2026-12-29". F347 onwards are new in version 4.

| ID | Severity | Category | Finding | Evidence | Provenance | State | Fixed By |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F1 | Critical | Security and Supply Chain | No recovery-key handling at install; a TPM fault with a lost key means total data loss | plan 1 review of the early plan. Checked 2026-12-29: scripts/test-vm.py case_install opens the disk with the recovery key; install test passed in run 52608286875 | Read | Done | P0.6 |
| F2 | Critical | Security and Supply Chain | Sealing to raw PCR 11 breaks unlock after every UKI update | plan 1. Checked 2026-12-29: No PCR sealing: cli/beonux-install/src/plan.rs:202 makes a passphrase and a recovery key instead | Inferred | Dropped | P0.23 |
| F3 | Medium | Architecture and Features | 6 GiB slots and a 2 GiB ESP waste about 5 GiB | plan 1; still in the repo plan, lines 28 to 33 | Read | Done | P0.4 |
| F4 | High | Verification and Reliability | Blessing on graphical.target passes when the greeter or shell crashes | reproduced 2026-12-26 in a container with systemd 262: the old service approved a login screen that crashed at once; `beonux-upgrade health` refuses it. Checked 2026-12-29: beonux-upgrade health refuses a crashed login screen; rollback passed in run 52608286875. A desktop that keeps stopping is told in a window (image 200, run 52634606348) | Verified | Done | P0.9 |
| F5 | Low | Security and Supply Chain | `security=apparmor` is ignored when `lsm=` is set | plan 1. Checked 2026-12-29: mkosi.conf KernelCommandLine sets lsm= with apparmor and has no security= | Inferred | Done | P0.5 |
| F6 | Medium | Architecture and Features | An EROFS root with an /etc overlay complicates factory reset | plan 1. Checked 2026-12-29: No /etc overlay any more: / is a writable Btrfs root, mkosi.repart/40-root-rw.conf | Inferred | Dropped | P0.4 |
| F7 | Medium | Architecture and Features | systemd 262 renamed the sysupdate units | plan 1. Checked 2026-12-29: mkosi.postinst enables systemd-sysupdate-update.timer; update test passed in run 52608286875 | Read | Done | P0.8 |
| F8 | Medium | Performance and Resources | Full-image updates are about 1.6 GiB each | CI run 50424216566: znver4 with NVIDIA 1.6 GB. Checked 2026-12-29: 30-root.transfer still fetches the whole /usr image. Left: Make updates that load only what changed | Verified | Open | P2.1 |
| F9 | Medium | Product, DX and Observability | Ceramic hues collided (Settings and Hardware, yazi and Updates, Apps and Power) | beonux-icons `tests/test_icons.py` now fails any two tiles closer than its threshold; see F60. Checked 2026-12-29: beonux-icons tests/test_icons.py fails tiles with close colours. Left: The test leaves out terminal, settings and hardware | Verified | Partial | P1.3 |
| F10 | Medium | Product, DX and Observability | App glyphs were outline-only and blurred below 24 px | beonux-icons glazed glyphs and 65 hand-tuned small sizes. Checked 2026-12-29: beonux-icons tests/test_fit.py:63 checks sharp strokes; the image has icon folders for 16, 24 and 32 | Verified | Done | P1.3 |
| F11 | Medium | Security and Supply Chain | No licence chosen for original assets | beonux-icons chose all rights reserved; the image and shell did not. Checked 2026-12-29: Shell, icons and wallpapers carry a licence. Left: REUSE.toml in core does not cover the art that core still holds | Verified | Partial | P1.8 |
| F12 | High | Product, DX and Observability | Control-centre tiles were div elements, not accessible; Power Mode binary | plan 1, showcase source; the shell still uses stock DMS tiles. Checked 2026-12-29: Tiles show their names now; `CcTile.qml:149` takes the keyboard whenever the tile works, with Space and Return, and says to a screen reader what it is; CcTileSlot.qml:110, named here before, is only for editing. On image 208 Tab moves a clear ring from tile to tile, past Bluetooth, which that computer does not have, and Space opens the screenshot tool under the ring; the pictures were looked at. Power mode lists every profile that the computer offers (`BatteryTile.qml`); a virtual computer offers none, so that was read and not seen | Read | Done | P1.4 |
| F13 | Medium | Product, DX and Observability | Off-state tiles at 8% white fail 3:1 | measured in the pictures of the control centre on image 206: the sign and the words of a tile that is off have 15.6 to 1 in dark and 14.6 to 1 in light; what tells it from a tile that is on is a full colour, not a tint | Verified | Done | P1.4 |
| F14 | Low | Product, DX and Observability | The showcase swapped icon paths in Mono mode | wrong premise now: the showcase was replaced by beonux-icons' generated themes | Verified | Dropped | P1.3 |
| F15 | Low | Product, DX and Observability | A mock-up showed kernel 6.18.2 | plan 1. Checked 2026-12-29: not checked: the mock-up is not in the repositories; only the plan names 6.18.2. Left: Correct the kernel number in the mock-up, or drop the finding | Read | Open | P0.5 |
| F16 | Critical | Security and Supply Chain | The image sets root's password to `beonux` | `mkosi.conf:31` `RootPassword=beonux` at `e7f6b86`; also on main | Verified | Done | P0.13 |
| F17 | Critical | Security and Supply Chain | Every image has user `beonux` with password `beonux` in wheel, and wheel may run anything | `mkosi.postinst:35-50`; `etc/sudoers.d/10-wheel` | Verified | Done | P0.13 |
| F18 | Critical | Security and Supply Chain | greetd's default session starts niri as `beonux` with no sign-in | `mkosi.extra/etc/greetd/config.toml`: `command = "niri-session"`, `user = "beonux"` | Verified | Done | P0.13 |
| F19 | Critical | Security and Supply Chain | First login and every update apply the owner's dotfiles with `chezmoi init --apply --force` and run `mise trust --all`, for every user | `usr/libexec/beonux-first-login:51`; `usr/libexec/beonux-sync-dotfiles:84,114`; `usr/bin/beonux-ctl:38` | Verified | Done | P0.14 |
| F20 | High | Security and Supply Chain | No signing: `Sign=no`, a new key per CI job, no verity signature partition | `mkosi.conf:180-182`; `build-release.yml:76`. Checked 2026-12-29: The image has signature partitions for /usr. Left: Release by tag, and the Secure Boot test, which is still being written. 2026-12-30: the owner made the keys, `release.yml` drafts a release from a signed tag, GitHub attests what made each file, and `sign-release.sh` signs on the owner's computer. 2026-12-31: a trial release of `0b0cc9f` ran to its last step, the draft (run 52989157497). Left: No release has gone through it | Read | Partial | P0.7 |
| F21 | High | Architecture and Features | No LUKS2 or TPM2 although README, ADR D3 and the installer claim it | `usr/lib/repart.d/40-var-luks.conf:4-7`. Checked 2026-12-29: beonux-install makes a LUKS2 disk; install test passed in run 52608286875. Left: Unlock with the TPM chip (P0.23), and a test on a real computer | Read | Partial | P0.6 |
| F22 | High | Architecture and Features | Updates cannot work: transfers fetch `root` images, the build makes `usr`; no second slot; no releases | `usr/lib/sysupdate.d/30-root.transfer:7,12`; CI artifact names `*.usr.raw.zst`. Checked 2026-12-29: Transfers fetch usr into two slots; update and rollback passed in run 52608286875. Left: No release is published, so a real computer has nothing to fetch | Verified | Partial | P0.8 |
| F23 | High | Product, DX and Observability | The installer's filter never matches the `./`-prefixed lines of SHA256SUMS | `beonux-install:51`; `build-release.yml:86`; reproduced with awk; the shell installer is gone, and ours reads no list of images | Verified | Done | P1.5 |
| F24 | High | Security and Supply Chain | REUSE.toml labels everything the owner's MIT, including all-rights-reserved icons and upstream DMS code shipped without its notice | `REUSE.toml:3-11`. Checked 2026-12-29: REUSE.toml:6-23 names only our own files; LICENSE-DMS is in mkosi.extra/usr/share/licenses/beonux-shell | Verified | Done | P1.8 |
| F25 | High | Architecture and Features | The image repository carries a copy of the beonux-icons themes and its own 895-line icon generator | `scripts/generate-icons.py`; `diff -rq` against beonux-icons: 2 lines. Checked 2026-12-29: The icon themes come from the beonux-icons package. Left: scripts/generate-icons.py, about 900 lines, is still in core. 2026-12-31: the generator is gone, with its test and its benchmark, and a test keeps it so | Verified | Done | P1.12 |
| F26 | High | Architecture and Features | The image repository holds the shell, wallpapers, Plymouth theme, fonts and tokens that WB p8 places in other repositories | `usr/share/beonux/shell/`, `scripts/generate-wallpapers.py`, `usr/share/beonux/theme/tokens.json`. Checked 2026-12-29: Shell, fonts and start picture come from packages. 2026-12-31: the theme and its settings are used by the image itself. Left: `generate-wallpapers.py` and two pictures of the desktop are still in core | Read | Partial | P1.13 |
| F27 | High | Verification and Reliability | CI red: all 7 runs on main and every run on PR #1; PR #1 says "green CI" | `gh run list -R sebastienrousseau/beonux`, 2026-12-19 | Verified | Done | P0.15 |
| F28 | High | Security and Supply Chain | The dux-greeter PKGBUILD builds `#branch=main` with `sha256sums=('SKIP')` and hides its first build error | `packages/dux-greeter/PKGBUILD:14-15,28` | Read | Done | P0.3 |
| F29 | High | Security and Supply Chain | `security@beonux.org` cannot receive mail: the domain publishes a null MX | `dig +short MX beonux.org` = `0 .`; Beonux and beonux-shell SECURITY.md | Verified | Done | P0.16 |
| F30 | High | Verification and Reliability | Beonux main has no ruleset or branch protection | `gh api repos/sebastienrousseau/beonux/rulesets` = `[]`. Checked 2026-12-29: gh api: beonux-core main has no protection and no ruleset. 2026-12-31: `gh api repos/beonux/beonux-core/rulesets` names `main`, active; the owner turned it on | Verified | Done | P0.15 |
| F31 | High | Security and Supply Chain | The image ships pacman front ends and an update notifier on a read-only `/usr` | `mkosi.conf:120-121`; `mkosi.postinst:30-33`. Checked 2026-12-29: mkosi.postinst step 7b removes the update notifier. Left: cachy-update, pacman-contrib and mirror lists are still in the image (log of run 52608286875). 2026-12-31: neither is among the 663 packages of image 96bdd56; only the list of mirrors that pacman needs is left | Read | Done | P0.12 |
| F32 | Medium | Architecture and Features | Partition sizes disagree across repart (ESP 512 MiB), ADR D2, the repo plan and WB p99 | `mkosi.repart/00-esp.conf:6-7` | Read | Done | P0.4 |
| F33 | Medium | Architecture and Features | NVIDIA is baked into an image profile, not a sysext | `mkosi.profiles/nvidia/mkosi.conf`. Checked 2026-12-29: mkosi.profiles/nvidia/mkosi.conf still builds the driver into an image. Left: Make NVIDIA an add-on (sysext) | Read | Open | P1.9 |
| F34 | Medium | Verification and Reliability | The health check tests greetd and failed units only, not the shell | `beonux-health.service:10-11`. Checked 2026-12-29: beonux-upgrade health watches greetd for 10 seconds and looks for failed units. Left: The check of a crashing desktop has not yet passed on an image, as in F4 | Read | Partial | P0.9 |
| F35 | Medium | Verification and Reliability | a trailing `or true` on enable and locale commands hides failures in the postinst | `mkosi.postinst:53-79`. Checked 2026-12-29: Enabling a service now fails loudly in mkosi.postinst. Since then no step of the build hides a failure, and `test_no_step_of_the_image_build_hides_its_failure` holds it | Read | Done | P0.11 |
| F36 | Medium | Product, DX and Observability | The local build injects Rust beonux-ctl, dotfiles and host pacman databases that CI does not | `scripts/build-local.sh:23-51`. Checked 2026-12-29: beonux-ctl is a package now, a0875d2. Left: scripts/build-local.sh still copies the pacman databases of the host. 2027-01-01: it does not copy them any more, and both builds take the date and the numbers of the disk from `scripts/build-date.sh` | Read | Done | P0.3 |
| F37 | Medium | Architecture and Features | The image ships a bash beonux-ctl; the Rust crate is never built by CI or mkosi | `usr/bin/beonux-ctl:2`. Checked 2026-12-29: a0875d2: one beonux-ctl in Rust, packages/beonux-ctl, built by ci.yml | Verified | Done | P0.20 |
| F38 | Medium | Product, DX and Observability | The repo plan is not on the template and fails the checker | `check_plan.py docs/IMPLEMENTATION-PLAN.md`: 7 errors | Verified | Done | P0.17 |
| F39 | Medium | Product, DX and Observability | "Beonux" is capitalised in os-release, Plymouth, desktop entries and 11 shell strings; the guide says always lower case and never "OS" | `mkosi.postinst:84-85`; beonux-shell strings; guide p143. Checked 2026-12-29: Decision D28 says Beonux with a capital; scripts/check-name.py checks it in make check | Verified | Done | P1.14 |
| F40 | Medium | Product, DX and Observability | The Plymouth theme is a script whose progress callback does nothing; no logo or BGRT | `beonux.plymouth:4`; WB p24. Checked 2026-12-29: The start picture comes from beonux-plymouth; the passphrase question is tested. Left: A recording that shows a start without a flash | Read | Partial | P1.7 |
| F41 | Medium | Product, DX and Observability | niri input and shortcuts differ from WB p16 and p17 (layout us, Mod+D launcher, Mod+Q close) | `niri/config.kdl`. Checked 2026-12-29: niri was replaced by beonux-makiniri; the keys are the owner's choice (D115), config.kdl sets no layout | Read | Dropped | P0.10 |
| F42 | Medium | Product, DX and Observability | GTK and kitty values differ from the guide (window background, palette, 11.5 pt font) | `~/.config/gtk-4.0` seed; kitty.conf; guide p120. Checked 2026-12-29: kitty.conf:10 and 90_beonux.gschema.override:5 use 9.75 pt, as tokens.json does; the guide says 11.5. Left: Settle guide or tokens. Not checked: window background and palette. 2027-01-01: the edges have the colour of the tokens; page 120 of the guide is out of date | Read | Partial | P1.2 |
| F43 | High | Product, DX and Observability | beonux-shell: Porcelain never loads; the theme file has no light or dark keys, so light mode shows Dusk colours | beonux-shell `dms/settings.json:5`; `theme/dms-theme.json` keys. Checked 2026-12-29: quickshell/Common/Beonux.js palette() has a light side; settings-light.png of run 52608286875 shows it | Verified | Done | P1.1 |
| F44 | High | Product, DX and Observability | beonux-shell is not restyled: no glass, tokens, motion or type scale; 42 of 68 guide rules fail | beonux-shell audit at `76fda87`. Checked 2026-12-29: Our fonts, sizes, colours and glass are applied (scripts/build.py golden_sizes, Beonux.js). Left: Check the 68 rules of the guide again | Read | Partial | P1.1 |
| F45 | High | Architecture and Features | beonux-shell breaks WB p8's fork rule: no upstream history, upstream's 104 tests removed, older than upstream v2.2.1 | `7ab7e7c` imports 1,855 files in one commit. Checked 2026-12-29: upstream.lock names the source commit and 211 upstream test files are back. Left: No shared git history with Dux Shell | Verified | Partial | P1.13 |
| F46 | High | Security and Supply Chain | beonux-shell ships MIT code without the upstream notice (Avenge Media LLC) | beonux-shell LICENSE; upstream LICENSE. Checked 2026-12-29: beonux-shell/LICENSE:3 names Avenge Media LLC | Verified | Done | P1.8 |
| F47 | High | Verification and Reliability | beonux-shell has no CI, no branch protection, and its release branch has no pull request | `gh api repos/sebastienrousseau/beonux-shell/rulesets` = `[]`; no workflows. Checked 2026-12-29: CI exists and pull request 8 is open. 2026-12-31: main has an active ruleset, and every check of the night branch is green. Left: The Shell job on main failed last on 28 December; main gets the repaired code with the release | Verified | Partial | P1.15 |
| F48 | Medium | Product, DX and Observability | beonux-shell sets every corner radius to 14, so the bar is not a pill | `dms/settings.json:11-12`. Checked 2026-12-29: dms/settings.json:14 and :65: radius 13, parts of the bar are pills (desktop picture). Left: The bar itself has a radius of 13; settle whether that is meant | Read | Partial | P1.1 |
| F49 | Medium | Product, DX and Observability | Status colours are the same in both appearances and reach 1.74 to 2.40:1 on Porcelain cards | beonux-shell `theme/tokens.json`; guide p212. Checked 2026-12-29: tokens.json fixed_semantics has a dark and a light colour each; Beonux.js:28-29 uses them | Verified | Done | P1.4 |
| F50 | Medium | Product, DX and Observability | Shell durations of 450 to 1,500 ms break the 300 ms settle rule | beonux-shell `shell/Common/Anims.qml`; guide p40. Checked 2026-12-29: Anims.qml:11-12 has 450 and 600 ms; Theme.qml:1116 has 650 ms. 2027-01-01: every movement of the shell ends within 300 ms, held by a test. Left: to be seen on an image | Verified | Partial | P1.1 |
| F51 | Medium | Architecture and Features | `updates.beonux.org` does not resolve, though the shell and ADR D10 use it | 2026-12-30: beonux-shell `48549cc3` names it nowhere and asks nobody for pictures of plugins; the list of decisions says where updates come from (D12) | Verified | Done | P0.8 |
| F52 | High | Product, DX and Observability | beonux-builder advertises a build system that is empty files and conflicts with WB p99 | `builder.sh`, `Makefile`, `scripts/*.sh` are 0 bytes. Checked 2026-12-29: gh api: sebastienrousseau/beonux-builder is still public and not archived. Left: Owner: archive or delete the repository | Verified | Open | P0.18 |
| F53 | Medium | Product, DX and Observability | beonux-builder issue #1 is open, against the zero-open-issues rule | `gh issue list -R sebastienrousseau/beonux-builder`. Checked 2026-12-29: gh: beonux-builder issue 1 is still open. Left: Owner: close it when the repository is archived | Verified | Open | P0.18 |
| F54 | Medium | Security and Supply Chain | beonux-builder shows GPL-3 badges while LICENSE says MIT OR Apache-2.0 | README badges; LICENSE. Checked 2026-12-29: README of beonux-builder, lines 5 and 60, still shows GPL3 badges. Left: Owner: archive the repository, or correct the badges | Verified | Open | P0.18 |
| F55 | Low | Security and Supply Chain | beonux-icons OpenSSF Scorecard is 7.3, below the 9 the standard asks | api.securityscorecards.dev at `96cc264`. Checked 2026-12-29: OpenSSF Scorecard of beonux-icons is 7.2 (28 December). Left: Reach 9; part of it needs a second reviewer | Verified | Open | P1.16 |
| F56 | Medium | Product, DX and Observability | beonux-icons has no package (AUR), no line coverage gate, no REUSE lint, no devcontainer | repository tree at `96cc264`. Checked 2026-12-29: reuse lint passes; line coverage is in ci.yml:79 of beonux-icons. Left: A package for others (AUR) and a dev container | Verified | Partial | P1.16 |
| F57 | Medium | Product, DX and Observability | beonux-icons status colour classes disagree with the appendix: battery 10% is warning (guide: error), security-low warning (error), security-medium none (warning), camera, microphone and recording all critical | `beonux_icons/catalog/status.py:38,198-199,242-244`; guide line 2754 and appendix. Checked 2026-12-29: beonux-icons status.py:39, 199 and 242-244 are unchanged. Left: Give battery and other states the colours of the guide. 2027-01-01: battery 10% and security-low red, security-medium amber, camera green, microphone amber, recording red | Verified | Done | P1.3 |
| F58 | Medium | Verification and Reliability | beonux-icons ships identical drawings under two names (8 groups in `symbolic/` by my count; the audit counted 39 across sizes), breaking the build rule; the test keys on catalogue fields, not file bytes | sha256 over `themes/beonux/symbolic`; `test_no_drawing_is_shipped_twice`. Checked 2026-12-29: Comparing the files finds 8 groups of identical symbols in beonux-icons. Left: Draw them apart, or make them aliases | Verified | Open | P1.3 |
| F59 | Medium | Product, DX and Observability | beonux-icons drawings and hues differ from the appendix: folder-projects, folder-remote, four category glyphs, two category hues, emblem-shared and emblem-synchronizing, document family hues | `catalog/apps.py:153,164`; `glyphs/places.py:39-41,68`; `catalog/status.py:352-353`. Checked 2026-12-29: status.py:352-353 and glyphs/places.py: the remote folder is still a cloud. Left: Draw them as the guide says, or change the guide | Read | Open | P1.3 |
| F60 | Low | Verification and Reliability | beonux-icons codes the 30-degree hue rule as 18 OKLCH degrees; the guide's own hexes miss 30 | `tests/test_icons.py:62-69`. Checked 2026-12-29: tests/test_icons.py still uses a threshold of 18. Left: Settle the rule for colour distance | Read | Open | P1.3 |
| F61 | Low | Product, DX and Observability | beonux-icons invents status names without the `beonux-` prefix (camera-in-use, update-available and about eleven more) | `catalog/status.py:241-256`. Checked 2026-12-29: status.py:242-248 still uses names without beonux-. Left: Add the prefix | Read | Open | P1.3 |
| F62 | Medium | Architecture and Features | beonux-icons: network-wireless and bluetooth have no device drawing; Tinted does not follow the accent preset; no blue preset theme | audit rows I-41, I-48, I-109. Checked 2026-12-29: build.py:50 leaves blue out; Wi-Fi has no device drawing. Left: Draw Wi-Fi and Bluetooth devices and add blue to Tinted | Read | Open | P1.3 |
| F63 | Low | Product, DX and Observability | beonux-icons demo: launcher opens from 96% (guide 98%), stale gate text, 16 px Symbols drawn from 24 px masters, type sizes outside the scale | `tools/panels.py:49-55`; `tools/apps.py:39-48`. Checked 2026-12-29: tools/panels.py still opens from 0.96; tools/apps.py has the old gate text. Left: Correct the demo | Read | Open | P1.3 |
| F64 | High | Architecture and Features | The image ships a bash `beonux-ctl`; the tested Rust one is packaged by no recipe. Rust `update`, `check-update` and `dotfiles` only print "ready", and `power-mode` prints a mode without setting it, all with exit status 0 | ran the Rust binary, 2026-12-26; `mkosi.extra/usr/bin/beonux-ctl`. Checked 2026-12-29: a0875d2: the image has one beonux-ctl, in Rust | Verified | Done | P0.20 |
| F65 | High | Security and Supply Chain | Rust `doctor` reports `listening_sockets: 0` when `ss` cannot run; the bash version and beonux-upgrade fail closed | `env PATH=/nonexistent beonux-ctl doctor --json`. Checked 2026-12-29: cli/beonux-ctl/src/cli.rs Doctor: unknown is null and the command ends with 1 | Verified | Done | P0.20 |
| F66 | High | Security and Supply Chain | A malformed `ai-policy.json` is ignored and defaults apply, including `allow_file_read: true`. With a policy that said false plus a trailing comma, `beonux-search` still indexed and returned a private file | reproduced 2026-12-26; since 2026-12-27 a file that cannot be read keeps all files closed, with a test in both repositories, not in an image yet. Checked 2026-12-29: beonux-search load_policy refuses a broken file; tests/test_ai_search.py:250 | Verified | Done | P0.21 |
| F67 | High | Security and Supply Chain | `offline_only` is never read, and `local_endpoint` may be any URL, so a policy file can send prompts and file content off the machine | `beonux-assist:49,53,103,124`, now in beonux-ai; since beonux-ai bffa0745d no address is read from a file, with a test. Checked 2026-12-29: beonux-ai tests/test_assist.py:298 holds the policy; the pin in core includes the fix | Read | Done | P0.21 |
| F68 | Medium | Security and Supply Chain | The search index keeps up to 4,096 bytes of each text file, in a database created with mode 0644 under the usual umask | `beonux-search`; `ls -l search.db`; the index is 0600 since 2026-12-27, and since 2026-12-28 the text of files named like a password, and of links, is not kept, with a test. Checked 2026-12-29: The file is private, password files are left out, and it is off until allowed. Left: It still keeps the first 4096 characters of text files (D25) | Verified | Partial | P0.21 |
| F69 | High | Security and Supply Chain | claude-squad is in the image from an unpinned source with `SKIP`, under a "Pinned-source" comment | `packages/claude-squad/PKGBUILD` and `mkosi.conf:191` at `546cce3`; removed, and `tests/test_package_sources.py` now rejects a source without a commit | Verified | Done | P0.3 |
| F70 | High | Security and Supply Chain | Dependabot alerts and secret scanning were off on 10 of 13 repositories (only beonux-iso since 2026-12-26); 12 have no ruleset | `gh api repos/beonux/<repo>`. Checked 2026-12-29: gh api: secret scanning and push protection are on in all 25 repositories. 2026-12-31: 24 of 30 public repositories have an active ruleset, no alert of Dependabot or secret scanning is open. Left: calculator, calendar, clock, terminal, inventory and `.github` have none; no script checks these settings | Verified | Partial | P0.19 |
| F71 | High | Security and Supply Chain | Private vulnerability reporting is off on beonux-core and beonux-iso, though their SECURITY.md sends reporters there | `gh api .../private-vulnerability-reporting`; on for all 15 repositories since 2026-12-26; some SECURITY.md files still name a mailbox. Checked 2026-12-29: gh api: private reporting is on in all 25 repositories; no SECURITY.md names a mailbox | Verified | Done | P0.16 |
| F72 | High | Performance and Resources | The default profile is znver4, which no CI run has built; 0 runners are registered | `gh run list`; runners API. Checked 2026-12-29: the default is x86-64-v3 now, the profile that CI builds. 2026-12-31: still 0 runners of our own. Left: A runner that can build znver4 and x86-64-v4; 0.0.1 has neither | Verified | Partial | P0.22 |
| F73 | High | Verification and Reliability | The boot test ends at the account prompt, read by OCR; no sign-in, shell, update or rollback is tested | `build-release.yml`; fixed, seen in CI run 52018691105 | Read | Done | P0.11 |
| F74 | Medium | Verification and Reliability | Lean `BootHealth.isHealthy` requires the shell; the real unit checks greetd and failed units only | The model has the four facts of `has_passed_trial` in beonux-decisions now, in Lean here and in beonux-upgrade (`c5611d2`, proved by its CI) and in `cli/beonux-ctl`, with a theorem for each fact that is missing | Read | Done | P1.18 |
| F75 | High | Verification and Reliability | No extraction or differential test links any Lean model to the Rust or shell code, except the font proof. Version ordering proves reflexivity and examples, not antisymmetry or transitivity | `proofs/BeonuxProofs/`. Checked 2026-12-29: beonux-decisions: Anneal checks seven decisions in CI (ci.yml:29); beonux-upgrade and installer use them. Left: The other Lean models have no link to code | Read | Partial | P1.18 |
| F76 | High | Verification and Reliability | THREAT_MODEL.md cites five theorems this repository does not contain | `grep` in `proofs`: 0 of 5 here, all five in 10 siblings. Checked 2026-12-29: `docs/THREAT_MODEL.md` names theorems of this repository, and `test_the_threat_model_names_proofs_that_exist` holds it | Verified | Done | P1.18 |
| F77 | Medium | Architecture and Features | 10 siblings, including the wiki, website and press kit, carry Lean files of equal length (Security 125, Version 49, I18n 37 lines) | `wc -l` across the family. Checked 2026-12-29: The same five theorems are copied in 10 repositories, also in wiki and press. Left: Remove the copies, or prove something of their own | Verified | Open | P1.18 |
| F78 | High | Verification and Reliability | All 7 fuzz targets exercise the unshipped Rust crate; the installer, account, update and policy parsers that ship have none | `fuzz/fuzz_targets`, `.clusterfuzzlite`. Checked 2026-12-29: Installer, ctl, upgrade and AI rules have fuzz targets. 2026-12-31: four targets for parsers that no program called are gone, with the parsers; beonux-upgrade has the real ones. The rules of beonux-search have a test since 2026-12-31 that makes up names and writes each rule in fifteen ways, in the gate. It is a property-based test, because the fuzzing here builds Rust only | Verified | Done | P1.19 |
| F79 | Medium | Verification and Reliability | ClusterFuzzLite has no storage repository, prune or coverage job; one seed per target; no corpus replay in `make check`; `fuzz/Cargo.lock` is not committed and `libfuzzer-sys` floats | workflows; `fuzz/`. Checked 2026-12-29: fuzz/Cargo.lock is committed. Left: No storage, prune or coverage job, and make check does not replay the inputs. 2026-12-30: `make check` replays 62 inputs through the properties of all targets (`make fuzz-replay`), and was seen to fail with a check taken out. Left: storage, prune and coverage | Read | Partial | P1.19 |
| F80 | Medium | Verification and Reliability | 10 siblings fuzz the same helper scripts with one copied Atheris harness, not their own parsers | sibling `.clusterfuzzlite`. Checked 2026-12-29: beonux-ai and beonux-icons have targets of their own. Left: calamares, iso, settings, shell, recovery and others still share one copy | Read | Partial | P1.19 |
| F81 | Medium | Product, DX and Observability | Suggested account names can be invalid or empty: "3D Ana" gives `3d`; a Chinese name gives nothing | `derive_account_name` run from the shipped script; the image no longer suggests a name (D51), the Rust function still does. Checked 2026-12-29: Names are cleaned in beonux-install lib.rs:146. Left: A suggested name can still start with a digit or be empty. 2026-12-31: nothing in Beonux asked the function any more; it is gone, with its table of letters | Verified | Done | P1.17 |
| F82 | Medium | Architecture and Features | `/usr/share/beonux/shell` holds a second copy of the shell: 2,064 files, 51.6 MB. The session uses `/usr/lib/beonux-shell`. Removed on 2026-12-28; the tests of this repository read that old copy, so they passed for a bar of 42 while the shell that ships has 41, and they moved to beonux-shell | file count; `DMS_SHELL_DIR`; CI run 52221694562 passed every test without it, 2026-12-28 | Verified | Done | P1.20 |
| F83 | Medium | Architecture and Features | beonux-settings duplicates at least 11 files of beonux-core; `beonux-create-account` and its unit had drifted and are now only here. The image does not use the package | `diff`. Checked 2026-12-29: beonux-settings holds only the app (D135); core gets it by packages/beonux-system-settings | Verified | Done | P1.20 |
| F84 | High | Architecture and Features | Pins trail their branches by 3 to 8 commits; the beonux-upgrade pin is only on a feature branch; beonux-iso builds from whatever sibling checkouts are on disk | PKGBUILDs; `stage-desktop.sh`. Checked 2026-12-29: makiniri, passkey, preview, settings and upgrade pins are current. 2026-12-31: each pin was compared with the newest commit of its repository; the few that differ wait for a green check or change nothing in the image. Left: The pins name commits of night branches until the owner has signed; no family.lock | Verified | Partial | P1.21 |
| F85 | High | Architecture and Features | beonux-calamares installs a mutable system with pacstrap, a 2 GiB ESP and no verity or slots | its configuration. Checked 2026-12-29: beonux-calamares settings.conf:27 has pacstrap; partition.conf:4 has 2048M. Left: Drop it for beonux-install, or make it write our image. 2026-12-30: the owner decided to archive it (D191). 2026-12-31: beonux-calamares is archived on GitHub, and beonux-install is the installer | Read | Dropped | P1.22 |
| F86 | Medium | Performance and Resources | Manifest package sizes are all 0, and the CycloneDX SBOM has no package URLs, licences or hashes | `scripts/image-sbom.py` writes maker, licences, website and installed size of each package since 2026-12-30, checked against the CycloneDX 1.6 schema with the 654 packages of image 198; image 206 is the first with it: 674 packages, and each has its maker, licence, website and size. Left: the 222 libraries inside our programs, a hash of each package, and MIT and the BSD licences as SPDX ids, which stand there as names because the image has no common text of them. 2026-12-30: each package has a hash too | Verified | Partial | P1.23 |
| F87 | Medium | Performance and Resources | xdg-desktop-portal-gnome requires Nautilus, which brings localsearch, FFmpeg, Ghostscript, Graphviz and more: 141 packages, 516 MB, if niri's portal dependency is met by the gtk portal instead | The dev.323 package inventory has GTK 1.15.3 and wlroots 0.8.4 portal backends. It has no GNOME portal. The Files app still brings localsearch 3.12.0. The guest opens the GTK chooser and print dialog. Choosing a window for sharing does not measure whether its frames reach the other person. | Verified | Partial | P1.24 |
| F88 | Medium | Performance and Resources | Developer and AI tools take 462 MB in 23 packages; mise alone is 201 MB | same closure. Checked 2026-12-29: mkosi.conf still has mise, chezmoi and others (D27 not carried out). Left: Take the developer tools out of the image | Inferred | Open | P1.24 |
| F89 | Medium | Performance and Resources | The UKI grew from 174.2 MiB (2026-12-20) to 205.7 MiB (2026-12-26), 18% | BENCHMARKS.md; CI artefact. Checked 2026-12-29: 19,829 files of documentation left out of the start file. Left: Measure its size again and set a limit in CI | Verified | Partial | P1.10 |
| F90 | Medium | Product, DX and Observability | `make iso` cannot work: `scripts/buildiso.sh` uses a directory that is not here | `scripts/buildiso.sh`; `make iso` and the script are gone (D104) | Read | Done | P1.25 |
| F91 | Medium | Verification and Reliability | `test-container.sh` exits 0 without podman and looks for an old path; the "Container Smoke" workflow runs no container | `ci.yml`; `scripts/test-container.sh` | Verified | Done | P0.11 |
| F92 | Medium | Architecture and Features | `lib.rs` is 1,618 lines (ceiling 500); `execute_cli` is 226 lines and `parse_owned` 83 (ceiling 60) | line count script. Checked 2026-12-29: cli/beonux-ctl: lib.rs has 363 lines and cli.rs 419 | Verified | Done | P0.20 |
| F93 | Medium | Architecture and Features | 1,523 lines of first-party shell and Python here and 313 in beonux-recovery, many run as root; two `beonux-search` functions exceed the complexity ceiling (12 and 15, limit 10) | `wc -l`; `ruff` C901. Checked 2026-12-29: beonux-ctl and the update tool are Rust now. Left: About 860 lines of shell and Python here; query_fts is at 11, above the limit of 10 | Verified | Partial | P1.17 |
| F94 | Medium | Security and Supply Chain | `reuse lint` failed: 84 of 755 files said whose they are and under which licence | `reuse lint` on 2026-12-31: 744 of 754 now. Ten are open, because nothing proves where they come from: three sign-in rules, two menu entries, two wallpapers, two files for Plymouth, the Code of Conduct | Verified | Partial | P1.8 |
| F95 | Low | Product, DX and Observability | No `rustfmt.toml`, so `cargo fmt --check` fails or passes by the developer's own settings | run with and without a user config. Checked 2026-12-29: cli/beonux-ctl/rustfmt.toml exists. Left: beonux-install and kyber-judge have none. 2027-01-01: each crate has its own | Verified | Done | P1.25 |
| F96 | Medium | Security and Supply Chain | `build-release.yml` checkouts keep credentials; `ci.yml` installs with pip without hashes; `cflite-pr.yml` grants `security-events: write` to every job | `ci.yml` installs with hashes. Since 2026-12-30 no checkout keeps the token. Left: mkosi is pinned to a commit, but pip fetches its build tool without a hash | Verified | Partial | P1.25 |
| F97 | Medium | Security and Supply Chain | `beonux-ai.service` opens a TCP port on loopback when enabled, against the zero-ports rule; any local user can reach it | the unit; since beonux-ai bffa0745d a socket in a 0700 folder, and `RestrictAddressFamilies=AF_UNIX`; not seen running in an image. Checked 2026-12-29: beonux-ai.service allows only AF_UNIX; sign-in test finds no open port, run 52608286875 | Read | Done | P0.21 |
| F98 | Medium | Architecture and Features | All decisions share one ADR page; a core plan needs one per decision | `docs/adr/README.md`. Checked 2026-12-29: docs/adr still holds one README. Left: One page for each decision | Verified | Open | P0.1 |
| F99 | Medium | Architecture and Features | The committed `/etc/pacman.conf` names znver4 repositories in every profile | `mkosi.extra/etc/pacman.conf`. Checked 2026-12-29: mkosi.extra/etc/pacman.conf still names znver4 in every profile. Left: Write it for each profile, or leave it out. 2026-12-31: the file in the image names no store of packages at all, and `tests/test_default_apps.py` holds it to that | Read | Done | P0.12 |
| F100 | Low | Verification and Reliability | Four build scripts have functions above the complexity ceiling, up to 17 | 2026-12-30: ruff finds none, and has no exception any more. The script was a tour through a sign-in screen that is gone; its reader of the screen is now `scripts/vm_screen.py` | Verified | Done | P1.25 |
| F101 | Medium | Verification and Reliability | The Rust installer selector takes the first match; the shipped shell requires exactly one | `lib.rs`; `beonux-install`; both are gone: the installer copies the running system | Read | Done | P1.5 |
| F102 | Low | Performance and Resources | `uutils-coreutils` (17 MB) is installed beside GNU coreutils and nothing in this repository calls it, so the Rust tools people are told about are not the ones that run | `mkosi.conf:173`; repository search. Whether the package's names are prefixed was not checked in a running image. Checked 2026-12-29: mkosi.conf:229 still installs uutils-coreutils; 90-beonux-rust-userland.sh never uses it. Left: Remove it or use it. 2026-12-30: they are the commands that people type now (D206), in the image after `b0b6dd3` | Inferred | Partial | P2.6 |
| F103 | High | Product, DX and Observability | The keyboard layout is fixed to `us` in niri's configuration, and nothing sets one for the login screen, where the first new password is typed. niri would read the system's layout if the line were absent | `usr/share/beonux/niri/config.kdl`; repository search; niri, Integrating niri. Checked 2026-12-29: config.kdl sets no layout; vm_settings.py expect_keyboard; install test wants XKBLAYOUT=de | Verified | Done | P0.10 |
| F104 | High | Architecture and Features | First login copies ten default files into the home folder. Later images cannot change them, so a fix to niri's or the shell's defaults never reaches an existing account. `/etc` has no way to show what an update changed | `usr/libexec/beonux-first-login`. Checked 2026-12-29: kitty colours and gtk.css now point to our files. 2026-12-31: the copies are the settings of the window manager, shell, yazi, starship, mise, tealdeer and fontconfig. Left: A new default does not reach an account that exists; nothing shows what changed in /etc | Read | Partial | P1.27 |
| F105 | Low | Architecture and Features | niri's configuration starts `xwayland-satellite` by hand; niri has started it itself since 25.08 and asks for such lines to be removed | `config.kdl`; niri, Integrating niri; X11 support removed at the owner's wish, 2026-12-27. Checked 2026-12-29: config.kdl starts nothing by hand; sign-in test finds no xwayland, run 52608286875 | Read | Done | P0.10 |
| F106 | Medium | Verification and Reliability | In the installed niri 26.04 the quit action works while the screen is locked, and the image binds it to Mod+Shift+E. That is safe only if greetd then shows its greeter; no test proves it | niri, Security Model; `config.kdl`. Checked 2026-12-29: niri was replaced by beonux-makiniri; Mod+Shift+Q only opens the power menu | Read | Dropped | P0.11 |
| F107 | Medium | Verification and Reliability | The Rust that makes decisions cannot be checked by Anneal as written: it uses `String`, maps, closures and formatted errors, which Anneal's documents do not list as supported | `beonux-upgrade/src/version.rs`, `cli/beonux-ctl/src/lib.rs`; Anneal alpha guide. Checked 2026-12-29: beonux-decisions is checked by Anneal in CI (ci.yml:29). Left: beonux-search still decides in Python | Read | Partial | P1.31 |
| F108 | Low | Product, DX and Observability | The installer holds six colours typed by hand instead of taken from `tokens.json`, and no glossary fixes the words used across six languages | `beonux-install:29`; repository search. Checked 2026-12-29: No typed colours are left in cli/beonux-install/src. Left: No word list for the six languages | Verified | Partial | P1.32 |
| F109 | High | Verification and Reliability | A second rollback moved forward to the version just left, because beonux-upgrade took any other good copy | `src/slots.rs` at `6f2834f`; four tests failed on that code and pass at `0d32a0d` | Verified | Done | P0.24 |
| F110 | High | Security and Supply Chain | CachyOS's `dux-greeter` 2.2.1 replaced our pinned one, because every profile listed the local repository last and pacman takes the first match. It has no `dux-greeter` command, so the image also fell back to greetd's text login | `pacman -Q` and a screenshot in the image of CI run 51982432509, 2026-12-26; `tests/test_package_sources.py` failed on all three profiles before the fix; fixed, seen in CI run 52018691105 | Verified | Done | P0.3 |
| F111 | High | Architecture and Features | Update pinning, rollback, status and recovery found no boot entry on a real image: systemd mounts the EFI partition at `/boot`, and the tools look in `/efi`, which was an empty folder | `beonux-upgrade status` said `Boot Slots: 0` in the image of CI run 51982432509; with `/efi` linked to `/boot` it listed the entry; fixed, seen in CI run 52018691105 | Verified | Done | P0.11 |
| F112 | High | Architecture and Features | The first boot entry was named `beonux_<version>.efi`, because mkosi expands `%i` in `mkosi.conf` before a profile sets its own `ImageId`. Updates and rollback only count `beonux-v3_<version>.efi`, so the installed version could never be the one to go back to | the boot partition of the same image; `mkosi summary` before and after; fixed, seen in CI run 52018691105 | Verified | Done | P0.11 |
| F113 | Medium | Architecture and Features | `Profiles=znver4` in `mkosi.conf` is added to every build instead of being a default. The other processor profiles override its repositories; the installer does not, so its packages come from the Zen 4 repositories and may not run on other processors | `mkosi --profile installer summary` lists both profiles, 2026-12-26. Checked 2026-12-29: no profile in `mkosi.conf`; `test_a_build_without_a_profile_is_the_one_that_is_tested` | Verified | Done | P0.11 |
| F114 | High | Security and Supply Chain | llama.cpp's package starts `llama-server` for every account at sign-in. It listens on `127.0.0.1:9931` with no key and accepts requests from any web origin, against the zero-ports rule | `ss -tlnp` and the program's own log in the image of CI run 51982432509, 2026-12-26; fixed, seen in CI run 52018691105 | Verified | Done | P0.11 |
| F115 | High | Product, DX and Observability | Neither our login screen nor the desktop shell loaded: both import `Qt5Compat.GraphicalEffects`, which the image does not install. Nobody could sign in to an image that held our greeter | the interface's own log in the image of CI run 51993071275, 2026-12-26; with `QtQuick.Effects` instead, both appear; fixed, seen in CI run 52018691105 | Verified | Done | P0.11 |
| F116 | High | Architecture and Features | The first start can restart itself: systemd checks the root partition's entry while systemd-repart rewrites the partition table, and reboots if that fails | one of five starts in CI run 51993071275; its serial log. The overlap is seen in every log, the cause of the failure is inferred; not seen again in the first starts of CI run 52018691105 and five on the A9, which does not prove it gone. Checked 2026-12-29: after-repart.conf sets the order; the fault was not seen again. Left: The cause was never proven | Inferred | Partial | P0.11 |
| F117 | High | Architecture and Features | The start-up files lacked the `uas` driver, so Beonux would start from many USB 3 drives and then not find its own disk | drivers listed from the boot file of 0.0.1-dev.62; the A9 uses `uas` for its SanDisk key; the driver finds the disk in a virtual machine there, a start on the PC itself is still to come. Checked 2026-12-29: uas is in mkosi.conf and check-start-drivers.py looks for it. Left: A start from a USB 3 disk on a real computer | Verified | Partial | P1.11 |
| F118 | Critical | Architecture and Features | After any update the disk was read-only, the boot partition missing and the login screen crashed. systemd-sysupdate 263 leaves the NoAuto flag on the slot it fills, because it skips the flag while the slot has its "pending" type | CI run 52006744540; the same error made by setting the flag in a running image; `sysupdate-partition.c` at v263 | Verified | Done | P0.8 |
| F119 | Critical | Verification and Reliability | A broken update would have started for ever and a good one was never approved: the boot file was written read-only, and the firmware cannot rename it to count attempts | CI run 52014383273; reproduced with `Mode=0444` and gone with `0644` | Verified | Done | P0.9 |
| F120 | High | Security and Supply Chain | The signature on `/usr` is not enforced: the kernel lacks our certificate and systemd opens the volume without it. A changed `/usr` is still refused, because its hash is in the boot file, so trust rests on a signed boot file and Secure Boot | `-ENOKEY` in every serial log; `veritysetup.c` at v263. Checked 2026-12-29: The kernel still lacks our certificate, so /usr opens without the signature. Left: Enforce it, and pass the Secure Boot test that is being written | Verified | Open | P0.7 |
| F121 | Low | Product, DX and Observability | At 1280 by 800 the dock covers the lower part of the What's New window | sign-in pictures, 2026-12-26. Checked 2026-12-29: ChangelogModal.qml:11 keeps the window inside bar and dock (347e1d60d0, tests/check.py) | Verified | Done | P1.1 |
| F122 | Low | Product, DX and Observability | The dock pins Google Chrome, which is not in the image, and shows the letter G | `session.json` in beonux-shell; the same pictures; the pin is removed. Checked 2026-12-29: dms/session.json dockPins has org.beonux.Browser and no Chrome | Read | Done | P1.1 |
| F123 | Medium | Product, DX and Observability | The shell's screenshots and tour come from a session without the image and predate the current shell. The website, wiki and press kit also hold a local `screenshot.png`, against the cloudcdn.pro rule | `docs/DEMO.md` in beonux-shell; file search, 2026-12-26. Checked 2026-12-29: docs/DEMO.md, wiki and press still show the old pictures. Left: Take new ones from the image, and serve them from cloudcdn.pro | Verified | Open | P1.33 |
| F124 | High | Architecture and Features | When its root partition was not found, the system went on in memory and asked for a new root password, instead of stopping | the 0.0.1-dev.67 image started without a boot loader on the A9, 2026-12-27; with `root=gpt-auto` the same start ends in emergency mode after 90 seconds and an ordinary start still works. Checked 2026-12-29: mkosi.conf sets root=gpt-auto. 2026-12-31: the test `tamper` starts the system without its disk and waits for it to stop. It passed on image `e1bece4` | Verified | Done | P0.11 |
| F125 | High | Architecture and Features | curl, Go programs and the shell's plugin list could not look up any name: the filesystem package ships an empty `/etc/resolv.conf`, and nothing replaced it | the maintainer's report and a virtual machine on the A9, 2026-12-27; with a link to systemd-resolved's file, curl answers 200. Checked 2026-12-29: mkosi.postinst step 8; the sign-in test reads resolv.conf, run 52608286875 | Verified | Done | P0.11 |
| F126 | High | Product, DX and Observability | The shell said there were no updates when its check had failed: `checkupdates` ends with 1 for a failure and 2 for none, and both counted as none. It also asked pacman, which cannot change a read-only `/usr` | `backend_pacman.go` in beonux-shell; a test that failed first. Checked 2026-12-29: backend_pacman.go:168; TestCheckupdatesFailureIsNotUpToDate and TestBeonuxImageDoesNotUsePacman | Verified | Done | P0.8 |
| F127 | Low | Architecture and Features | The first-login step also ran for the login screen's account, which has no home folder, and failed at every start | journal of 0.0.1-dev.62 and dev.67; skipped with `ConditionUser=!@system`. Checked 2026-12-29: The unit has ConditionUser=!@system; the sign-in test reads the log of the login screen | Verified | Done | P0.11 |
| F128 | Medium | Product, DX and Observability | The system check shows 8 warnings on a fresh image: Beonux is not a known system, and accountsservice, cups-pk-helper, kimageformats, matugen, cava, a keyring service and a niri feature are missing | `dms doctor --json` on 0.0.1-dev.67, 2026-12-27. Checked 2026-12-29: The password store is in the image now. 2027-01-01: repaired in beonux-shell c47dbeb; beonux-a9 ran it inside image e42d34ae: 0 errors, 0 warnings. To be seen on the next image | Verified | Partial | P1.24 |
| F129 | Low | Product, DX and Observability | Without administrator rights the update status says 0 boot slots, though it only may not look; the recovery image is reported missing to everybody | `beonux-update --about` as a user and as root on 0.0.1-dev.67. Checked 2026-12-29: beonux-upgrade `69ce4db`: `status` says that only an administrator can see it, with a test | Verified | Done | P0.8 |
| F130 | Medium | Product, DX and Observability | The launcher showed two Files and two Settings: yazi and GNOME Files, and our entry beside the shell's own | the maintainer's report; `yazi.desktop`, `AppSearchService.qml`. Checked 2026-12-29: yazi.desktop has NoDisplay=true; the image shows one Files and one System Settings | Verified | Done | P1.32 |
| F131 | Medium | Product, DX and Observability | GTK apps used Adwaita's icons, because on Wayland GTK reads the icon theme from gsettings, not from `settings.ini` | Nautilus on the A9 shows Beonux folders once the setting is made. Checked 2026-12-29: 90_beonux.gschema.override; the sign-in test reads the icon theme | Verified | Done | P1.32 |
| F132 | Medium | Performance and Resources | An idle desktop uses 881 to 941 MB. Xwayland ran twice, `swaybg` drew a hidden wallpaper, and the Arch update icon ran for nothing; together about 40 MB. The shell itself takes 195 MB | `free -m` and process sizes in a 4 GB virtual machine on the A9, 2026-12-27. Checked 2026-12-29: Xwayland, swaybg and arch-update are gone (sign-in test). Left: The idle desktop still uses 878 MB (run 52623811852) | Verified | Partial | P1.26 |
| F133 | Medium | Product, DX and Observability | The shell's process is called `dms`, and About names `dux-qt-runtime` | System Monitor on the A9; `AboutTab.qml`. Checked 2026-12-29: The process is still dms in the memory list; AboutTab.qml:260 names dux-qt-runtime. Left: Give the process our name | Verified | Open | P1.32 |
| F134 | High | Architecture and Features | With a cable and no Wi-Fi device, Settings has no Network page. The shell gave up on the whole network when iwd reported no device | the shell's journal on the A9; a test in beonux-shell that failed first. Checked 2026-12-29: cde4dc0b5d; the sign-in test shows the Network page with a cable and no Wi-Fi | Verified | Done | P1.34 |
| F135 | High | Product, DX and Observability | Settings does not follow the order people know: 23 pages in the shell's own order, no Bluetooth page, raw commands in the shortcuts, and `First Time Setup` on Displays, shortcuts and layout | tour of 0.0.1-dev.67 in a virtual machine on the A9, 2026-12-27; `SettingsTabs.qml`. Checked 2026-12-29: beonux-settings has the approved order; check-settings-pages.py checks it in CI | Verified | Done | P1.34 |
| F136 | Medium | Product, DX and Observability | On a new account the screen never locks, the computer never sleeps and no default app is set | tour of 0.0.1-dev.67 in a virtual machine on the A9, 2026-12-27. Checked 2026-12-29: tests/test_default_apps.py:135 checks lock, sleep and default apps. Left: See a laptop with a battery lock and sleep | Verified | Partial | P1.34 |
| F137 | Medium | Product, DX and Observability | Errors and technical names reach people: raw errors in Settings, kernel threads in System Monitor, `Setup Offline AI` as the launcher's first result, and no message after a wrong password | tour of 0.0.1-dev.67 in a virtual machine on the A9, 2026-12-27; `refused.png` of the sign-in test. Checked 2026-12-29: wrong.png shows a message after a wrong password; the AI entry is Set Up Beonux AI. 2027-01-01: kernel threads are left out of the list of processes, and an error says in plain words what went wrong before what the program said | Verified | Done | P1.34 |
| F138 | Medium | Security and Supply Chain | Weather starts at New York, and finding the place asks ip-api.com without encryption | `WeatherService.qml:970` in beonux-shell; 0.0.1-dev.72 still starts in New York, from the defaults in `dux-qml-common`; the build step now replaces them. Checked 2026-12-29: beonux-shell a82de80 and c54060b: starts in London, no ip-api.com in the code | Verified | Done | P1.34 |
| F139 | Low | Product, DX and Observability | Bazaar, Papers, Neovim and Chrome have no icon of ours, so they show their own | file search in beonux-icons, 2026-12-27. Checked 2026-12-29: Bazaar, Papers and Neovim have our icons. Left: Chrome has none yet | Verified | Partial | P1.32 |
| F140 | Low | Product, DX and Observability | The logo in the bar is too small to read: the letter is 5 to 6 px high in a 26 px button, as the round logo has a wide margin | measured on 0.0.1-dev.67 on the A9; the bar now shows the letter alone, 17 px high, checked in both modes at scale 1 and 1.25 | Verified | Done | P1.32 |
| F141 | High | Performance and Resources | The base system alone uses 413 MB, so the 500 MB target (D47) needs work there as well as in the shell, which uses 206 MB | The signed-in dev.324 guest used 728 MB. The shell accounted for 191.4 MB and the compositor for 61.6 MB. The separate base trial starts a fresh image, ends the greeter after boot and verifies that both graphical users and the compositor are gone before sampling memory. Its first hosted measurement is pending. | Verified | Open | P1.24 |
| F142 | Medium | Product, DX and Observability | Descriptions in light mode and white text on the selected colour do not reach AAA contrast: 5.5 and 5.9 to 1, where 7 is asked | computed from `theme/tokens.json` in beonux-shell, 2026-12-27. Checked 2026-12-29: tests/check.py:316 asks 7 to 1; worked out again: 8.43 for descriptions, 7.14 and 8.57 for white | Verified | Done | P1.32 |
| F143 | High | Verification and Reliability | Mouse, touchpad, keyboard and display choices show as saved and have no effect, because the shipped `config.kdl` loads none of the files the shell writes | the A9 tour of 0.0.1-dev.70, 2026-12-27: speed 0.4 is in `dms/input.kdl` and in Settings after a new sign-in, and no line loads the file; on 0.0.1-dev.72 the mouse speed stays after a new sign-in. Touchpad, keyboard and displays were not tried. Checked 2026-12-29: config.kdl reads all our files; shortcuts and keyboard are tested. Left: Touchpad and displays on a real computer | Verified | Partial | P1.34 |
| F144 | Medium | Product, DX and Observability | Files, Software Update and five programs of the shell do not have our app icons; Software Update also says "for CachyOS", and System Monitor shows letters | the A9 tour of 0.0.1-dev.70, dock and launcher in both themes. Checked 2026-12-29: arch-update.desktop is Software Update with icon beonux-updates; the image lists no shell programs | Verified | Done | P1.32 |
| F145 | Medium | Product, DX and Observability | Seven weather symbols are missing, so a clear night shows a plug, on the login screen too | the A9 tour of 0.0.1-dev.70: `DIcon.qml` falls back to `extension` for a name that `Symbols.js` lacks. Checked 2026-12-29: overlay/symbols.json covers every weather symbol the shell names; compared by script | Verified | Done | P1.32 |
| F146 | Medium | Performance and Resources | At rest the desktop uses about 865 MB. Podman still runs for each person, with its socket, its restart service and `catatonit` | On dev.323 the signed-in guest used 724 MB and had no Podman or catatonit process at rest. Its packaged user socket is still available. Compare the separate base-only and compositor limits in F141 and F446. | Verified | Partial | P1.24 |
| F147 | High | Performance and Resources | From power-on to the login picture takes 12.7 to 16.1 seconds, where D52 asks for less than 10. systemd accounts for 7.4 to 10.9 of them | the A9, six starts of 0.0.1-dev.70 in a virtual machine, firmware and boot menu included. Checked 2026-12-29: CI: 9.1 s from restart to sign-in, 9.6 s after an update. 2026-12-31: kernel 1.2 s, first system 1.3, services 4.2 until the sign-in screen, medians of five starts (run 52989156901). Left: Measure from power-on on a real computer | Verified | Partial | P1.24 |
| F148 | Medium | Product, DX and Observability | Software Update says "Up to date" when nobody has checked, when a check in the background failed, and when no version has been released | the A9 tour of 0.0.1-dev.70; `SoftwareUpdatesTab.qml`, and `manager.go` in beonux-shell, which reports only checks that a person starts; 0.0.1-dev.72 says "Not checked yet", then "No updates yet" | Verified | Done | P1.34 |
| F149 | High | Product, DX and Observability | Nobody has done a trademark search for the name Beonux. Bang & Olufsen holds marks with BEO | raised by the A9 session after a web search, which is not a trademark search. Checked 2026-12-29: No search is recorded; only a person can order one. Left: Owner: order a trademark search for the name | Unverified | Open | P1.14 |
| F150 | Medium | Architecture and Features | No program answers for saved passwords, so signing in to Flathub from Bazaar may fail | the A9 tour of run 52085398383, 2026-12-27: Bazaar logs "The name is not activatable"; no secrets service runs on 0.0.1-dev.72, and gnome-keyring, kwallet and keepassxc are not installed. Checked 2026-12-29: gnome-keyring is in the image and expect_open_store passes. Left: Sign in to Flathub from Bazaar once | Verified | Partial | P1.34 |
| F151 | Low | Product, DX and Observability | Bazaar and Papers show their own icons, Files shows a filing cabinet, and Disks keeps a grey GTK 3 look | the A9 tour of run 52085398383, 2026-12-27. Checked 2026-12-29: Bazaar, Papers and Files have our icons (dock picture). Left: Look at Disks once in the image | Verified | Partial | P1.32 |
| F152 | Medium | Performance and Resources | The login screen waits for the network, through `systemd-user-sessions.service`, and AppArmor takes 1.42 seconds | The [five starts of dev.323](https://github.com/beonux/beonux-core/actions/runs/53247063735/job/164903752756) reached the sign-in screen with a median of 8.86 s from restart. The critical chain went through network.target without waiting for a connection. AppArmor took 2.029 s on the first boot and 0.554 s on the last. The extra boot with no network adapter also reached the desktop. | Verified | Done | P1.24 |
| F153 | Medium | Product, DX and Observability | The yellow button makes Settings vanish: no window is left and the dock shows no running mark. The buttons left with D77; a window that is put away keeps its mark in the Dock and a click brings it back, seen on a virtual screen | the A9 tour of 0.0.1-dev.72, 2026-12-27. Checked 2026-12-29: The coloured window buttons are gone (D77); a key puts a window in the dock. Left: See it work in an image test | Verified | Partial | P1.34 |
| F154 | Medium | Product, DX and Observability | The shortcuts page shows raw commands, and the Settings window calls itself `dev.duxlabs.shell` | the A9 tour of 0.0.1-dev.72, 2026-12-27. Checked 2026-12-29: beonux-settings shortcuts.rs:12-14 and test :301 give plain names; app id is org.beonux.Settings | Verified | Done | P1.34 |
| F155 | Critical | Security and Supply Chain | The first account cannot sign in: greetd 0.10.3, the newest release, refuses an expired password instead of asking for a new one | CI run 52101707184, 2026-12-27: the sign-in test fails; the released and the patched greetd were run against real PAM. The sign-in test of CI run 52124729242 passes. Upstream commit `43832c2a` changes it and is in no release | Verified | Done | P0.13 |
| F156 | Medium | Product, DX and Observability | "What's New" opens at the first sign-in on top of the bar and the dock | the picture `desktop.png` of CI run 52099557849, 2026-12-27; the A9 session on CI run 52139129854, 2026-12-27: the welcome opens in its place, and nothing at the second sign-in | Verified | Done | P1.34 |
| F157 | Low | Product, DX and Observability | The icons inside the shell are 16, 20, 24 and 32 pixels, which are not golden steps | `Theme.qml` in beonux-shell. Checked 2026-12-29: beonux-shell Theme.qml:1339-1342 still has 24, 16, 32 and 20. Left: Set the icon sizes in the shell to golden steps, such as 13, 21 and 34 | Read | Open | P1.32 |
| F158 | Medium | Product, DX and Observability | White on the accent fill was 5.9:1 and the status colours 5.5:1 to 6.9:1, below the 7:1 the owner asks for | WCAG 2 contrast worked out from `tokens.json`, 2026-12-27; every pair is now 7.1:1 or more. Checked 2026-12-29: tokens.json worked out again: every pair 7.10 or more. White on beonux.github.io accent-fill #5357C6 is 5.92, on #4A4EB0 6.98. Left: The websites, wiki and press kit still use old accents under white text (5.9 to 7.0) | Verified | Partial | P1.32 |
| F159 | Medium | Product, DX and Observability | An app installed later, such as a Flatpak, keeps its own icon shape, because the tiles are made when the image is built | `scripts/plate-icons.py`. Checked 2026-12-29: scripts/plate-icons.py runs only when the image is built; nothing does it for an app added later. Left: Give an app that a person installs the same icon shape | Read | Open | P1.32 |
| F160 | High | Product, DX and Observability | In the light theme Files and other GTK apps stayed dark beside a grey sidebar: a new account got a copy of the dark theme file, and nothing used the light one | libadwaita 1.10 in a virtual machine, pictures of the old and the new file, 2026-12-27; the A9 session on CI run 52130921351, 2026-12-27: Files is in our colours in dark and light | Verified | Done | P1.32 |
| F161 | High | Product, DX and Observability | Terminal opened with the zsh questions for new users and without the Beonux prompt, which only a text login loaded | the picture `window.png` of CI run 52124729242, 2026-12-27; `/etc/zsh/zshrc` did not read `/etc/profile.d`; the A9 session on CI run 52130921351, 2026-12-27: the Terminal opens with our prompt and no questions | Verified | Done | P1.34 |
| F162 | Medium | Product, DX and Observability | The bar is 38 high where 34 was meant, because its height follows from two rounded formulas | `measure-desktop.py` on CI run 52124729242, 2026-12-27; the A9 session on CI run 52130921351, 2026-12-27: the gate for spaces and corners is green | Verified | Done | P1.32 |
| F163 | Low | Product, DX and Observability | The login screen says only "Password unchanged" when the old password is chosen again, and offers a menu with one desktop | the pictures of CI run 52124729242 and the A9 session, 2026-12-27; the A9 session on CI run 52130921351, 2026-12-27: the menu is gone, but the reason was still not given; the login screen now compares the passwords itself; the A9 session on CI run 52139129854, 2026-12-27: the reason is given | Verified | Done | P0.13 |
| F164 | High | Security and Supply Chain | The store for saved passwords was locked with the public password `beonux`, not with the one the person chose: PAM keeps the old password after a forced change. From the second sign-in on it stayed shut | the by-hand pass of the A9 session on CI run 52122618294, 2026-12-27; a simulation of the login gives the same; the A9 session on CI run 52130921351, 2026-12-27: open at the second sign-in, and closed to `beonux` | Verified | Done | P0.13 |
| F165 | Low | Product, DX and Observability | Seven weather symbols had no drawing and showed a plug, the login screen showed the weather of New York, and the weather page did not name its place | the by-hand pass of the A9 session on CI run 52122618294, 2026-12-27; the A9 session on CI run 52130921351, 2026-12-27: the symbols and London are right, but the page still did not name its place, because the option was off by default; the A9 session on CI run 52139129854, 2026-12-27: the weather page names London | Verified | Done | P1.32 |
| F166 | Low | Product, DX and Observability | Files lists the partitions of the system as disks to open | the by-hand pass of the A9 session on CI run 52122618294, 2026-12-27; the A9 session on CI run 52130921351, 2026-12-27: only the USB drive is listed | Verified | Done | P1.32 |
| F167 | Low | Product, DX and Observability | The window buttons differ between System Settings and Files, the weather panel covers the bar, and the last row of the launcher is cut | the by-hand pass of the A9 session on CI run 52122618294, 2026-12-27. Checked 2026-12-29: popout panel fixed in shell 558468bf3a; whole rows in launcher-whole-rows.test.mjs; System Settings has no window buttons, see image 194. Left: not checked: whether Files still shows a window button of its own; no picture of Files in the image test | Verified | Partial | P1.32 |
| F168 | Medium | Verification and Reliability | After two different new passwords the login screen lost the next answer and asked for the old password under the same words, so a person could collect failed attempts without a mistake. PAM ends the change there and pauses for about two seconds | the by-hand pass of the A9 session on CI run 52122618294, 2026-12-27; a simulation of the login gives the same. Checked 2026-12-29: scripts/test-vm.py:183-185 gives two different passwords, then goes on; slip.png of run 52608286875 says to choose again | Verified | Done | P0.13 |
| F169 | Low | Product, DX and Observability | A new account never saw a welcome, because the shell took our settings file for an earlier sign-in. What's New would not have opened for 0.0.2, because only the first two numbers were compared | the source of beonux-shell, 2026-12-27; the A9 session on CI run 52139129854, 2026-12-27: the welcome opens at the first sign-in only | Verified | Done | P1.32 |
| F170 | High | Verification and Reliability | After two different new passwords the store for saved passwords asked for one itself and swallowed the next answer, so the sign-in went wrong | the sign-in test of CI run 52139129854, 2026-12-27; the same with the real greetd, PAM and module in a virtual machine, and right after `use_authtok` was added. Checked 2026-12-29: test-vm.py:183-187 and expect_open_store:114; tests/test_default_apps.py:85; run 52608286875 signin passed | Verified | Done | P0.13 |
| F171 | Low | Product, DX and Observability | Windows that are no app, such as the welcome and the one for printing, showed in the dock | the A9 session on CI runs 52130921351 and 52139129854, 2026-12-27; a test in beonux-shell. Checked 2026-12-29: dock-model.test.mjs:69 leaves out Welcome and the print window; pictures of image 194 show no such icon | Verified | Done | P1.34 |
| F172 | Medium | Product, DX and Observability | Searching Settings for "accent", "hotspot" or "zoom" led to pages without such a setting | the words in `pages.rs` of beonux-settings; a test there. Checked 2026-12-29: beonux-settings src/core/src/search.rs:217, test a_word_does_not_lead_to_a_page_without_the_setting | Verified | Done | P1.34 |
| F173 | Low | Product, DX and Observability | The launcher offered "Manage Printing", the web page of CUPS, and the gate did not see that it is not in our words | the A9 session on CI run 52139129854, 2026-12-27; a test here. Checked 2026-12-29: cups.desktop of image 194 has NoDisplay=true (artefact of run 52608286875); test_image_facts.py:33 | Verified | Done | P1.34 |
| F174 | Medium | Product, DX and Observability | System Settings stayed dark on a light desktop, because the shell writes "default" for light | the A9 session with beonux-settings `8767e50`, 2026-12-27; a test in beonux-settings. Checked 2026-12-29: beonux-settings src/app/src/style.rs:130 test; settings-light.png of image 194 shows it light | Verified | Done | P1.34 |
| F175 | High | Verification and Reliability | Most pages of the new System Settings said "Not available": the shell's `settings values` used `Object.fromEntries`, which the engine of Qt lacks and Node has, so the tests passed | the A9 session on CI run 52139129854, 2026-12-27; the code now runs in the engine of Qt, and a test refuses every such function. Checked 2026-12-29: vm_settings.py:164-166 reads the values on the image, passed in run 52608286875; qt-engine.test.mjs:11 | Verified | Done | P1.34 |
| F176 | Medium | Product, DX and Observability | The Beonux symbol sat in a black circle in the dock, the welcome, What's New, notifications, the sidebar of System Settings, and on the login and lock screens | the owner on pictures of CI run 52139129854, 2026-12-27; `brand/README.md` of beonux-icons; tests in beonux-shell and here. Checked 2026-12-29: tests/check.py:186 and :288 in beonux-shell; pictures of image 194 show the bare symbol in bar, dock, settings, sign-in | Verified | Done | P1.34 |
| F177 | Medium | Product, DX and Observability | No title used the brand lettering, because the fonts package left it out | the owner, 2026-12-27; `make install` of beonux-fonts; the sign-in test now asks for both families. Checked 2026-12-29: test-vm.py:172 asks for Beonux Display and Beonux Edition, passed in run 52608286875 | Verified | Done | P1.34 |
| F178 | Medium | Product, DX and Observability | The shell drew large text with the small drawing of Beonux Sans, so it was too wide: 282 px in place of 267 for the title of the welcome | the A9 session, measured on Linux, 2026-12-27; a test in beonux-shell that fails without the fix. It costs up to 4.2 MB of memory. Checked 2026-12-29: overlay/shell.patch:25-31 opticalAxes; test tests/check.py:348 in beonux-shell | Verified | Done | P1.34 |
| F179 | Low | Verification and Reliability | Three checks of beonux-shell failed after a push, because its `make check` does not run the logic tests and the pre-commit hooks | beonux-shell CI runs 52148742862 and 52148742884, 2026-12-27. Checked 2026-12-29: beonux-shell Makefile check runs the logic tests; prek is not in it, and Pre-commit Checks failed again on 2026-12-29 at 22:09. Left: Run the pre-commit hooks in make check too. 2027-01-01: `make check` runs the hooks | Verified | Done | P1.34 |
| F180 | High | Product, DX and Observability | The search for printers did not start, because AppArmor does not let avahi read a settings file outside `/etc/avahi` | the sign-in test of CI run 52148776623 and the A9 session on its image, 2026-12-27. With one more rule it starts, opens the firewall and closes it again. It finds a test printer on the network and lists it with an Add button. System Settings added a real printer, a Brother HL-L2400DW, and it printed a sheet. Checked 2026-12-29: test-vm.py:134-142 starts the search and looks at the firewall, passed in run 52608286875; tests/test_printing.py:53 | Verified | Done | P1.34 |
| F181 | High | Security and Supply Chain | A new account never locked: not before sleep and not after a time without use. A laptop woke up open | the A9 session on CI run 52148776623, 2026-12-27; a test in beonux-shell. Now it locks before sleep, after 5 minutes on battery and 15 when plugged in. Checked 2026-12-29: settings.json:34-38 locks before sleep, after 5 and 15 minutes; beonux-shell tests/check.py:171. Left: See a real laptop lock when it goes to sleep and wakes | Verified | Partial | P1.34 |
| F182 | Low | Product, DX and Observability | System Settings said "Other" for the size of the dock, listed Terminal and Launcher twice without a word, and the low battery warning was off | the A9 session on CI run 52148776623, 2026-12-27; a test in beonux-shell and beonux-settings. Checked 2026-12-29: beonux-settings tests/test_settings.py:47 (dock size); beonux-shell tests/check.py:171 (battery warning); second_shortcut test | Verified | Done | P1.34 |
| F183 | Low | Product, DX and Observability | The Beonux symbol stood on a rounded patch in the top bar, against D66 | the A9 session on CI run 52148776623, 2026-12-27; a test in beonux-shell. Checked 2026-12-29: beonux-shell tests/check.py:186; desktop.png of image 194 shows the symbol without a patch | Verified | Done | P1.34 |
| F184 | Medium | Verification and Reliability | The build of beonux-shell failed, because `make check` now runs the logic tests and the computer of that job had no `lua` | beonux-shell CI run 52156465255, 2026-12-27. Checked 2026-12-29: beonux-shell ci.yml:21 installs lua5.4, qml-tests.yml:47 lua; run of 2026-12-29 12:48 is green | Verified | Done | P1.34 |
| F185 | Medium | Product, DX and Observability | Letters printed with visible steps: the usual quality of the print service is 300 dots to an inch on a printer that can do 1200 | the A9 session on a Brother HL-L2400DW, 2026-12-27; the same values from a pretend printer here. System Settings now takes the high quality where the usual one is below 600; a test in beonux-settings. Checked 2026-12-29: beonux-settings printers.rs:307 SHARP and its test at :458. Left: Print one sheet from the image on the real printer and look at the letters | Verified | Partial | P1.34 |
| F186 | Low | Verification and Reliability | The sign-in test of the image asked the desktop for `use24HourClock`, a name that the shell no longer keeps, and failed on signing out when niri left before it answered | CI run 52156502500, 2026-12-27; the A9 session ran the test on that image with both lines changed: `PASS signin`. With tamper, update and rollback in CI, all four cases have passed on it. Checked 2026-12-29: test-vm.py:198-203 waits for the end of the session; vm_settings.py:164 uses clockFormat; run 52608286875 signin passed | Verified | Done | P1.34 |
| F187 | Medium | Product, DX and Observability | Bold text in the shell was drawn bold twice, and the opening in the x closed. Qt adds a bold of its own to a variable font from weight 700 on | the A9 session with Qt 6.12.1, 2026-12-27: 3727 pixels of ink at 700, 2843 at 699, for the same words. The shell and the login screen now stop at 699; a test in beonux-shell. Checked 2026-12-29: beonux-shell scripts/build.py:68 real_bold and tests/check.py:156; dux-greeter PKGBUILD:72-75 | Verified | Done | P1.34 |
| F188 | Medium | Product, DX and Observability | No window can be put away. niri answers a request to minimise with nothing, so the yellow button of a window could not work. Our own window manager does it, and the image uses it since 2026-12-28 | niri 26.04, `src/protocols/foreign_toplevel.rs:589`: `SetMinimized => ()` | Verified | Done | P1.35 |
| F189 | Medium | Product, DX and Observability | niri's own screens look foreign and speak to experts: the list of shortcuts, the switcher between windows, pictures of the screen, the question on signing out and the message for a faulty configuration. The image uses our own window manager since 2026-12-28, whose overview, sign-out and pictures are ours; the list of shortcuts is missing | the A9 session on CI run 52156502500, dark, 1920 by 1080, 2026-12-27. Checked 2026-12-29: overview, sign-out and pictures are ours in image 194; KeybindsModal exists in the shell but no key in config.kdl opens it. Left: A list of all shortcuts that a person can open | Verified | Partial | P1.35 |
| F190 | High | Product, DX and Observability | A new account has no web browser. Chrome comes only after a person switches it on in a hidden file | the A9 session on CI run 52156502500, 2026-12-27; `beonux-first-login`. Checked 2026-12-29: Welcome has Install Chrome (GreeterWelcomePage.qml:218) and the Dock opens it, test-vm.py:241 on image 194; decided in D112, D114. Left: An image test that presses the button and then opens Chrome | Verified | Partial | P1.24 |
| F191 | Medium | Product, DX and Observability | Set Up Beonux AI downloads 1.12 GB as soon as it is opened, without a question. Fixed in the source with a test; not seen in an image | the A9 session on image 0.0.1-dev.83, 2026-12-27. Checked 2026-12-29: beonux-ai tests/test_assist.py:414 downloads_only_after_a_yes; the commit is in image 194 | Verified | Done | P1.34 |
| F192 | Medium | Product, DX and Observability | Software Update opens two terminals, the launcher lists apps in another order at each start, and Terminal stays dark in light mode. Fixed in the source with tests; not seen in an image | the A9 session on image 0.0.1-dev.83, 2026-12-27. Checked 2026-12-29: arch-update.desktop of image 194 has Terminal=false; app-order.test.mjs:9; test_default_apps.py:323 | Verified | Done | P1.34 |
| F193 | Medium | Product, DX and Observability | Quiet text is too weak: hints in search fields 3.9 to 1, days of other months 2.2. Fixed in the source; to be measured again on the next image, with the footer of the launcher (5.3 to 5.9) and the chosen tab (6.2) | the A9 session on image 0.0.1-dev.83, 2026-12-27. Checked 2026-12-29: tokens.json: quiet text 8.06 or more on every panel; panel-contrast.test.mjs:19, :50, :71. Left: Measure the footer of the launcher and the chosen tab on an image | Verified | Partial | P1.32 |
| F194 | Low | Product, DX and Observability | Disks is plain grey in dark mode: it is a GTK 3 app, and our colours are only written for GTK 4. A theme for GTK 3 in light and dark is written, and the shell changes it at once, seen in the image too | the A9 session on image 0.0.1-dev.83, 2026-12-27, and right on dev.102, 2026-12-28 | Verified | Done | P1.32 |
| F195 | High | Security and Supply Chain | Read your files is on for Beonux AI before a person has said yes to anything. Off now until a person turns it on, with a test; not seen in an image | the A9 session on image 0.0.1-dev.83, 2026-12-27; `beonux-assist`. Checked 2026-12-29: vm_settings.py:119 fails if files are allowed at first, passed in run 52608286875; test_assist.py:346 | Verified | Done | P0.21 |
| F196 | Low | Product, DX and Observability | In the sidebar of System Settings the arrow keys move the highlight and the page stays. The page follows now; not seen in an image | the A9 session on image 0.0.1-dev.83, 2026-12-27. Checked 2026-12-29: beonux-settings window.rs:276 follow: the page follows the arrow keys; in image 194 | Verified | Done | P1.34 |
| F197 | Low | Product, DX and Observability | Our own window manager offered no gamma control, so the night light could not work with it. Since 2026-12-27 the shell's own service turns it on and off there, seen on a virtual card. Not seen on a real screen, nor after switching to another session and back; each step of a fade holds the window manager for up to one picture (16.6 ms measured) | the A9 session on image 0.0.1-dev.83, 2026-12-27; `linux/tests/night_test.py` in beonux-makiniri. Checked 2026-12-29: night_test.py:53 and :67, console_test.py in beonux-makiniri, on a virtual card. Left: See the night light on a real screen, also after a change to another session and back | Verified | Partial | P1.35 |
| F198 | Medium | Product, DX and Observability | With two screens on our own window manager, a window scrolled off one appeared on the other, and a screen that was unplugged came back at the far right. Fixed, with a test on a virtual card with two screens that failed before. A click on such a window is covered by a unit test only | the A9 session's trial, 2026-12-27; `linux/tests/screens_test.py` in beonux-makiniri. Checked 2026-12-29: beonux-makiniri screens_test.py:115, :198 (real click), :292; test screens passed in run 52608286875 | Verified | Done | P1.35 |
| F199 | High | Security and Supply Chain | Any program of the same person could send Approve, so an agent could approve its own work. Our window manager takes it only from a key or a click on the pill now, and since `d96a03f95` only from the program that drew the pill: before, any program could use the second after a click, also one on Diff. Images up to core `924ca40d5` have that gap. A program could still draw a surface with the name of the pill, which a person would have to click | `linux/tests/pill_test.py` in beonux-makiniri: fails on the builds before, passes at `751e788b1` and `d96a03f95`; the A9 session on image 0.0.1-dev.103, 2026-12-28. Checked 2026-12-29: beonux-makiniri `71b0cba`: only the programs of `pictures-by` may draw the pill; `veil_test.py` fails on the build before | Verified | Done | P1.36 |
| F200 | High | Performance and Resources | The window manager uses 180 MB in total and writes 90 MB itself on a virtual screen with drawing in software, against 80 and 25 allowed. The graphics driver holds 54.4 of the 54.7 MB of heap. On a real AMD card the driver alone writes 16 to 17 MB and holds 68 to 71, so the limits are possible; the window manager itself was not measured there | release build, `/proc/PID/smaps`, and heaptrack on the debug build, 2026-12-28. Checked 2026-12-29: image 194 lists makiniri with 42.4 MB (PSS) on a virtual card, under the 80 of D83. 2026-12-31: 44.3 MB on image `01032f7`. Left: Measure total and own written memory on a real graphics card | Verified | Partial | P1.35 |
| F201 | Medium | Product, DX and Observability | Quiet text on a row under the pointer had 6.9:1 in light. The tint of such a row is halved, which gives 7.4 on a card by calculation; on a bare panel it stays at 6.7, and accent text in dark at 6.9 | the A9 session on image 0.0.1-dev.99; `tests/panel-contrast.test.mjs` in beonux-shell, 2026-12-28. Checked 2026-12-29: Theme.qml:1175 tint is 0.04; panel-contrast.test.mjs:50 wants 7 for quiet text on every panel. The other pairs are F213 | Verified | Done | P1.32 |
| F202 | High | Product, DX and Observability | What Settings writes about gaps, the width of a new window and centring had no effect on our own window manager: the shipped lines won over the included file. Two controls for a ring wrote numbers that nothing read; they are removed | the A9 session on image 0.0.1-dev.103; tests in beonux-makiniri fail before `b6299c977` and pass there, 2026-12-28. Checked 2026-12-29: beonux-makiniri b6299c977 with test in setup_tests.rs and look_test.py:74; in image 194 | Verified | Done | P1.35 |
| F203 | Medium | Product, DX and Observability | On a sharp screen the pointer is cut: at a scale of 2 only its top left quarter is drawn | the A9 session on image 0.0.1-dev.103; `pointer_test.py` fails before `d1d418c94` and passes there, 2026-12-28. Checked 2026-12-29: beonux-makiniri d1d418c94 with pointer_test.py; in image 194 | Verified | Done | P1.35 |
| F204 | Medium | Product, DX and Observability | In the print window the headings had 2.3:1 in light and 3.3:1 in dark, and after a change of mode two icons had 1.04:1, because GNOME's print service hears of no change. Headings measure 8.9 and 12.7 now, and the icons are one file for both modes | measured with GTK, and the A9 session in the real window, 2026-12-28. Checked 2026-12-29: test_default_apps.py:349 (headings at 90 per cent or more); print icons are one file in beonux-icons CHANGELOG:121 | Verified | Done | P1.32 |
| F205 | Medium | Product, DX and Observability | A program that asked twice to be wide was made narrow again, was never told that it is wide, and a window dragged by its own bar lost the first stretch | `asks_test.py` in beonux-makiniri, `e48af3f02`, 2026-12-28. Checked 2026-12-29: beonux-makiniri asks_test.py:55, :64, :89 (e48af3f02); in image 194 | Verified | Done | P1.35 |
| F206 | Low | Product, DX and Observability | Neovim paints a grey of its own, beside a cream or dark terminal. Its default look leaves the background to the terminal now; colours a person chose stay | the A9 session on image 0.0.1-dev.103, 2026-12-28. Checked 2026-12-29: test_default_apps.py:250 starts Neovim with our file and compares its background | Verified | Done | P1.32 |
| F207 | Medium | Product, DX and Observability | When a window came, left or moved under a pointer that rested, no program was told, so a click without a move went to what was there before | the A9 session saw the old pointer shape on dev.103; `programs_test.py` in beonux-makiniri fails before the repair and passes after, 2026-12-28. Checked 2026-12-29: beonux-makiniri programs_test.py:230; its commit is in image 194 | Verified | Done | P1.35 |
| F208 | Medium | Product, DX and Observability | At a new scale of the screen a floating window kept its distance from the left and top, so Welcome ended at the right edge | the A9 session saw it on dev.103; a test in `crates/makiniri-layout/src/strip_loose_tests.rs` of beonux-makiniri fails before the repair and passes after, 2026-12-28. Checked 2026-12-29: beonux-makiniri strip_loose_tests.rs:395 (29061d9); in image 194 | Verified | Done | P1.35 |
| F209 | Medium | Verification and Reliability | The check that beonux-shell builds on the newest Dux Shell runs for a pull request and once a day, not on the night branch. So 21 new commits of Dux Shell went unseen until the merge, whose check failed | CI run 52253725498, 2026-12-28. Checked 2026-12-29: beonux-shell ci.yml:2-7 still has only pull request, daily and by hand; it was started by hand on the night branch 4 times. Left: Run the check against the newest Dux Shell by itself on the night branch | Verified | Partial | P1.15 |
| F210 | Low | Product, DX and Observability | The menu of a dock icon stays open after Escape and after a click on the empty desktop, and when a new window opens | the A9 session on image 0.0.1-dev.108, light, one run each, 2026-12-28; the same click closes the weather panel; `DockContextMenuBase.qml` takes no keyboard focus. Cause of the click, from the A9's trace: our window manager gives the keyboard to the window behind when a bar without keys is clicked, and the shell then drops the click; a trial repair closes the menu 9 times of 9 on the A9. Repaired in beonux-makiniri `094c34f98`, with a test that fails before it. Checked 2026-12-29: the click on the desktop: beonux-makiniri 094c34f98, programs_test.py:469; in image 194. Left: not checked: that Escape and a new window also close the menu. 2027-01-01: on image c79c70b it did not close for a new window, because makiniri sends the whole list; repaired in beonux-shell fd72f57c and seen by beonux-a9 with the file laid over; to be seen on an image | Verified | Partial | P1.35 |
| F211 | Medium | Product, DX and Observability | The lights for Caps Lock, Num Lock and Scroll Lock stayed dark on every keyboard, so the shell's sign in the bar could not show either | the A9 session on image 0.0.1-dev.108; `lights_test.py` in beonux-makiniri fails before the repair and passes after, 2026-12-28. Checked 2026-12-29: beonux-makiniri lights_test.py:61, :71, :83; in image 194 | Verified | Done | P1.35 |
| F212 | Low | Product, DX and Observability | The shell held the test page of Dux, in US Letter and under its name, and prints it on the request `cups.printTestPage`. System Settings prints our own page | `core/internal/config/testpage.go` and `quickshell/Services/CupsService.qml` in beonux-shell; found by the A9 session, 2026-12-28. Checked 2026-12-29: beonux-shell 1640106687: embedded/testpage.pdf is the same file as test-page.pdf of beonux-settings; in image 194 | Verified | Done | P1.34 |
| F213 | Medium | Product, DX and Observability | Two pairs of colours stay below 7:1 after D80: the accent in light on a row straight on the page (6.78), and quiet text in dark on a raised panel with the tint of the accent (6.90) | calculated by `panel-contrast.test.mjs` in beonux-shell, 2026-12-28. Checked 2026-12-29: worked out again: light accent on the page 6.78, dark quiet text on accent tint 6.90; panel-contrast.test.mjs:62 says Open. Repaired 2026-12-31: the accent in light is #393D8F and quiet text in dark #B6B6CF, and the test asks 7 of every pair on every panel. Left: the same two values in beonux-common, and a look at an image | Verified | Partial | P1.32 |
| F214 | High | Verification and Reliability | Some starts hang for 90 seconds in the first stage. A service there waits for a message bus that has already ended | the A9 session in virtual machines with a slowed processor, 0.0.1-dev.111: 13 of 113 starts, and 0 of 72 when the bus does not start in the initrd; `KillMode=mixed` does not help (5 of 54). The rule is built in since core `b9e854f21`, not yet seen in an image. The owner had it reported as bus1/dbus-broker issue 486, with the fix in pull request 487, 2026-12-28. Checked 2026-12-29: no bus in the initrd: test_boot_policy.py:167; the A9 had 0 of 72 hangs with this rule; it is in image 194 | Verified | Done | P1.24 |
| F215 | Low | Product, DX and Observability | Welcome opened 28 pixels too low at some sign-ins, because it opened before the bars had their space | the A9 session: 3 of 9 sign-ins on 0.0.1-dev.108, 5 of 9 on dev.111; a test in `strip_loose_tests.rs` of beonux-makiniri has the rule now; not yet seen in an image, 2026-12-28. Checked 2026-12-29: strip_loose_tests.rs:395: a window in the middle stays there when a bar comes; in image 194. Left: not checked: the place of Welcome over several sign-ins on a new image | Inferred | Partial | P1.35 |
| F216 | Medium | Product, DX and Observability | A window dragged by its own title bar was put away, where a person expects it to move (D86) | the A9 session on 0.0.1-dev.111; a test in `linux/tests/programs_test.py` of beonux-makiniri fails before the repair and passes after, 2026-12-28. Checked 2026-12-29: beonux-makiniri programs_test.py:448 (5d66315); in image 194 | Verified | Done | P1.35 |
| F217 | Low | Product, DX and Observability | The lock screen had an empty circle where the Beonux symbol belongs, when an account names a picture that is not there; its password field had corners of another size | the A9 session on 0.0.1-dev.111. beonux-shell 679f294ab2 with `person-symbol.test.mjs`; `locked.png` of image 203 shows the symbol on the lock screen | Verified | Done | P1.32 |
| F218 | Low | Performance and Resources | `ldconfig.service` takes about 3 seconds at the first start | The [five starts of dev.323](https://github.com/beonux/beonux-core/actions/runs/53247063735/job/164903752756) show ldconfig taking 1.538 s on first boot. The image already contains /etc/ld.so.cache. Reuse it when the library configuration still matches, and verify the cache is regenerated for local changes and system upgrades. | Read | Open | P1.24 |
| F219 | Medium | Product, DX and Observability | Text copied from a PDF in Beonux Sans lost colons, brackets and hyphens beside capitals and digits, because Inter's alternates carry numbers for private use | the website's session, 2026-12-28; a test in `tests/test_sans.py` of beonux-fonts fails before the repair and passes after, and a PDF from XeTeX gives the line back. Checked 2026-12-29: beonux-fonts tests/test_sans.py:123; the commit is in the pinned fonts 987f719 | Verified | Done | P1.32 |
| F220 | High | Architecture and Features | On a Mac with a T2 chip nobody can type the passphrase of the disk with the built-in keyboard, nor on some other keyboards that need a driver of their own: the start system lacks these drivers. The earlier text of this finding, that the image has no T2 driver at all, was wrong: the search had looked for the old name only | `linux-cachyos` 7.4.0-6 has `t2bce_core`, `t2bce_vhci`, `t2bce_audio` and the T2 trackpads in `hid-magicmouse`, all signed by the kernel's own key, read in the package 2026-12-28; `KernelModulesInitrdInclude` named none of them; nobody has started it on such a Mac. Checked 2026-12-29: the drivers are in the start system: check-start-drivers.py and vm_drivers.py:17 pass on image 194. Left: Type the passphrase on a real Mac with a T2 chip | Verified | Partial | P1.38 |
| F221 | High | Architecture and Features | Sound and microphone fail on many recent laptops with Intel processors: the image has the driver (SOF) but not its firmware, the package `sof-firmware`. The firmware for AMD laptops is there | the package lists of 2026-12-28: `amd/sof` is in `linux-firmware-amd`, `intel/sof` in no package of the image; not seen on a real laptop. Checked 2026-12-29: sof-firmware in mkosi.profiles/x86-64-v3:13; vm_drivers.py:15 finds intel/sof in image 194. Left: Hear sound and use the microphone on a real Intel laptop | Inferred | Partial | P1.38 |
| F222 | Medium | Product, DX and Observability | The image has no rules for the radio of each country, `wireless-regdb`, so Wi-Fi keeps to the channels that every country allows, and may not see a 5 GHz network. The package is in since D103 | the same list had no `wireless-regdb`; not tried with a real card, 2026-12-28. Checked 2026-12-29: wireless-regdb in mkosi.conf:121; vm_drivers.py:11 finds regulatory.db in image 194. Left: See a 5 GHz network with a real Wi-Fi card | Inferred | Partial | P1.38 |
| F223 | Medium | Product, DX and Observability | In the dark mode the text on what is chosen, such as a tab of the launcher, had 6.6 to 1 since the accent became lighter | measured by the A9 session on 0.0.1-dev.114, 2026-12-28; repaired in beonux-shell `d2c64cf4d` with a test that fails at the old tint (6.58); not yet seen in an image. Checked 2026-12-29: beonux-shell d2c64cf4d, panel-contrast.test.mjs:71; in image 194 | Verified | Done | P1.32 |
| F224 | Low | Product, DX and Observability | A window that comes loose had the proportion of the screen, 1187 by 609, and not golden sides | measured by the A9 session on 0.0.1-dev.114, 2026-12-28; repaired in beonux-makiniri `f0177c37e` with a test for three screens; not yet seen in an image. Checked 2026-12-29: beonux-makiniri f0177c37e, float.rs:209 a_window_that_pops_out_is_golden_in_every_room; in image 194 | Verified | Done | P1.32 |
| F225 | High | Product, DX and Observability | On an encrypted disk the start screen shows the logo and never says that it wants the passphrase. The copy of the theme in this repository had no such field; the one in beonux-plymouth has. After three wrong answers the question does not come back | the A9 session on a disk that `beonux-install` had made from 0.0.1-dev.114, without a serial line, 2026-12-28; with a serial line Plymouth asks there in plain text, which hides the fault. Checked 2026-12-29: vm_install.py:103 reads the question on the screen; test-vm.py:432 gives three wrong answers; run 52608286875 install passed | Verified | Done | P0.6 |
| F226 | Medium | Product, DX and Observability | Nobody has installed an app from Bazaar in this image, although it is the way to get one | question of the website's session, 2026-12-28; no test and no report of it. Checked 2026-12-29: docs/HARDWARE.md:35 is empty; no image test installs an app. Left: Install an app from Bazaar and open it, without a command. On image 208 a test shows the rest of the way (`scripts/vm_store.py`): Bazaar opens and shows the apps of Flathub, the signed-in person installs a calculator in 37 s without a password question, it opens, and the launcher finds it. But the test installs with the command flatpak. Image 210 opens the page of a second app by its link, with the button Install in plain view. On image 211 the test presses it with the pointer: the app installs, and the page offers to open it | Unverified | Done | P1.39 |
| F227 | Medium | Verification and Reliability | The way that people take, `beonux-update --try-once`, had no test with a version that fails. It gives that version one start, while the test covered `beonux-upgrade apply`, which gives three | question of the website's session, 2026-12-28; read in `beonux-update`: `set-default` on the running version, then `set-oneshot`; the new CI test `trial` has not run on an image yet. Checked 2026-12-29: test-vm.py:350-365 case_trial; passed in run 52608286875 (178 s) | Verified | Done | P0.11 |
| F228 | Critical | Verification and Reliability | A person who takes longer than 90 seconds to type the passphrase lands in a screen that nobody can leave, even when the passphrase is right: the time limit of the disk runs while the question stands | the A9 session, 0.0.1-dev.114 on an encrypted disk, 2026-12-28; answered after 95 seconds it starts with the new rules in `initrd/`. Checked 2026-12-29: test-vm.py:431-432 waits 95 seconds before the right passphrase; run 52608286875 install passed | Verified | Done | P0.6 |
| F229 | High | Product, DX and Observability | The question for the passphrase knows only the US keyboard, so a person with another one can be locked out | the A9 session: with `fr` in the start system's `vconsole.conf`, a passphrase that only a French keyboard gives opened the disk; `beonux-install` now asks for the keyboard and writes it to the EFI partition, where `beonux-keyboard.service` takes it; not run on an image yet. Checked 2026-12-29: vm_install.py:80 installs with keyboard de, test-vm.py:429-434 types with it; run 52608286875 passed | Verified | Done | P0.10 |
| F230 | High | Architecture and Features | The image installed new versions by itself. `systemd-sysupdate-update.timer` was on, and it downloads and installs 15 minutes to a few hours after a start. The website and System Settings say that a person starts an update | question of the website's session; read in systemd v263: the service runs `systemd-sysupdate update`. Now off, with a check in the image test `signin`, which has not run yet. The owner has yet to say whether this is meant. Checked 2026-12-29: 10-beonux.preset disables the timer; test-vm.py:279 checks it on the image; decided in D107 and D148 | Verified | Done | P0.8 |
| F231 | Medium | Verification and Reliability | `scripts/check-start-drivers.py` could not fail: the lists of drivers in the start system name every driver of the kernel, also those that are not there | the A9 session, start files of dev.114 and dev.117; the check now reads the names of files, and its new test fails on the old check. Checked 2026-12-29: tests/test_start_drivers.py:43-47: each gap is named, although the lists name every driver | Verified | Done | P1.38 |
| F232 | Medium | Product, DX and Observability | The first app that a person installs is not in the launcher, and has a letter instead of its picture in the Dock, until the next sign-in. The folder of Flatpak's apps does not exist when the shell starts | the A9 session, dev.117 with Chrome: with the folder made before, all is right. `beonux-first-login` now makes it; not run on an image yet. Checked 2026-12-29: beonux-first-login makes the folder; test-vm.py:281 checks it on image 194 | Verified | Done | P1.39 |
| F233 | Low | Product, DX and Observability | The first opening of the launcher after a start shows the list saved on disk, without an app installed since | the A9 session, read in `Controller.qml` and seen once; the real list now follows at once, beonux-shell 4feb24c43. Checked 2026-12-29: beonux-shell 4feb24c43 in Controller.qml: the real list follows at once; in image 194 | Verified | Done | P1.39 |
| F234 | Medium | Architecture and Features | The Caps Lock light of a keyboard that joins could stay dark: Linux sets the lights of a new keyboard itself, at times after the window manager | beonux-makiniri CI and a virtual machine under load, about one run in 15; mended in e44fbbad0, 25 runs of 25 good, and a test that fails on the old program | Verified | Done | P1.35 |
| F235 | Medium | Architecture and Features | The overview did not show windows that were put away, and their size was told as 0 by 0 | the A9 session, dev.117; mended in beonux-makiniri e44fbbad0 with a test on a real screen | Verified | Done | P1.35 |
| F236 | Medium | Product, DX and Observability | The text size in System Settings changes the shell only. No app follows it | the A9 session: `text-scaling` is nowhere in our sources; the shell now sets it for apps too, beonux-shell 7d1dd901e, and the image test looks. Checked 2026-12-29: vm_settings.py:168-171 changes the size and reads it back from the setting of apps; run 52608286875 passed. 2027-01-01: reopened. The letters of our own apps never grew, because their sizes were in pixels. Repaired, and seen by beonux-a9 on image e42d34ae at the largest size in French: Clock, Calculator, Calendar, both players, Preview and System Settings grow and cut nothing, also after a new sign-in. Not yet seen with long lists | Verified | Partial | P1.39 |
| F237 | High | Architecture and Features | Signing out can hang: Podman's restart service starts a new process while the session ends, and that process keeps the session open | The user without containers signs out successfully. In the [dev.324 disconnected guest](https://github.com/beonux/beonux-core/actions/runs/53251323895/job/164916371504), rootless Podman ran a local image and Distrobox created its container without a network card. The sign-out trial now leaves a stopped container and a running container, waits for all user processes to end, signs in again and checks both container IDs and saved data. Hosted sign-out evidence is pending. | Verified | Partial | P0.10 |
| F238 | High | Architecture and Features | A key and a disk with the same version of Beonux have partitions with the same numbers. The computer took `/usr` from the disk although it started from the key, so the installer did not offer the disk | The dev.322 stick and installed disk contained the same version. The VM checked the USB-only marker, traced the verified /usr to the USB disk and excluded the installed disk. It then repaired the encrypted disk and booted from it alone. Both the [512-byte](https://github.com/beonux/beonux-core/actions/runs/53241243995/job/164883962872) and [Secure Boot](https://github.com/beonux/beonux-core/actions/runs/53241243995/job/164883962860) trials passed. F239 covers byte-for-byte clones. | Verified | Done | P1.5 |
| F239 | Medium | Architecture and Features | A disk that is an exact copy of the key has the same numbers everywhere. Started from the key, all came from the disk, also the part for files | A9 observed the ambiguous boot twice. The installer now excludes an unmounted disk with the same partition table identifier as a mounted disk, including the writer’s final check. Native regression tests passed. The two image installation tests exercise this with a disposable target before continuing. Booting with two identical copies attached remains ambiguous. | Verified | Partial | P1.5 |
| F240 | Medium | Architecture and Features | After a second screen went and came back, the first showed an empty workspace although a window was open there | the A9 session, dev.117; mended in beonux-makiniri 34d69bf2b with a test that fails without it | Verified | Done | P1.35 |
| F241 | Medium | Architecture and Features | A new window opened on the screen of the pointer, and without the keyboard when another screen was in use | the A9 session, dev.117; mended in beonux-makiniri 34d69bf2b with a test on a real screen | Verified | Done | P1.35 |
| F242 | Low | Product, DX and Observability | No key moved a window to another screen | the A9 session; now Super, Control and the left or right arrow. Checked 2026-12-29: vm_screens.py:79 expect_taken moves a window with Control and the arrows; screens passed in run 52608286875 | Verified | Done | P1.35 |
| F243 | High | Architecture and Features | The installer could not make a start partition: `systemd-repart` needs `mkfs.vfat`, which the image does not have | CI run 52297819379; the partition is copied by blocks now, tried by the A9 session on dev.117 with exit status 0 at every step. Checked 2026-12-29: test-vm.py:420 installs and starts from the disk; run 52608286875 install passed | Verified | Done | P1.25 |
| F244 | High | Security and Supply Chain | A copied start partition would give every computer made from one key the same `random-seed` and `boot-secret-mixin` | the A9 session, dev.117; both are deleted on the disk, and the image test compares them. Checked 2026-12-29: vm_install.py:97 compares the secrets of key and disk; run 52608286875 install passed | Verified | Done | P1.25 |
| F245 | Medium | Product, DX and Observability | The launcher asked `dsearch` for files, a program that the image does not have, so it never found one | `quickshell/Services/DSearchService.qml` before beonux-shell 9b33626c0; it asks beonux-search now. Checked 2026-12-29: found-files.test.mjs:28; files-open.png of image 194 shows walnut.txt in the launcher | Read | Done | P0.21 |
| F246 | Medium | Product, DX and Observability | The text size still did not reach the apps: the setting read `isGreeterMode`, a name that left the shell with its start screen | CI runs 52301364993 and 52302861767, sign-in test; removed in beonux-shell 1603848c7. Checked 2026-12-29: vm_settings.py:168-171 on image 194; update-notice.test.mjs:24 refuses isGreeterMode | Verified | Done | P1.34 |
| F247 | High | Architecture and Features | After an installation that ended well, the computer did not start from the new disk but went on to the network: nobody told the firmware of the disk, and it put it last in its list | CI runs 52301364993, 52302861767 and 52304683855; the cause found by the A9 session, which saw the disk start once `bootctl install` had entered it. For Secure Boot (P0.7) the start program in `/usr` must be the signed one, because this step copies it. Checked 2026-12-29: plan.rs:283 tells the firmware last; the installed disk starts without the key in run 52608286875 | Verified | Done | P1.5 |
| F248 | Medium | Product, DX and Observability | Nobody was told that an update is ready: the notice was off | `updaterNotify` in `SettingsSpec.js`; on since beonux-shell 1603848c7. Checked 2026-12-29: SettingsSpec.js:1903 updaterNotify is true; update-notice.test.mjs:18; in image 194 | Read | Done | P1.40 |
| F249 | Medium | Product, DX and Observability | In the launcher the question mark belonged to the search of settings, so Beonux AI was never asked | the A9 session, dev.126; it belongs to Beonux AI alone since beonux-shell 6dd4d36c2. Checked 2026-12-29: beonux-shell 6dd4d36c2; plugin.json:12 of beonux-ai has the question mark; in image 194 | Verified | Done | P0.21 |
| F250 | Medium | Product, DX and Observability | In the overview no key reached a window that was put away, and the cards behind the workspaces stayed dark in light mode | the A9 session, dev.126; mended in beonux-makiniri c5aa6534e and beonux-shell 0b613f31e, the keys seen on a virtual screen. Checked 2026-12-29: beonux-makiniri overview_test.py:123 (keys); beonux-shell 0b613f31e sets the colour of the overview; in image 194 | Verified | Done | P1.35 |
| F251 | Low | Product, DX and Observability | The first window of Chrome, its terms of service, has a plain picture in the Dock: Chrome gives that window no name | the A9 session, dev.126; `/proc/PID/cgroup` names the app of a Flatpak window. The window manager now takes the name from there; proven with a stand-in in such a unit, not yet with Chrome. Checked 2026-12-29: beonux-makiniri programs_test.py:64 names a window by its Flatpak unit, with a stand-in. Left: See the first window of the real Chrome with its picture in the Dock | Verified | Partial | P1.35 |
| F252 | High | Security and Supply Chain | The switch for private lookups (D105) was never shown: its text was missing from the list of settings, and the page leaves such a row out without a word | `src/core/src/settings.rs` in beonux-settings before 598dce0f4; a test there now compares the pages with the list. Seen on 0.0.1-dev.139 by the A9 session: off, the router is asked; on, only 1.1.1.1 on port 853; it survives a restart. A network that blocks port 853 was not tried | Verified | Done | P1.34 |
| F253 | Medium | Product, DX and Observability | After each sign-in Beonux AI answered from its built-in list for some seconds, because the model was still being read into memory | the A9 session, with the real model; the question waits since beonux-ai 2fb7c7bd7. Checked 2026-12-29: beonux-ai tests/test_assist.py:280 waits while the model is loaded; in image 194 | Verified | Done | P0.21 |
| F254 | Medium | Architecture and Features | The model takes 1.9 GB of memory from sign-in on, also when nobody asks. It was 2.7 GB before beonux-ai 2fb7c7bd7, and five minutes after the last question it is 79 MB now | the A9 session, one run each; 79 MB asleep, 5.2 s to wake with the file cached. Checked 2026-12-29: beonux-ai.service has --sleep-idle-seconds 300 and starts at sign-in. Left: After sign-in the model still takes 1.9 GB for five minutes, also when nobody asks | Verified | Partial | P1.26 |
| F255 | High | Architecture and Features | No call could show a screen: requests went to the portal of GNOME, which speaks only to the window manager of GNOME | beonux-portals.conf before beonux-makiniri 8ac377e1c. In a container, `xdg-desktop-portal-wlr` 0.9.0 and PipeWire received a screen and a single window from ours, 2026-12-28; not yet tried in a real call. Checked 2026-12-29: beonux-makiniri share_test.py:58, :75; vm_settings.py:289 on image 194; the A9 had a real Chrome call on dev.142 (F267) | Verified | Done | P1.35, P1.40 |
| F256 | Medium | Product, DX and Observability | The installer spoke only English, and the installed system forgot the language that was chosen on the USB key | the texts were written in `cli/beonux-install/src`; the new system got its settings from the image alone, 2026-12-28. Now French from the reader of texts of System Settings; a test fails for a text without French; the disk keeps the language, tested on the next image. Checked 2026-12-29: words.rs:65 and :102 French tests; test-vm.py:436 finds fr_FR on the new disk; run 52608286875 passed | Verified | Done | P1.5, P1.40 |
| F257 | High | Security and Supply Chain | A person with a keyboard that is not a US one was locked out of the disk they had just encrypted: the installer asked for the keyboard but went on reading the old one, and the start screen reads the chosen one | the A9 session with real keys on 0.0.1-dev.139: "de" chosen, the same keys refused at the start. Now the chosen layout is in use before the question for the passphrase (beonux-makiniri 6ed2d1a58), and the sign-in test types with a German layout; to be seen on the next image. Checked 2026-12-29: vm_settings.py:271 types with a German layout at once; test-vm.py:429 at the start; run 52608286875 passed | Verified | Done | P0.6, P1.5 |
| F258 | High | Verification and Reliability | An installation that had written the whole disk ended with "The disk is not ready", because `ls` on the start partition of the USB key failed without a word | the A9 session, once in two runs on 0.0.1-dev.139; no failure in 600 repeats. The step only serves the key, so it can no longer stop the disk, and a program that ends without a word is named with its signal. The cause is not known. Checked 2026-12-29: install_tests.rs:288 a_key_that_stays_read_only_does_not_stop_the_disk. Left: The cause of the silent end of ls is not known | Verified | Partial | P1.5 |
| F259 | Low | Product, DX and Observability | The installer ended after one wrong answer for the disk, asked when there was only one, lay under the welcome, had two prompts for the password in one line, and had a grey picture | the A9 session on 0.0.1-dev.139, 2026-12-28; all five changed, to be seen on the next image. Checked 2026-12-29: install_tests.rs:262, :368; test_install_words.py:133; beonux-icons b43f9442; test-vm.py:246 sees Welcome go when an app opens | Verified | Done | P1.5 |
| F260 | Medium | Product, DX and Observability | The tile of Neovim held a picture of 128 pixels, the only one among 21,410 icon files of the image. It blurs when it is drawn larger | the owner's rule of 2026-12-28 that all icons are vector graphics; every file of both themes of 0.0.1 in run 52317264634 read. Neovim has our drawing of a text editor now, and an icon made of pixels stops the build of the image. An app that a person installs brings its own icon; the shell takes its drawing, or its largest picture. Checked 2026-12-29: tests/test_plate_icons.py:80 and :99: a picture of pixels stops the build; image 194 was built with it | Verified | Done | P1.5 |
| F261 | Medium | Product, DX and Observability | System Settings said that the computer is up to date before anything was released, opened a page at its top when a setting of it was found, did not move with Page Down or End on such a page, squeezed the line about the version, and asked for a password with a sentence of the system | the A9 session on 0.0.1-dev.139, 2026-12-28; all five changed with tests, the page seen in pictures at 1165 by 720; to be seen on the next image. The time zone keeps the system's sentence for a person who is no administrator. Checked 2026-12-29: computer.rs:157 No updates yet, window.rs:299 Page Down, both with tests or in image 194. Left: For a person who is no administrator the time zone asks with a sentence of the system | Verified | Partial | P1.5 |
| F262 | Medium | Product, DX and Observability | The question for a password grew after a wrong one and lay outside its frame: the window manager read the size of such a window only when it opened | the A9 session on 0.0.1-dev.139, 2026-12-28; the test `test_a_window_of_one_size_may_change_it` in beonux-makiniri failed before the repair and passes after it. Checked 2026-12-29: beonux-makiniri dock_test.py:120 test_a_window_of_one_size_may_change_it; in image 194 | Verified | Done | P1.36 |
| F263 | Low | Product, DX and Observability | The cards of the overview stayed dark in light mode. In French the launcher said "Choose", sizes read "4.0 GB", and "reseau" found a setting before the page of that name | the A9 session on 0.0.1-dev.139, 2026-12-28; all four changed with tests, to be seen on the next image. Checked 2026-12-29: overview colour in beonux-shell 0b613f31e; search.rs:279 finds reseau first. Left: not checked: the French word for Choose and the comma in sizes on an image | Verified | Partial | P1.5 |
| F264 | High | Security and Supply Chain | After a choice from a list, the first letter typed into the window that opened next went to the window below. For a password it meant a refusal, and one letter of it in another program | the A9 session on 0.0.1-dev.139 and dev.142, 2026-12-28, three times out of three. A closed menu kept the keyboard until the next key. `test_the_first_letter_after_a_menu_is_not_lost` in beonux-makiniri failed before the repair, with the letter in the first window, and passes after it. Checked 2026-12-29: beonux-makiniri dock_test.py:136 test_the_first_letter_after_a_menu_is_not_lost; in image 194 | Verified | Done | P1.36 |
| F265 | High | Product, DX and Observability | After three wrong passwords the account is locked for ten minutes, and the sign-in screen refused the right password without a reason | the A9 session on 0.0.1-dev.139 and dev.142, 2026-12-28. The sign-in screen and the question for a password say it now, with the minutes that are left; to be seen on the next image. It is five tries now (`faillock.conf`), and the owner may still choose another number. Checked 2026-12-29: test_default_apps.py:167 (five tries) and :173 (the lock is said, with minutes); in image 194 | Verified | Done | P1.5 |
| F266 | Low | Verification and Reliability | The test of the installed disk pressed a key while the start program came up. That opens its menu, which waits for ever, and the test could fail by chance | the A9 session on 0.0.1-dev.146, 2026-12-28: with no key pressed, three of three starts asked for the passphrase. The test now waits for the start screen. A person who holds a key there sees the menu too, and Return goes on | Verified | Done | P0.6 |
| F267 | High | Security and Supply Chain | Nothing in the bar said that the screen was shared: the bar asked the window manager for its own recordings, and calls go another way | the A9 session, a real call from Chrome on 0.0.1-dev.142, 2026-12-28. The bar and the lock screen now use the state that keeps alerts quiet meanwhile; not yet seen on an image. Checked 2026-12-29: beonux-shell d7e6c8fd7e changes bar and lock screen; in image 194; no test reads the sign. 2026-12-31: beonux-a9 saw the sign in the bar and on the lock screen while the screen was shared, on image 96bdd56 | Verified | Done | P1.35 |
| F268 | Low | Product, DX and Observability | A browser asks for a window twice, and the question said only "Home" for a window of Files and had a letter for Chrome's picture | the same call. The question now says "Files: Home" with the app's picture, and the window chosen in the last minute comes first and says so. Two windows of one title are told apart by their workspace and place since 29 December. Open: Chrome's own notice is in the list, and its preview of a window that stands still is empty. Checked 2026-12-29: windows.rs tests two_windows_of_one_name; share_test.py:96 sends a still window again. Left: not checked: whether the notice of Chrome itself is still in the list of windows | Verified | Partial | P1.35 |
| F269 | Low | Product, DX and Observability | Two devices at home cannot connect straight to each other by names that end in .local. The firewall has no rule for UDP 5353, probably the cause | the same call; with the address in place of the name it connects. Calls through a server do not need it. A change of the firewall is the owner's. Checked 2026-12-29: etc/nftables.conf has no rule for UDP 5353. Left: The owner decides whether the firewall lets names that end in .local through | Inferred | Open | P1.35 |
| F270 | High | Product, DX and Observability | A window that stands still arrives as nothing when it is shared: one picture comes in the first 60 ms, and the next only when the window changes | the A9 session, Chrome on 0.0.1-dev.154, 2026-12-28; reproduced: `share_test.py` asked for four pictures and got one; beonux-makiniri 59d80a9f4 sends the same picture again after a second | Verified | Done | P1.35 |
| F271 | Medium | Product, DX and Observability | The dock shows Chrome twice while it runs, the launcher's search for files never offers itself because a code for a phone answers every word, and the welcome lies over every window that opens after it | the same session; beonux-shell d0312aa64: the dock reads the names of windows from the entry of the app, the code answers only `qr`, a long first search says so, and the welcome goes when an app opens. Checked 2026-12-29: dock-model.test.mjs:60, found-files.test.mjs:69, :77, :84; test-vm.py:246 sees the welcome go on image 194 | Read | Done | P1.40 |
| F272 | Medium | Security and Supply Chain | Private lookups on a network that blocks port 853 leave the computer without names, and nothing says so | the same session; beonux-settings: switching it on asks for one name and goes back when the network blocks it; a network that blocks it later is still open. Checked 2026-12-29: names.rs:81 a_network_that_blocks_them; blocked later: private-lookups.test.mjs:32, :39 | Read | Done | P1.40 |
| F273 | Low | Product, DX and Observability | In French a key repeated "40 a seconde", and "Every 5 minutes" stayed English: a shorter text with a gap answered before their own | a picture of the page, 2026-12-28; beonux-settings 89e7716cb, whose test tries every such text | Verified | Done | P1.41 |
| F274 | High | Security and Supply Chain | A new password of one letter was accepted at the first sign-in and in System Settings: no rule asked for a length | the A9 session, measured on 0.0.1-dev.154, 2026-12-28; `pam_pwquality` with 8 characters in `pwquality.conf.d/beonux.conf`, and the sign-in image test types a short one. Checked 2026-12-29: test-vm.py:182 (too short is refused) and :214 passwd; run 52608286875 signin passed | Read | Done | P1.40 |
| F275 | High | Verification and Reliability | Control and C, or closing its window, ended the installer in the middle of writing. The disk was half written and nothing said so | the A9 session on 0.0.1-dev.163, 2026-12-28; the disk is written in a unit of the system since beonux-core 48f1dfd1d, and the install image test closes the window meanwhile and installs again | Verified | Done | P1.5 |
| F276 | High | Product, DX and Observability | Beonux AI never started in images built after 14:11 on 28 December: the condition in its service held a comment, which systemd read as part of the path | `beonux-ai.service`, repaired the same evening; a test reads the whole line | Verified | Done | P1.40 |
| F277 | High | Product, DX and Observability | The launcher left out nearly every answer of Beonux AI, because it keeps only rows that hold the words that were typed, and it was never told that an answer had come | a trace on the virtual screen, 2026-12-28; beonux-ai d1c654621 and beonux-shell 4fbe54fe0; not yet seen on an image. Checked 2026-12-29: vm_settings.py:146 looks for the assistant in the launcher on image 194; beonux-ai test_assist.py:575 | Verified | Done | P1.40 |
| F278 | Medium | Product, DX and Observability | Beonux AI answered "I do not know" to 27 of 50 everyday questions, and before that invented menus and promised that nothing is sent | the A9 session on 0.0.1-dev.163, 2026-12-28; beonux-ai 31bac3470 answers from a sheet of facts, with the 24 questions as a test. Checked 2026-12-29: vm_settings.py:144 expect_help on image 194; test_assist.py:144, :179, :241 | Read | Done | P1.40 |
| F279 | Medium | Security and Supply Chain | The store asks usebazaar.org when it opens. No page of ours named that server | the A9 session on 0.0.1-dev.163, 2026-12-28, from a recording of the network; the address is fixed in the program and has no setting; Beonux AI names it since beonux-ai d299233d3, the privacy page has to follow. Checked 2026-12-29: beonux-ai help.json names usebazaar.org; content/privacy.md on night/2026-12-29 of beonux.github.io too. Left: The owner approves the privacy page and it goes live | Read | Partial | P1.40 |
| F280 | Medium | Product, DX and Observability | A touch on any part of a Qt window opened the keyboard of the screen, and it did not come back in a field after it was closed | the virtual screen; beonux-makiniri 0b21fda64 opens it only for a field that is in use | Verified | Done | P1.42 |
| F281 | Medium | Product, DX and Observability | Controls smaller than a finger: rows of menus, the parts of the launcher, sliders, switches and lists of System Settings, buttons of GTK apps | measured on the virtual screen, 2026-12-28; they are 44 high now. The bar (33), the workspaces (26 by 12) and the window's pill (34 to 42) wait for the study of D89. Checked 2026-12-29: touch-room.test.mjs; plan P1.42: launcher, menus, settings, Dock are 44 high. Left: The bar (34), the workspace dots and the pill stay small until the study after 0.0.1 (D141) | Verified | Partial | P1.42 |
| F282 | Low | Product, DX and Observability | On a screen with the keyboard open the clock's panel lay over the bar, and the launcher and a field for a task lay under the keyboard | the virtual screen; beonux-shell 558468bf3 | Verified | Done | P1.42 |
| F283 | Medium | Product, DX and Observability | 75 French texts of the shell were empty and the test counted them as translated | beonux-shell 558468bf3; the test refuses empty ones, and failed on the old file | Verified | Done | P1.32 |
| F284 | Medium | Product, DX and Observability | With two people the sign-in screen did not say whose password it wants. It also offered an automatic sign-in that did nothing, to anyone who stood there | the A9 session on 0.0.1-dev.163, 2026-12-28, tried three times; `people.patch` of dux-greeter, seen on the virtual screen. Checked 2026-12-29: test_default_apps.py:100 names who signs in; people.patch of dux-greeter; in image 194 | Verified | Done | P1.40 |
| F285 | Low | Product, DX and Observability | Zoë got the name "zo" to sign in with, the first password of a new person needed only 6 characters, and the line with one's own name in System Settings did nothing | the A9 session on 0.0.1-dev.163, 2026-12-28; beonux-settings 90b7673f1 | Verified | Done | P1.34 |
| F286 | Low | Product, DX and Observability | The first apps that a person installed were missing from the launcher until the next start: the folder for them did not exist when the shell started | the A9 session on 0.0.1-dev.162, 2026-12-28; `tmpfiles.d/beonux-apps.conf` in beonux-core 48f1dfd1d. Checked 2026-12-29: usr/lib/tmpfiles.d/beonux-apps.conf; test-vm.py:281 checks both folders on image 194 | Read | Done | P1.40 |
| F287 | Low | Product, DX and Observability | Letters came twice on a busy computer, because a key repeated after 250 ms | the A9 session on 0.0.1-dev.162, 2026-12-28; 400 ms since beonux-core 48f1dfd1d. Checked 2026-12-29: niri/config.kdl:7 repeat-delay 400 | Read | Done | P1.41 |
| F288 | Medium | Performance and Resources | The first stage of the start unpacked 19,829 files of documentation, and the rules of AppArmor were translated at every start | four starts each on a quiet computer: 13.3 to 13.8 s to the sign-in screen on 0.0.1-dev.161, 12.1 to 12.5 s on dev.162 | Verified | Done | P1.26 |
| F289 | Medium | Performance and Resources | A laptop on battery never turns its screen off and never sleeps by itself: both are "Never". It locks after 5 minutes | `dms/settings.json` set only the lock, and the defaults of `SettingsSpec.js` are 0; the screen goes off after 5 minutes and the computer sleeps after 15 now (D123), with a test. Only a real laptop can show it. Checked 2026-12-29: settings.json:35-37 (300, 300, 900 seconds); test_default_apps.py:132. Left: See it on a real laptop on battery | Verified | Partial | P1.39 |
| F290 | Low | Product, DX and Observability | The accessibility choices were saved in a folder "Unknown Organization", the picture tool was light blue, buttons that cannot be used looked like others, and the Sound page had English words in French | the A9 session on 0.0.1-dev.163, 2026-12-28; beonux-shell 23bc795b8 and beonux-settings b7d6216cf | Verified | Done | P1.32 |
| F291 | Low | Architecture and Features | beonux-settings holds about 20 files that differ from the copies in beonux-core, and about 20 that exist only there. The image takes only those of beonux-core | a comparison of the two folders, 2026-12-28; they go (D131). beonux-iso takes its live system from this repository now; its staging was run with the real folders on 2026-12-29, and six files compared equal. On the same day 80 files left beonux-settings (D135), and `tests/test_system_files.py` checks the files of the image instead of the copies: 14 spoiled files were each found | Verified | Done | P1.20 |
| F292 | High | Product, DX and Observability | Super with S, Z, A, F and X did nothing in the text editor on image 164: the window manager let only the keys of a terminal through, and the editor runs in one | the sign-in image test failed at the saving twice, CI run 52411047504; repaired in beonux-makiniri, with a unit test that failed before, and `kitty.conf` keeps the five from every other program; image 165 passed the test, and the A9 tried all five in the editor and in a plain terminal | Verified | Done | P1.41 |
| F293 | High | Product, DX and Observability | What a person types right after Super and Space went to the window in use, and the first letters were lost to the launcher | reproduced on the virtual screen; `linux/tests/early_test.py` in beonux-makiniri failed before; the letters wait for the first picture of the launcher and 50 ms more, because Qt drops keys until its question is answered; with the real launcher "sett", typed at once, stands in the field; tried by hand on 0.0.1-dev.166: 148 of 149 openings right, also with twelve programs on four processors | Verified | Done | P1.41 |
| F294 | High | Product, DX and Observability | The launcher on image 165 never offers Beonux AI: the shell looked for plugins in two folders where the image has none, and would have left the assistant off | the A9 on 0.0.1-dev.165, `plugins list` says "No plugins available"; repaired in beonux-shell, and the sign-in image test asks for "beonuxAI [loaded]"; seen on 0.0.1-dev.166 for a new account, by finger | Verified | Done | P1.41 |
| F295 | Low | Product, DX and Observability | After an installation whose window was closed, Control and C at the next password question says that Beonux is installed, although that run did nothing; and nothing says that the recovery key of the first was never confirmed | the A9 on 0.0.1-dev.165, English and French; both sentences repaired, with tests that failed before. Checked 2026-12-29: install_tests.rs:395; tests/test_install_words.py:156 in French | Verified | Done | P1.41 |
| F296 | Medium | Performance and Resources | About 280 MB of "used" in `free -m` are pages that the kernel keeps free for itself and counts as used | the A9 on 0.0.1-dev.163 with 4 GB: 826 MB with the setting of today, 713 and 545 with smaller reserves, while the programs stay at 218 to 220 MB; with 8 GB the same picture. The smaller reserves made waits no shorter (54 to 64 ms against 43 to 56), so the setting stays. Another allocator for the shell was tried in three forms and saves nothing (134 to 137 MB as today, 154 to 175 with jemalloc). How the 500 MB of D47 are counted is the owner's to say. Checked 2026-12-29: the owner decided in D128: the 280 MB of the kernel do not count in the 500 MB | Verified | Done | P1.24 |
| F297 | Medium | Product, DX and Observability | A WebP picture as wallpaper shows a substitute with the logo on it: the image has no reader for WebP in the shell | the A9 on 0.0.1-dev.165. System Settings keeps a copy as PNG now, and the shell offers only what it can draw. Seen on 0.0.1-dev.168, as wallpaper and as lock picture | Verified | Done | P1.32 |
| F298 | Medium | Product, DX and Observability | A finger could choose the area of a picture of the screen, but not take it or cancel: both needed a key | reading the code, 2026-12-29. The entries of the bar can be pressed now, tried on a virtual screen with a touch device, and by touch on 0.0.1-dev.170 | Verified | Done | P1.42 |
| F299 | Low | Product, DX and Observability | Once in 149 openings of the launcher on a busy computer, the last letter was written fourteen times | the A9 session on 0.0.1-dev.166, not seen again in 170 tries; reading the code shows no way to lose a release, and the time of that release was not measured. Checked 2026-12-29: no commit or test about it; only seen once in 149 openings. Left: Find out why one letter came fourteen times | Verified | Open | P1.41 |
| F300 | Medium | Product, DX and Observability | "Search Everywhere" in Files finds nothing, and its button for the search settings shows an error of the message bus: no index service runs. Searching inside a folder works | the A9 session on 0.0.1-dev.166; the button, its key and its line in the list of shortcuts are taken out when the image is built (D124), tried on Files 51.2; to be seen on the next image; gone on 0.0.1-dev.176 in the window of Files, in the window that chooses a file and in the list of shortcuts (A9 session) | Verified | Done | P1.41 |
| F301 | High | Product, DX and Observability | The installer asked "[sudo: Mot de passe : ] Password:", because sudo-rs adds its own words around any other, and after three wrong passwords nobody said that nothing was changed | the A9 session on 0.0.1-dev.168 with the real sudo-rs 0.2.16. Our own question goes through sudo's pipe now; tested on a terminal with a stand-in for sudo, and with the real one on 0.0.1-dev.170 | Verified | Done | P1.41 |
| F302 | Medium | Product, DX and Observability | After a tap that chose nothing, the bar of the picture tool was gone; a tap never chose a window of an app; and nothing without a keyboard started the tool | the A9 session on 0.0.1-dev.168 by finger alone. Repaired in beonux-shell and beonux-makiniri, with tests that failed before; the tap on a window was seen on 0.0.1-dev.170 | Verified | Done | P1.42 |
| F303 | Medium | Product, DX and Observability | The tiles of the control centre showed a symbol only, and their name when a pointer stood on them | pictures of the shell on the virtual screen, 2026-12-29. Each tile has its name on it, and the Edit button has a pencil in place of two windows | Verified | Done | P1.42 |
| F304 | Medium | Product, DX and Observability | In the window that asks for a file the lines were 23 high, too small for a finger, and it opened at "Recent", which is empty on a new computer | the A9 session on 0.0.1-dev.168, and measured in GTK 3: 24 before, 44 with the sheet for touch screens. It opens in the home folder | Verified | Done | P1.42 |
| F305 | Low | Product, DX and Observability | The icons of the Dock took a finger on 39 points and the sliders on 36, though there was room for 44 | a script that lists every part that can be pressed with its size, 2026-12-29. Both are 44 after the first touch | Verified | Done | P1.42 |
| F306 | Low | Performance and Resources | After signing out and in again makiniri holds 113 to 127 MB (PSS), above the 80 MB of the launch: the kernel gathers libLLVM into huge pages. After a fresh start it holds 59.9 MB, two minutes later 29. Its own memory is 15.2 to 15.6 MB, below the 25 MB | the A9 session on 0.0.1-dev.169, drawing without a graphics card; frosted glass on or off makes no difference to it. The kernel line said `transparent_hugepage=always`. With `madvise` the second to fourth sessions hold 58.8 to 58.9 MB, with `always` 114.4 to 120.5; a fresh start holds 55.6 to 59.9 with both | Verified | Done | P1.24 |
| F307 | High | Product, DX and Observability | A tap on an app in the launcher opened its menu and did not start it; a tap on a tab could close it. Qt gives a finger to a handler of the right button too, and nine of them did not say that they are for the mouse | the A9 session on 0.0.1-dev.170, 7 of 7 taps; repeated on the virtual screen, where the app starts now. The test goes through the whole shell as it is built and failed before | Verified | Done | P1.42 |
| F308 | Medium | Product, DX and Observability | On a busy computer a short tap counted as a long one: makiniri measured when it handled the finger, not when it happened | the virtual screen, with makiniri stopped for a moment in the middle of a tap; failed before | Verified | Done | P1.42 |
| F309 | Medium | Product, DX and Observability | The keyboard of the screen rose into the picture that a person took from the control centre, because the window behind came back into use | the A9 session on 0.0.1-dev.170; the finger must have been in that window now, with a test that failed before. Seen on 0.0.1-dev.172 | Verified | Done | P1.42 |
| F310 | Medium | Product, DX and Observability | After choosing another keyboard and closing the question for the password, System Settings said that nothing was changed, while the session had the new keyboard and the sign-in screen the old one | the A9 session on 0.0.1-dev.170; the page says both now. Seen on 0.0.1-dev.172 | Verified | Done | P0.10 |
| F311 | Low | Product, DX and Observability | In French the percent sign stands without the space before it in the shell, in more than 70 places (the degrees have theirs now); and the cities of the time zones have their English names | the A9 session on 0.0.1-dev.170. Checked 2026-12-29: 85 places in quickshell still write a number and "%" without a space; London has its French name. 2027-01-01: the panels take the sign from one place, with its space. Left: French names for all cities. 2027-01-01: 109 places have their French names and are found by either | Verified | Done | P1.32 |
| F312 | Low | Product, DX and Observability | The installer took "yes" for a no when it asked whether the letters came out right, and began again without a word | the A9 session on 0.0.1-dev.171; repaired with a test that failed before | Verified | Done | P1.41 |
| F313 | Medium | Product, DX and Observability | Asked "What does Beonux send?" or "Is Beonux private?", the assistant did not know | the A9 session on 0.0.1-dev.171; eight questions in two languages are a test now | Verified | Done | P1.32 |
| F314 | Medium | Product, DX and Observability | In the light look the prompt of the terminal stood at 1.6 to 2.1 to 1 on its ground, and seven of its colours below 7 to 1; one in the dark look | the A9 session on 0.0.1-dev.171, calculated again here. A test calculates every colour of both looks, and every text of Neovim's default look, of which some stood at 2.3 to 6.7 | Verified | Done | P1.5 |
| F315 | Medium | Product, DX and Observability | The French text for what a temperature feels like ended in °C also for a person who reads Fahrenheit | reading the texts, 2026-12-29; it has the bare degree now, with a test that failed before | Verified | Done | P1.32 |
| F316 | High | Security and Supply Chain | Return in an empty password field counted as a wrong password, at the sign-in screen and on the lock screen. Five of them locked the account for ten minutes, and then the right password was refused too | the A9 session on 0.0.1-dev.174 (`faillock` listed them). With a stand-in for greetd the old sign-in screen sent four empty answers for four empty Returns, the new one none. The window that asks for an administrator had the same fault. Tests failed before; to be seen on the next image; on 0.0.1-dev.176 empty Returns count nowhere, one wrong password counts once, and five still lock (A9 session) | Verified | Done | P1.41 |
| F317 | Medium | Product, DX and Observability | With two people the list at the sign-in screen could not be used by keyboard | the A9 session on 0.0.1-dev.174. The arrows, Tab, Return and Escape work in it now, and Shift and Tab goes back to it from the password; tried on a virtual screen, to be seen on the next image; seen on 0.0.1-dev.176 with two accounts (A9 session) | Verified | Done | P1.41 |
| F318 | Low | Product, DX and Observability | An open page Displays does not notice a screen that is plugged in or out; opened again it is right. After a change of place both screens say "Right of" while the question is open | the A9 session on 0.0.1-dev.174. beonux-settings `f4b4e80d`: the page listens for screens, and shows the new places behind the question, which was seen on a virtual screen. On image 205 a second screen was plugged in while the page was open, and it showed both within seconds (`displays-one.png`, `displays-two.png`) | Verified | Done | P1.41 |
| F319 | Low | Product, DX and Observability | On a French system the passphrase of the disk is asked for in English, the second field for a new password is cut ("Nouveau mot de pass…"), and "Input Volume Slider" is cut in the control centre's list | the A9 session on 0.0.1-dev.173 and 174. Checked 2026-12-29: control centre names have two lines since beonux-shell 103523cf48. Left: The passphrase screen speaks only English (beonux.script:196), and the long French text of the second field | Verified | Partial | P1.41 |
| F320 | Medium | Verification and Reliability | Two checks that run only for a pull request had failed unseen: the fuzzing build of this repository, because the part of System Settings that the installer uses asked for Rust 1.92, and the Nix build of the shell, whose checksum of the Go modules was old | CI runs 52478881910 and 52479119055. That part passes its 126 tests on Rust 1.89 and says so now; the checksum is the one that the build calculated; both runs passed on 2026-12-29: 52483695989 and 52483679947 | Verified | Done | P1.31 |
| F321 | Low | Product, DX and Observability | At the sign-in screen Tab alone did not reach the list of people, only Shift and Tab, and the row "Not listed?" was 40 high instead of 44 | the A9 session on 0.0.1-dev.176; on a virtual screen Tab goes from the password to the keyboard button and to the list now, and the row is 44 high. Seen on image 178 with three accounts. With one account Tab stopped at the keyboard button, and Escape did nothing in the field after "Not listed?"; both work on a virtual screen now, and Tab also reaches the return button; to be seen on an image. Checked 2026-12-29: test_default_apps.py:150 and :157 (keys.patch of dux-greeter); in image 194 | Verified | Done | P1.41 |
| F322 | Low | Product, DX and Observability | The names of the 14 special keys of the keyboard for fingers were filed the wrong way round, so a French screen reader said "Backspace" and "Space" in English. Seven words had two French forms | the check of beonux-i18n and `I18n.qml`; a test holds the names now, and beonux-i18n 94cb00f checks four tables on GitHub; run here, none has anything to repair. Checked 2026-12-29: beonux-shell french.test.mjs:34 holds the names of the keys | Verified | Done | P1.41 |
| F323 | Low | Architecture and Features | The README of beonux-settings says that the image supplies its files. About 13 of them, for speed, sound, private DNS and logs, are in no image and were never measured on one | a comparison of the two folders and a search of this repository, 2026-12-29; they are gone, and the README says what the repository holds (D135). One that a measurement asks for can come back from the history | Verified | Done | P1.20 |
| F324 | Low | Product, DX and Observability | The page Wallpaper read the picture once, when it was opened. With the page open, a change of the look or from another program left the old picture and the old mark | the A9 session on 0.0.1-dev.177 and the pictures of its sign-in test; the page watches the shell's file while it is seen. On a virtual screen the picture and the mark followed two changes, 2026-12-29. To be seen on the next image | Verified | Done | P1.5 |
| F325 | Medium | Performance and Resources | niri 26.04 loses graphics memory while the screen is locked and dark, and Dux Shell has three open reports of it (4259, 4705, 4756). makiniri takes in no picture and asks no program for one while no screen is lit, so by its code it does not | reading `linux/src/draw.rs`, 2026-12-29; to be measured on the next image, locked and dark for an hour. Checked 2026-12-29: only the code was read; no measurement in the plan or in CI. Left: Measure graphics memory while locked and dark for an hour | Read | Open | P1.26 |
| F326 | Medium | Security and Supply Chain | Any signed-in person can stop polkit 128 with one question about a session. It starts again with the next question, but that one is answered with no and without a window. Nothing is allowed that should not be. No code of ours asks such a question | the A9 session in a virtual machine with image 0.0.1-dev.177, 2026-12-29; repaired by polkit in commit d3bf0fdc04 of 2026-11-23, in no release yet. Take the first package that has it | Verified | Blocked | P1.41 |
| F327 | High | Security and Supply Chain | A password window that is cancelled, or ends by itself, counts as a wrong password. Five of them lock the account for ten minutes, so any program that asks can lock a person out | the A9 session on 0.0.1-dev.177, 2026-12-29: five entries of polkit-1 in faillock after five windows, no password typed. One word in `/etc/pam.d/system-auth` (`authtok_err=die`) repairs it, tried there: closed windows, Control and D at sudo and a change of the screen count 0, a wrong password still counts, and five still lock. The image build writes it and stops when the package changes that line; the sign-in image test closes five questions and gives one wrong password, to be seen on the next image ; the A9 session saw it on image 179: five closed windows left faillock empty, one wrong password one entry | Verified | Done | P1.41 |
| F328 | High | Security and Supply Chain | "Hide while sharing the screen" in System Settings did nothing, and the window Security was not kept out of a shared screen as the image asked: the window manager had no code for `block-out-from`, and the shell wrote its rule to a file that the image does not read | by reading, 2026-12-29; repaired in beonux-makiniri c0ba929, whose test on a virtual screen shares a screen with a hidden window and a hidden panel, and in beonux-shell 6836460c07, which hides the message centre and the clipboard too; seen by the A9 session on image 179 with Chrome: messages, clipboard and message centre were on the screen and not in the shared picture | Verified | Done | P1.41 |
| F329 | Medium | Security and Supply Chain | The password window is visible to the others while the screen is shared, and with the eye button the password itself | the A9 session on image 179, 2026-12-29; D142. The shell always writes a rule for it, by app and title, since beonux-shell d5476ba5f1, and beonux-makiniri 79c75b0 can follow one; the panels with a Wi-Fi password, its QR code and a Bluetooth code too. Each half has its test; to be seen together on an image, with the window of gnome-keyring, which has no rule yet ; seen on image 182 by the A9 session on 2026-12-29: password windows of polkit and the keyring stayed out of the shared picture | Verified | Done | P1.41 |
| F330 | Medium | Product, DX and Observability | The switch "Hide while sharing the screen" also spoke of pictures of the screen, where messages and the clipboard are seen | the A9 session on images 179 and 182 ; the words name only what others see, and the shortcut sign and password windows are on no picture. Checked 2026-12-29: beonux-settings notifications.rs:107-108 names only what others see | Verified | Done | P1.41 |
| F331 | Low | Product, DX and Observability | The question before sharing says "Everything on it, also alerts", which is wrong while the switch is on; the menu of a message ignores Escape and the arrows; "Mute Popups" has two capitals | the A9 session on image 179 ; the question says "Every window on it" and the menu takes the keyboard, to be seen on an image; the two capitals are upstream's in 23 languages and stay ; seen on image 182 by the A9 session on 2026-12-29: arrows, Return and Escape work in the menu | Verified | Done | P1.41 |
| F332 | Low | Product, DX and Observability | Shutting down shows lines of systemd instead of the Beonux picture, and so does the start, on a computer with a serial port: plymouth then shows text everywhere | the A9 session on images 179 and 182, 2026-12-29: with only the screen as console the picture stays. `plymouth.ignore-serial-consoles` is in the start options, by the owner's word. On image 186 the picture stays at the start, the restart and the shutdown, with a serial port and without; a real computer with such a port was not tried | Verified | Done | P1.41 |
| F333 | Medium | Product, DX and Observability | On the Wallpaper page Tab skipped the first card, so that without a pointer or a finger nobody could change the picture: a GTK list asks only its first row for a control | the A9 session on image 180, 2026-12-29. Cards ask every row now, and `beonux-system-settings check`, which the image test runs, walks every page with Tab: nine controls missed before, none after ; seen on image 182 by the A9 session on 2026-12-29: Tab goes to the back button, then to each card | Verified | Done | P1.41 |
| F334 | High | Security and Supply Chain | "Hide while sharing the screen" could show On while messages were shared: the rules were written with layout.kdl, which waits for an answer that never comes when the image does not include that file | the A9 session on image 182, 2026-12-29 ; the rules are written by themselves at every change, with tests of the rules and of the writing. Checked 2026-12-29: beonux-shell niri-private-rules.test.mjs:9 and tst_NiriPrivateRules.qml; makiniri veil_test.py:44, :134; in image 194 | Verified | Done | P1.41 |
| F335 | Medium | Product, DX and Observability | The keyring window was tiled in a large empty frame, and no key opened the menu of a message | the A9 session on image 182, 2026-12-29 ; makiniri follows `open-floating`, and the menu key and Shift+F10 open the menu. Checked 2026-12-29: niri/config.kdl:105-107 floats gcr-prompter; veil_test.py:92; message-menu.test.mjs:24 | Verified | Done | P1.41 |
| F336 | Medium | Product, DX and Observability | Names of tests and functions follow no common rule: a program finds about 120 faults in our own repositories, 125 in the websites and about 1,900 in beonux-shell, nearly all from Dux Shell | the A9 session, a count over the newest branches, 2026-12-29. Checked 2026-12-29: 13 repositories run check_names.py in make check; beonux-shell does not, 102 reports left there. 2027-01-01: the checker accepts the names that Qt asks for, and beonux-shell runs it with no fault | Verified | Done | P1.45 |
| F337 | Medium | Verification and Reliability | The gate of a finished image refused the approved Passkeys page, as the approved order did not name it; only a run of an hour and a half could notice it | run 52546004578, job ready-for-a-person, 2026-12-29 | Verified | Done | P1.37 |
| F338 | Medium | Product, DX and Observability | After a first picture, an area drawn by finger inside a window took the whole window; and in French the large picture of a screenshot was never offered, as its title was compared with the English one | the A9 session on image 185, and reading of `NotificationCard.qml`, 2026-12-29 ; beonux-shell 61897a97 and 3ead3a6f, each with a test. Checked 2026-12-29: beonux-shell 61897a97 with region_hud_test.go; message-menu.test.mjs:38 (title in every language); in image 194 | Verified | Done | P1.41 |
| F339 | Low | Product, DX and Observability | Small things a person saw: the size of a window lay on the bar with the keys, the row chosen with a key was hard to see, Enter did nothing in the search of System Settings, the buttons of the keyring window touched its border | the A9 session on image 185, 2026-12-29 ; repaired, seen in the virtual machine, not yet in an image. Checked 2026-12-29: beonux-shell 61897a97, 3ead3a6f; beonux-settings c95fbba (Enter); beonux-core 9131aeb (buttons); all in image 194 | Verified | Done | P1.41 |
| F340 | Medium | Verification and Reliability | The renaming of Go functions broke the build for distributions; a file with the tag `distro_binary` is seen by no test, only by a build of the CI | Go CI on 9011635, 2026-12-29 ; beonux-shell 6e3830c4 | Verified | Done | P1.45 |
| F341 | High | Security and Supply Chain | No update could be installed on an image with the second signature: AppArmor's own rules forbid curl to write in `/run`, so the signature never arrived. The person read that it is not right, and the image test took the same words for the refusal of a stranger | run 52569755336, job update, 2026-12-29 ; beonux-upgrade 18d2e61 fetches through a pipe, seen with the real rules in the virtual machine, and tells "did not arrive" from "not right"; the image test now asks for the program's own reason. Checked 2026-12-29: vm_second.py:33 wants two signatures; test update passed in run 52608286875 | Verified | Done | P1.44 |
| F342 | High | Verification and Reliability | plymouthd can crash as the start picture ends, and `beonux-health.service` then refuses a good system: plymouth 26.134.222 frees the keyboard of the first screen when the real graphics driver takes over, and tells nobody | run 52569755336, job trial, and reading of `ply-device-manager.c`, 2026-12-29 ; `packages/beonux-plymouthd`, with a test that fails without the repair; image run 52577653776 passed every test with it, and 20 starts of that image in the A9's virtual machine, ten without a serial port, had no fault; the report to plymouth waits for the owner. Checked 2026-12-29: packages/beonux-plymouthd with keyboard-test.c; test trial passed in runs 52577653776 and 52608286875 | Verified | Done | P1.41 |
| F343 | High | Security and Supply Chain | An imported profile of the desktop could bring a command that the clock runs on a click, and setting values were written into scripts as text | Dux Shell 644385d9, read on 2026-12-29 ; beonux-shell c58362de has the repair and its tests | Read | Done | P1.13 |
| F344 | Low | Performance and Resources | The screen is black for about 4 seconds between the start picture and the sign-in screen | the A9 session on image 186 in a virtual machine, 2026-12-29; not measured on a real computer. Checked 2026-12-29: no commit about it, no measurement of the black time. 2027-01-01, filmed by beonux-a9 in a virtual machine: 2.1 and 2.8 seconds. Keeping the last start picture did not help; the window manager shows no picture before its first window. Left: an empty picture in the colour of the start screen (0.0.2), and a real computer | Verified | Open | P1.26 |
| F345 | Medium | Product, DX and Observability | The password window did not say whose password it wants, and in French its usual sentence was English, because polkit has no French. A notification was signed "beonux", and a French screenshot had an English file name | the A9 session on image 188, 2026-12-29 ; beonux-shell 93dab819, with tests that failed before; not yet seen in an image. Checked 2026-12-29: beonux-shell password-window.test.mjs:27-45; 93dab819 is in image 194 | Verified | Done | P1.41 |
| F346 | Medium | Performance and Resources | The window of Preview left its reader running after it was closed, each time | `make window` in beonux-preview, 2026-12-29 ; f2183c2, with a test that counts the processes | Verified | Done | P1.37 |
| F347 | Medium | Security and Supply Chain | The licence texts of the libraries in the image were not all in it | `scripts/licences.py`; image run 52608286875 lists 882 parts, none without a text | Verified | Done | P1.46 |
| F348 | High | Security and Supply Chain | The source of the GPL parts is not published beside a release: 303 of 572 recipes ask for it, 0.56 GB, and 13 of those could not be collected whole | `scripts/collect-sources.py` run over image 194, 2026-12-29. On image 31468c7, 2026-12-31: 607 of 612 recipes are whole, 1.49 GB. Missing are findutils, libtool and tar (git.savannah.gnu.org did not answer), nano (its server did not answer; ftp.gnu.org has the file) and netpbm (its guide needs svn). 2027-01-01: the source of all five is collected; only the signature file of nano did not come. The release collects the source of its own packages, puts it beside the image and stops when a part lacks a file. Left: one trial of the release with it | Verified | Partial | P1.46 |
| F349 | Medium | Security and Supply Chain | The shell read hardware events with a library under the GPL, which its own licence does not allow | beonux-shell `d245e15b` reads them itself; tried with real events and nine million random messages | Verified | Done | P1.46 |
| F350 | High | Security and Supply Chain | Any program of the person could take a picture of the screen without a question | beonux-makiniri `a5ece9d`, `veil_test.py`; on image 199 the screenshot tool gets a picture and a script that starts it none | Verified | Done | P1.48 |
| F351 | Medium | Security and Supply Chain | Any program can read the clipboard without a question | `linux/src/copy.rs` in beonux-makiniri. 2026-12-30: agents see no clipboard; other programs still can | Read | Open | P1.48 |
| F352 | Medium | Product, DX and Observability | The black bars beside a film: its window kept the shape of its column and could not change its size, because floating windows were told that they had neighbours | beonux-makiniri `09079ce`, beonux-video `413a7f7`; tested on a virtual screen | Verified | Partial | P1.37 |
| F353 | Medium | Product, DX and Observability | The screen went dark during a film | beonux-shell shows the cup in the bar while a film runs; tried by the A9 session. In image 96bdd56 | Verified | Done | P1.37 |
| F354 | Medium | Product, DX and Observability | Silencing an app took three clicks | beonux-shell `3cac564a`: a bell on the message; on image 203 one click on it takes the message away and keeps the app quiet, which the test checks | Verified | Done | P1.36 |
| F355 | Medium | Product, DX and Observability | WebP and SVG pictures opened in nothing: `mimeapps.list` named programs that are not in the image | a test now asks for each name whether its program is in the image | Verified | Done | P1.37 |
| F356 | Low | Product, DX and Observability | A text file opens in Neovim, which a person who does not know it cannot leave | a text file opens in a window of the Notepad: beonux-shell `3ab3b7f1`, `org.beonux.Notepad.desktop`; `scripts/vm_text.py` opens, changes and saves one, first on image 204. The image test passes on every image since, also 96bdd56 | Verified | Done | P1.49 |
| F357 | Medium | Product, DX and Observability | Fingerprint, hotspot and calendar events have code in the shell, but not the program behind them | 2026-12-30: System Settings names neither a hotspot nor fingerprints, a test there holds that; the shell shows a hotspot only where one can be made, and its calendar shows dates and tasks and offers no events. Read in the code, not looked at on a screen. 2026-12-30: the calendar and the fingerprint come with P1.53 and P1.54 | Read | Done | P1.49 |
| F358 | Medium | Verification and Reliability | No image test locks and unlocks the screen, joins a Wi-Fi network, sleeps, or updates with a full disk | Image 203 locked the screen, refused a wrong password and unlocked with the right one. The dev.323 virtual PC entered S3 but its display and guest control port did not recover. Two more image trials check association between simulated Wi-Fi radios and a refused update with zero bytes free on the EFI partition. A 48 MiB disposable FAT fixture reached zero free bytes, preserved the old file and accepted a retry after space was released. The image trials and wake from S3 still need passing results. | Verified | Partial | P0.11 |
| F359 | Medium | Product, DX and Observability | Texts say Steam works. Its window needs X11, which Beonux does not have | `docs/IMPLEMENTATION-PLAN.md` P1.40, the website | Inferred | Open | P1.40 |
| F360 | High | Performance and Resources | One of our own kernel settings raises the memory that counts as used: by 97 MB with 4 GB and by 543 MB with 16 GB | `vm.watermark_scale_factor = 125`. Measured on image 206 with 4 GB: 845 MB in use with 125, 748 MB with the kernel's own 10, and 845 again after going back. Image 208: 844, 747 and 844. A test with a full memory had one calm and one bad round for each setting there, so it decided nothing. Image 209, four rounds each: after the first round neither setting stuttered, and that first one was with 125. So 10 is no worse in twelve rounds, and our setting is gone. Image 210 has 746 MB in use after the sign-in | Verified | Done | P1.47 |
| F361 | High | Performance and Resources | A window needs longer to open than the 0.1 s that the owner asks for | In the [five starts of dev.323](https://github.com/beonux/beonux-core/actions/runs/53247063735/job/164903752756) the median times to the first window were 0.16 s for Settings, 0.15 for Preview, 0.37 for Files and 0.19 for Terminal. Their reopen times were 0.15, 0.15, 0.26 and 0.19 s. Each still exceeds 0.10 s in the guest. A physical GPU measurement remains outstanding. | Verified | Partial | P1.47 |
| F362 | Low | Performance and Resources | Two services that nothing used ran after sign-in, systemd-homed and systemd-nsresourced | switched off; image 198 signs in and adds an account without them | Verified | Done | P1.47 |
| F363 | Medium | Security and Supply Chain | `beonux-ctl` could update without checking the second signature | beonux-core `a0875d2` | Verified | Done | P0.20 |
| F364 | Medium | Product, DX and Observability | The desktop restarted for ever after repeated crashes | beonux-core `39b19b8`: after five stops it gives up and says so; `desktop-stopped.png` of image 203 shows the window, and its button brings the desktop back | Verified | Done | P0.9 |
| F365 | Low | Product, DX and Observability | The name of the city was asked at OpenStreetMap although the computer knew it | it is the city of the time zone now | Verified | Done | P1.34 |
| F366 | Medium | Product, DX and Observability | System Settings offered to go back to a newer version | beonux-settings, 2026-12-29 | Verified | Done | P0.8 |
| F367 | Medium | Verification and Reliability | Preview crashed when its window closed, and a print test met a race | beonux-preview `df4a7fb` | Verified | Done | P1.37 |
| F368 | Medium | Verification and Reliability | The document of threats named five proofs that this repository does not hold, and a build without a profile made an image that no test had started | `tests/test_boot_policy.py` holds both now | Verified | Done | P1.18 |
| F369 | Medium | Security and Supply Chain | There is no public proof of where an image was built, and the page that explains the check names no key | `build-release.yml`; the website's page Verify | Verified | Open | P0.7 |
| F370 | Low | Product, DX and Observability | A setting can be added to avoid a decision about the design. No rule forbids it | `docs/DESIGN-SYSTEM.md` | Read | Open | P1.32 |
| F371 | Low | Performance and Resources | Programs that nobody asked for started at every sign-in: a second SSH agent, a filter for sound, a door to security chips and two helpers for containers. Our rule named only the socket of the first | the memory list of image 202 has none of them; `10-beonux.preset` names them, and the sign-in test refuses the agent | Verified | Done | P1.47 |
| F372 | Low | Product, DX and Observability | Attributions named licences that tell a person nothing ("custom", "None"), offered Qt's commercial licence, and did not point to the licence of our icons | `attributions.tsv` of image 198, read by the website's session; `licences.py` repaired with a test. The build stops now when a licence says nothing; image 96bdd56 passed | Verified | Done | P1.46 |
| F373 | Medium | Security and Supply Chain | The sign-in screen fetched the weather of London before anyone had signed in | the weather of the sign-in screen is off. On image 206 a test listened from the start of the computer: before the sign-in only the three time servers were asked for (`names-before-sign-in`) | Verified | Done | P1.34 |
| F374 | Medium | Security and Supply Chain | After the time zone was changed, the desktop asked OpenStreetMap for the name of the city, though the computer has it | image 202 failed on it; beonux-shell `912b59d3` takes the name from the list of time zones, and image 203 asked the weather service alone | Verified | Done | P1.34 |
| F375 | Low | Security and Supply Chain | The launcher keeps the last 50 things that were typed, and questions to Beonux AI are among them. A switch in System Settings turns this off and erases the list | `launcherHistoryEnabled` in beonux-shell | Read | Open | P1.32 |
| F376 | Medium | Product, DX and Observability | A text of the Notepad that could not be saved was lost in silence | beonux-shell `3ab3b7f1` says so and keeps the text; a test runs the code of the message. Image 204 saves a text file in it | Read | Done | P1.49 |
| F377 | Medium | Product, DX and Observability | An icon in the tray said its name nowhere, and gave its menu only to a right click, which a finger does not have | beonux-shell `14595bbf`: resting shows the name, holding opens the menu; tested in Node, not seen on a screen | Read | Partial | P1.32 |
| F378 | Low | Performance and Resources | Opening the list of processes takes about one second of a processor, in Dux Shell and so probably here | issue 4249 of Dux Shell; not measured on Beonux | Claimed | Open | P1.47 |
| F379 | Medium | Verification and Reliability | No image test noticed a program that crashed and was started again | `expect_no_crash` asks systemd's list at the end of two jobs, first on image 204. Image 204 passed it: no program crashed | Read | Done | P0.11 |
| F380 | Medium | Product, DX and Observability | The window "The desktop stopped several times in a row" opened after a single crash or a slow end, over a desktop that worked. systemd calls `OnFailure=` at every automatic start | the A9 session, once in 21 stops on image 200; repeated with systemd 261; beonux-core `d5b4ca0`, first on image 204; on it no window came after each of four stops, and one after the fifth | Verified | Done | P0.9 |
| F381 | Low | Verification and Reliability | The shell's service sometimes does not end within ten seconds, and systemd has to kill it. The journal says nothing in that time. dux-go sends the signal, waits half a second and returns, so the wait is in the shell's window or in closing its backend | the A9 session, once in 21 stops on image 200, and again once in 21 on image 204 | Verified | Open | P0.9 |
| F382 | Medium | Performance and Resources | The first opening of the launcher adds 12 to 20 MB of its own memory to the shell, which it keeps | the A9 session on image 204, two rounds: own memory 77 MB before, 89 to 96 MB 40 s after closing. With `dankLauncherV2UnloadOnClose` 84 MB, so it gives back 5 to 11, and each opening would be a first one again: 0.38 s instead of 0.20 (image 206). It stays off. The 26 to 31 MB of image 200 counted Qt's program files too, which the system can drop | Verified | Done | P1.47 |
| F383 | Low | Verification and Reliability | The test of a quiet sign-in screen read the memory of the resolver, which is emptied when the clock is set after a start, so an early question could be missed | `scripts/vm_names.py` listens from the start; seen on images 205 and 206, and it takes a zone in an answer no longer for a question | Verified | Done | P0.11 |
| F384 | High | Verification and Reliability | A film can stay black without a word: once, a WebM opened in a black window that had not taken the shape of the film, for at least seven seconds. The decoder ran and nothing crashed | image 206, job screens, `video-webm.png`. The A9 session found the cause: when the sound came first, the decoder told the window about a film without pictures. That happened in 294 of 800 openings of the decoder; one window in 18 was black. Repaired in beonux-video `0e131a2`: 0 of 800 openings and 0 of 120 windows; three tests put the sound first on purpose. On image 208 both films show their picture and fill their windows | Verified | Done | P1.37 |
| F385 | High | Security and Supply Chain | With a song on the page of the player, the desktop sent its title, artist and album to as many as six outside services for the words of the song. Nobody had switched that on | `lyrics: true` in `MediaOptions.qml` of beonux-shell. Off at first since `f2f0cf9`, and `sends-names.test.mjs` holds that every switch of that page which says that it sends something starts off | Verified | Done | P1.34 |
| F386 | Medium | Security and Supply Chain | The image holds pcre 8.45, which its authors stopped maintaining in 2021. Nothing of ours uses it: gst-plugins-good can draw a film as letters, for that it needs aalib and libcaca, those need slang, and slang needs pcre | inventory of image 208, found by the website's session; the way it comes in was read from the package lists of Arch. `beonux-video` says that it takes the place of aalib and libcaca, and `mkosi.conf` removes the two plugins, so eight packages stay out (glu and gpm went with the six). Image 210 has none of them, and a film plays there | Verified | Done | P1.37 |
| F387 | Medium | Security and Supply Chain | In Attributions 48 packages named a GPL, LGPL, Apache, MPL or GFDL licence without leading to its text: a list of authors counted as the text. The texts themselves were on the computer | the website's session read all 807 texts of image 209. `scripts/licences.py` adds the common text of each such licence, and stops the build when there is none; run over the list of 209, all 674 packages lead to their texts, and the search that found 81 gaps on image 209 finds none on image 210 | Verified | Done | P1.13 |
| F388 | Medium | Product, DX and Observability | Video Player has two seldom faults: once after a sign-in a film had black bars, because its window came before the film was known; and after a finger has touched a button, the bar stays over the film | the A9 session, image 208. Its repair (beonux-video `290eab7`, with the choice of sounds and subtitles) opened a film at 537 by 302 instead of 640 by 360 on image 210, because the window then takes the smallest of two screens for its own. `dc2a1ae` takes the screen on which the film opens, with a test of two screens. 2026-12-31: beonux-a9 saw both films without black bars on two screens, on image 96bdd56 | Verified | Done | P1.37 |
| F389 | Medium | Product, DX and Observability | Video Player waited for ever when somebody went back to the start before the first picture of a film was there | the A9 session: 9 of 3,540 runs stood still, and 0 of 3,995 after the repair (beonux-video `dc2a1ae`), with a new test. Older than the subtitles, so in image 211 too. Its test passes, and image 96bdd56, which has the repair, passed every image test on 2026-12-31 | Verified | Done | P1.37 |
| F390 | Low | Security and Supply Chain | A question of an agent stayed on the screen when the agent took it back before the desktop had said that it shows it | CI met it by chance (beonux-ai run 52704927270); two tests make it happen every time. Repaired in `4e98103` | Verified | Done | P1.48 |
| F391 | Medium | Product, DX and Observability | 202 texts of the desktop that came new from Dux Shell were in English on a French computer | the check of beonux-i18n; repaired in beonux-shell, which now has 4,263 texts and none without French | Verified | Done | P1.50 |
| F392 | Medium | Verification and Reliability | Some checks did not run on night branches, so work was called green before every check had run | the workflows of 13 repositories list `night/*` since 2026-12-30 | Verified | Done | P1.18 |
| F393 | Medium | Product, DX and Observability | Audio Player lacks the ten looks of the music that the owner had asked for | relayed by the A9 session, 2026-12-30. 2026-12-30: the looks are in beonux-music, in the A9 session's hands | Claimed | Partial | P1.37 |
| F394 | Medium | Product, DX and Observability | Audio Player cannot wear a skin. The owner had asked for it. Classic `.wsz` files are files of strangers and need limits and fuzzing; no skin of somebody else is shipped without a licence | relayed by the A9 session, 2026-12-30. 2026-12-30: replaced by colours of our own (D200) | Claimed | Dropped | P1.37 |
| F395 | High | Product, DX and Observability | A person with an Intel Mac needs a USB key, a program that writes it, a script in Terminal for Wi-Fi and the Option key before Beonux starts once | `docs/MAC.md`, `docs/LIVE-ISO.md`. 2026-12-30: the app moves in and out on a disk that is a file | Read | Open | P1.51 |
| F396 | High | Architecture and Features | Beonux does not run on a Mac with an M chip: the image is built for `x86-64` only. Of 117 packages in the image 91 exist for ARM, 17 are our own, 7 belong to CachyOS or Intel, and `mise` and `llama-cpp` are missing | Dev.105 ran the installed tools on native ARM Linux. Its inventory contains mise and llama-cpp. The installer had looked only for the x86 root partition type after repart wrote an ARM disk. A regression on Apple silicon reproduced it and now accepts the ARM root and refuses the x86 root. Both package builds run the installer library tests. A complete encrypted installation and startup on a physical M-series Mac are still outstanding. | Verified | Partial | P1.52 |
| F397 | High | Security and Supply Chain | The kernel of Asahi Linux has no lockdown, which on a PC keeps even an administrator from changing the running kernel, and cannot check the signature of `/usr` itself. systemd still checks that signature at the start | the configuration in `linux-asahi-headers` 7.3.9, 2026-12-30: `SECURITY_LOCKDOWN_LSM` and `DM_VERITY_VERIFY_ROOTHASH_SIG` are not set | Verified | Open | P1.52 |
| F398 | Medium | Security and Supply Chain | The server of Arch Linux ARM speaks no HTTPS and does not sign its lists. A package without a good signature is refused, but somebody on the line could offer an old signed one | the server, 2026-12-30; `mkosi.profiles/arm64/sandbox/etc/pacman.conf` | Verified | Open | P1.52 |
| F399 | Medium | Architecture and Features | Arch Linux ARM has no package of llama.cpp or mise. The image builds both from source (D198). | On 2 January the installed programs on the [ARM dev.101 disk](https://github.com/beonux/beonux-core/actions/runs/53226259519) ran with the disk mounted read-only on ARM Linux. `mise --version` reported 2026.12.22. `llama-server --help` listed the Unix socket and idle sleep options. The [dev.103 ARM run](https://github.com/beonux/beonux-core/actions/runs/53241243819/job/164876796676) also ran the three installed system tools, installer help and 172 Settings entries on a native ARM runner. The three questions to a real model still need the owner's download approval. | Verified | Partial | P1.52 |
| F400 | Medium | Verification and Reliability | The play key did nothing after a song had played to its end | the A9 session, image 216; `play-key.test.mjs` in beonux-shell `ef38f9c` failed before the repair. Its test passes, and image 96bdd56, which has the repair, passed every image test on 2026-12-31 | Verified | Done | P1.37 |
| F401 | High | Architecture and Features | The Asahi kernel starts in a virtual machine, but its generic PCI host driver is disabled. A complete desktop boot with that kernel remains unverified. | On 2 January the exact [dev.103 kernel and initramfs](https://github.com/beonux/beonux-core/actions/runs/53241243819) ran in Apple Virtualization.framework with 2 GiB and reached the requested systemd poweroff target. A separate early-userspace probe checked the running kernel version, architecture and the initramfs release file. The embedded configuration has `CONFIG_PCI_HOST_GENERIC` unset. On dev.104 an Apple virtual machine with a read-only marker disk reported a generic PCI host in its device tree, zero enumerated PCI and virtio devices, and no virtio disk. The unmodified initramfs still reached the requested poweroff target. The earlier desktop trial used Ubuntu 7.3.0-15 and 53 modules. | Verified | Partial | P1.52 |
| F402 | Medium | Security and Supply Chain | The Mac app can check the quantum-safe signature only from macOS 26 on. On Sequoia it checks Ed25519 alone | CryptoKit's ML-DSA starts at macOS 26 | Read | Open | P1.51 |
| F403 | Medium | Product, DX and Observability | macOS cannot unpack zstd, in which Beonux is sent, and cannot set the partition numbers that our start expects | `diskutil` and `gpt` on macOS 27; no package was added | Read | Open | P1.51 |
| F404 | Medium | Verification and Reliability | If the power goes after the Mac app made a partition and before it wrote its number down, that partition stays | read in the code of beonux-mac | Read | Open | P1.51 |
| F405 | Medium | Performance and Resources | The release would have been packed as loosely as a test build | `build-release.yml` now packs a release at level 19; two limits in `budgets.toml` | Verified | Done | P1.10 |
| F406 | Medium | Security and Supply Chain | The printer client would have sent a password to a server with any certificate | beonux-shell `e87caa6`; its test failed before | Verified | Done | P1.40 |
| F407 | Medium | Verification and Reliability | Ten steps of the image tests looked at the wrong place, or could not see a fault | beonux-github-io's session, taken in with `f6ca829`; image `b0b6dd3` is the first to run them all. Every image since has run them all, 96bdd56 too | Verified | Done | P0.11 |
| F408 | Low | Verification and Reliability | A test of the Mac app could not fail, because the second signature was wrong as well | beonux-mac `8f4b7a3` | Verified | Done | P1.51 |
| F409 | Low | Architecture and Features | Our apps were built from two versions of beonux-common | all name `cc1f715` | Verified | Done | P1.21 |
| F410 | Medium | Verification and Reliability | The tests of `.github` never ran in its CI | `.github` `5812166`, CI run 52759325789 | Verified | Done | P0.19 |
| F411 | Low | Verification and Reliability | The order of the Settings pages and the licence texts were looked at only in the image build, so two mistakes cost a build each | CI runs 52758885978 and 52760942358; both repaired. The order can be checked before a push; the texts still cannot | Verified | Partial | P1.25 |
| F412 | Low | Verification and Reliability | Git changed the bytes of a stored fuzz input on the way in | `.gitattributes` in `31b6350` | Verified | Done | P1.19 |
| F413 | Low | Architecture and Features | Preview did not find its own reader of files when it was installed anywhere but in `/usr` | beonux-preview `1677cbf` | Verified | Done | P1.37 |
| F414 | Medium | Verification and Reliability | Three programs of the page Apps were tried by their button; one of them failed, and the way to take one away left it on the disk | A9 session, image `b0b6dd3`: Zellij arrived in 7.7 s, GridCraft failed (F419). The repairs are in, and the page has to be tried again with them | Verified | Partial | P1.49 |
| F415 | Medium | Product, DX and Observability | Forms in a PDF cannot be filled in, since Papers left the image | D215 | Read | Open | P1.37 |
| F416 | Medium | Verification and Reliability | No fingerprint reader has been tried. The owner is getting a small USB one whose chip its shop does not name; libfprint 1.94.100 has a driver for one chip of such readers (3274:8012) and names three others as unsupported (2541:0236, 2541:9711, 2808:93a9) | the owner, 2026-12-30; the list of devices in Arch's package `libfprint` | Read | Open | P1.54 |
| F417 | Low | Product, DX and Observability | `AGENTS.md` of twelve repositories still named 1 January 2027 as the date of 0.0.1, against D137 | repaired on the day branches | Verified | Done | P1.32 |
| F418 | Medium | Security and Supply Chain | The first terminal that a person opened asked the servers of GitHub, Node, Rust, Zig and mise for the newest versions of a dozen tools, two of them the owner's own | `names-asked` of image `b0b6dd3`; the list in `mise/config.toml` is gone, and the image test refuses such questions. The question is asked of every image, and 96bdd56 passed | Verified | Done | P1.24 |
| F419 | High | Product, DX and Observability | One press did not install WordCraft, GridCraft, DeckCraft or PdfCraft: Flatpak took the file for the name of an app, and then refused to add its source without a password | A9 session with image `b0b6dd3`; with the repair GridCraft was installed and opened there. Seen right on image `0.0.1-dev.273` by beonux-a9, 2026-12-31 | Verified | Done | P1.50 |
| F420 | Medium | Product, DX and Observability | A bash in a window kept the old `ls` and `grep`, `man` was not found, and `help` showed an error at its first use | A9 session, image `b0b6dd3`; repaired in `mkosi.postinst` and the names files, held by `tests/test_terminal_commands.py`. 2026-12-31: beonux-a9 saw it right on image 96bdd56 | Verified | Done | P1.49 |
| F421 | High | Verification and Reliability | Preview could end with SIGABRT when its window was closed: the last words of its reader were handled on the wrong thread | sign-in test of image `c0c0d8f`, CI run 52769651742, one crash in the list of systemd; the same abort in a new window test, which passes since `ab372ea` of beonux-preview. That the crash in the image was this one is inferred. 2026-12-31: every image since asks systemd for its list of crashes after the sign-in test, and `01032f7` had none | Verified | Done | P1.37 |
| F422 | Medium | Verification and Reliability | The whole way from a tag to a draft cannot be rehearsed yet. GitHub starts a workflow by hand only when its file is on the default branch, and `main` is empty (D147) | `.github/workflows/release.yml`; its parts have tests, the whole has never run | Read | Open | P0.2 |
| F423 | Medium | Product, DX and Observability | A floating window that gets smaller for the keyboard on the screen stays small when that keyboard goes | A9 session, 2026-12-30: "New playlist" in Audio Player by touch, then Enter; 706 high before, about 408 afterwards. Repaired on 2026-12-30 (beonux-makiniri 10e4f09) | Verified | Done | P1.35 |
| F424 | Medium | Verification and Reliability | In Audio Player the first line of every list could not be pressed: a hidden notice lay over it. Preview and System Settings have no test that asks what lies on top of a control | A9 session, 2026-12-30; repaired in Audio Player with such a test | Verified | Partial | P1.42 |
| F425 | Medium | Performance and Resources | An app that is removed on the page Apps leaves its shared parts behind: 1.3 GB in use before, 2.6 GB after both apps were gone | A9 session, image 0.0.1-dev.234, by touch. 2027-01-01: shared parts that no app needs go with it. Left: see it with a real app on an image | Verified | Partial | P1.49 |
| F426 | High | Verification and Reliability | In Video Player the end of a film was once never told: a test in the process that reads films did not end. By reading the code, a film could then stop with the message that it is broken | A9 session: `a_film_at_its_end_is_not_watched` on ARM at GitHub, 2026-12-30; the same test passed 900 times on the A9. The code is the same in `57c3388` and `a9cdc3a` . Repaired in beonux-video `f07ed26` and beonux-music `c819fae`: when nothing moves for a second, the reader asks the parts itself and tells the window. A film whose number of streams was corrected late was counted as over, and nobody was told; that is repaired too. Two tests, one seen to fail before, and 200 repeats on two and on four cores without a failure. Why the end was missed once at GitHub on ARM is still unknown | Verified | Done | P1.37 |
| F427 | Critical | Security and Supply Chain | The rule for security keys on the lock screen came from Dux Shell with `nouserok`: a person without a stored key would have been let in once the switch was on. It was never on in Beonux | `quickshell/assets/pam/u2f`; repaired in beonux-shell `e955cf2`, held by `pam-stack.test.mjs` and `tests/test_sign_in_keys.py` | Read | Done | P1.54 |
| F428 | High | Security and Supply Chain | An image that was installed with Secure Boot on did not start from its disk: the installer wrote an unsigned start menu there | image tests `install` and `secureboot`, green in CI run 52824704711 | Verified | Done | P0.7 |
| F429 | High | Security and Supply Chain | Files of the system could be written by a group when the image was built on a computer with that habit. ssh refused to start in such an image | repaired in core `f5f3513` | Verified | Done | P0.3 |
| F430 | Medium | Security and Supply Chain | A firmware takes any file as a certificate and says nothing, so a person who picks the wrong one is lost | A9 session, OVMF, 2026-12-30; the certificate now lies alone in its folder | Verified | Done | P0.7 |
| F431 | High | Verification and Reliability | `beonux-install` did not build with Rust 1.85: it named a version of its settings that needs 1.89 | repaired in core `2dab786`; the job "Rust 1.85" holds it | Verified | Done | P1.23 |
| F432 | Medium | Verification and Reliability | Rust code was formatted by a personal file of the owner on this Mac, which hid a line that GitHub refuses | core CI run 52824704696, repaired in `2dab786` | Verified | Done | P1.18 |
| F433 | Medium | Verification and Reliability | The signing test was skipped where the real `sbsign` exists, so the program was never tried there | core `2dab786` | Verified | Done | P0.7 |
| F434 | Medium | Product, DX and Observability | A window on another workspace, or behind one that fills the screen, was told to other programs as 0 by 0 | A9 session, dev.240; repaired in beonux-makiniri `4a02e71`, whose test fails without it. Its test passes, and image 96bdd56, which has the repair, passed every image test on 2026-12-31 | Verified | Done | P1.35 |
| F435 | Low | Product, DX and Observability | makiniri took the line `hide-when-typing` and did nothing with it. It names such a line now | beonux-makiniri `4a02e71` | Verified | Done | P1.35 |
| F436 | Medium | Product, DX and Observability | The previews of the dock were empty, and stood above all windows: the dock knew the windows by another number than makiniri | A9 session; repaired in beonux-makiniri and beonux-shell on 2026-12-30. 2026-12-31: beonux-a9 saw it right on image 96bdd56 | Verified | Done | P1.35 |
| F437 | Medium | Product, DX and Observability | A tap on old text of a terminal opened the keyboard on the screen | A9 session; repaired in beonux-makiniri on 2026-12-30. 2026-12-31: beonux-a9 saw it right on image 96bdd56 | Verified | Done | P1.42 |
| F438 | Low | Product, DX and Observability | Our apps showed the foot of GNOME beside the name of the person | the owner, 2026-12-30: "Still seeing the gnome logo on top left?"; our symbol is drawn by the apps now | Verified | Done | P1.46 |
| F439 | Medium | Verification and Reliability | A test of the passkeys in System Settings failed now and then: a program that another test started held the socket for a moment | one of eight runs on this Mac; repaired in beonux-settings `af3d06f`, twelve runs green | Verified | Done | P1.18 |
| F440 | High | Architecture and Features | After Beonux was removed from a Mac, the space did not come back to macOS, and our program did not notice: `diskutil` said that all was well | beonux-mac `637ded8` on macOS with Intel at GitHub, 2026-12-30: 141.5 of 214.5 GB. Since `dacc57c` it reads the size itself and asks again. The removal from a real disk image passes on the same kind of Mac, run of `53e4f8a` | Verified | Done | P1.51 |
| F441 | High | Product, DX and Observability | With a security key plugged in and not touched, the login screen took no password. It ended only when the key was pulled out, 104 s in the trial. On the lock screen a typed password did nothing for 30 s | a trial of the A9 session on image dev.241 with a key made in software, and the source of greetd. The key is now asked for only after a press on its button; the rule passed 14 cases through PAM. Seen right on image 245: three of three by password with the key plugged in | Verified | Done | P1.54 |
| F442 | Low | Product, DX and Observability | The night light followed the sun of London when the place was left to the time zone | `LiveSettings.qml` of beonux-shell; repaired in `5eab97a`, with a test that fails without it | Read | Done | P1.49 |
| F443 | High | Security and Supply Chain | An agent that was allowed to look saw what every open terminal showed. It could not click or type there, but it could read | `linux/src/draw.rs` of beonux-makiniri left out only the windows that a rule keeps private; repaired in `9600e47`, with tests on a virtual screen that fail without it | Verified | Done | P1.48 |
| F444 | Low | Verification and Reliability | The image test measured the memory just after it had read the name of every system file, and the kernel kept those names: 66 MB that no person would see | the same test on images `20a3e58` and `f66c120`: 18 100 and 91 400 remembered files, 107 and 172 MB of kernel stores | Verified | Done | P1.47 |
| F445 | High | Verification and Reliability | Once, the start partition was damaged after a good start: the first 512 bytes of its root folder held a piece of our start file. Thirteen more rounds stayed whole. The cause is not known | trial of the A9 session on image `20a3e58` with edk2-ovmf 202611-1, 2026-12-30; both copies of the partition are kept | Verified | Open | P0.7 |
| F446 | Medium | Performance and Resources | The window manager again exceeds the 50 MB limit on the hosted PC desktop. | Earlier images measured 42.8 and 43.2 MB. The [dev.321 sign-in trial](https://github.com/beonux/beonux-core/actions/runs/53234133342/job/164863021040) recorded 61.3 MB for the window manager, 187.4 MB for the shell and 730 MB overall. Compared with [the earlier sign-in](https://github.com/beonux/beonux-core/actions/runs/52989156901), file-backed PSS rose 18,554 KiB and anonymous PSS rose 32 KiB. LLVM and Gallium account for 17,784 KiB of the increase. RSS fell 248 KiB. The desktop budget check failed on the window manager alone. | Verified | Open | P1.47 |
| F447 | Medium | Product, DX and Observability | Buttons, fields, choices and tabs look and work differently from app to app: corners of 5, 8, 13, 21, 22, 28 and 34 for similar things, three sizes of round buttons, several accent buttons on one page | the style sheets of our apps, read by the A9 session on 2026-12-30. One standard since that night (D255, `docs/CONTROLS.md` of beonux-common); our apps, the shell and System Settings follow it, the windows of other projects do not | Read | Partial | P1.53 |
| F448 | Medium | Product, DX and Observability | Not every part of the interface was an SVG: two logos of other window managers and one symbol of a colour theme were pictures made of points. Pictures sent to the owner were made at 100 % and enlarged, and looked soft for that reason | the files of beonux-shell; repaired in `d3277bc`, whose build stops at a picture made of points. Counted on 2026-12-31 in 16 others: no part of an interface is made of points. What there is: small photos of the wallpapers in Settings, test files in Preview, the demo of makiniri, and the start picture, because plymouth reads only PNG. They have no such check yet | Verified | Partial | P1.49 |
| F449 | High | Product, DX and Observability | Nothing on the screen showed how to move, hide or close a window. A person had to know that a pointer at rest on the top edge, or a key, shows it | beonux-makiniri before D258; the handle passes its tests on a virtual screen. Handle and pill seen right by beonux-a9 on image 250 | Verified | Done | P1.41 |
| F450 | Medium | Product, DX and Observability | Windows of the desktop itself, such as Welcome, still had buttons for closing and for their size, against D77 | pictures of image `fda8aec`; repaired in `d3277bc`, with a test. Three of them did not close with Escape either. Its test passes, and image 96bdd56, which has the repair, passed every image test on 2026-12-31 | Verified | Done | P1.41 |
| F451 | Medium | Product, DX and Observability | The letters of the desktop and of the login screen had red and blue edges on a screen below 200 %, and those of the apps did not. Qt does that by itself | picture `controls-light` of image `fda8aec`; the same in a window of its own, and gone with `QSG_DISTANCEFIELD_ANTIALIASING=gray`. Grey edges only at 100 % in the picture `controls-light` of image 413c43f | Verified | Done | P1.49 |
| F452 | Low | Product, DX and Observability | Neovim stood in the dock as one more terminal, and a window with a name of its own as the letter B | picture `editor` of image `fda8aec`; its start entry names its window now. It has its own symbol in the picture `editor` of image 413c43f | Verified | Done | P1.49 |
| F453 | High | Verification and Reliability | In Clock, an alarm that rang stopped itself, and the next one was never planned: the plan ended the unit that had started it | tried with the real systemd by two sessions; `beonux-clock` 9ffd656. The image test keeps a second timer waiting now. The test passes on image 413c43f | Verified | Done | P1.53 |
| F454 | High | Verification and Reliability | Clock did not end when its window closed: its end waited for a thread that the window itself kept alive | run 52852306416, case screens; the repair is in the next image. The test `screens` passes on image 413c43f | Verified | Done | P1.53 |
| F455 | High | Verification and Reliability | A dialog of GTK that says only with its first picture that it has one size took a whole column, and pushed the other windows out of sight | messages of Wayland, and the new screen test `test_a_dialog_that_says_its_size_late_floats`, which failed before. Seen right on image `0.0.1-dev.273` by beonux-a9, 2026-12-31 | Verified | Done | P1.35 |
| F456 | High | Verification and Reliability | A person who started the older version from the start menu could not keep it: approving a version that passed its trial long ago fails, and the script stopped there | the real `systemd-bless-boot` of systemd 261.3; a test in beonux-upgrade that failed before. The image test starts it now. The tests `rollback` and `trial` pass on image 413c43f | Verified | Done | P0.9 |
| F457 | High | Verification and Reliability | `beonux-recovery rollback` said that it was done, and the broken version started: a choice that an update left in the firmware counts more than the file it wrote | loader.conf(5), and a test that failed before. The image test starts it now. The tests `rollback` and `trial` pass on image 413c43f | Verified | Done | P0.9 |
| F458 | High | Verification and Reliability | Calendar took a file that could not be read for an empty calendar, and the next new event was written over all others. A repeat that a person chose could be lost beside a rule of another program | two tests in `beonux-calendar` that failed before. 2026-12-31: both pass at `b117c58`, which the image has | Verified | Done | P1.53 |
| F459 | Medium | Verification and Reliability | Calculator went on with 1−(5 as (1−(5)×3 and said −14 in place of −12 | three lines of a test that failed before. Its test passes, and image 96bdd56, which has the repair, passed every image test on 2026-12-31 | Verified | Done | P1.53 |
| F460 | Medium | Security and Supply Chain | One write of the settings helper that was cut off, as by a power cut, stopped every later write of that file: no security key could be added or removed, and the key of a removed person stayed | a test that failed before; a real write as root was not tried | Verified | Partial | P1.54 |
| F461 | Low | Product, DX and Observability | On a text console zsh asked a new person questions, and its prompt was the text of a command. curl could not save on a USB stick | seen in a machine by beonux-a9; tests of both files. 2027-01-01: nobody could show the one on curl again; it is opened anew if somebody can | Verified | Done | P1.49 |
| F462 | Medium | Product, DX and Observability | The ring that stands for a wait in the weather never stopped when the service did not answer, and nothing said why | run 52860336445: the service answered 429. A test in beonux-shell that failed before. Waits for the next image | Verified | Partial | P1.49 |
| F463 | High | Verification and Reliability | No image had the dotfiles that D205 gives to everybody: no package brought them | the files of image `1f6d426`; the package and the first test of three shells came on 2026-12-31. Image e8d4f98 has them, and the test of three shells passed | Verified | Done | P1.49 |
| F464 | High | Verification and Reliability | With the dotfiles no image was built: the plain chroot of a build script has no `/dev/null`, which chezmoi opens | run 52866351941; the same words in a small image on Linux, and gone with `mkosi-chroot`. Images a409cad and e8d4f98 were built with them | Verified | Done | P1.49 |
| F465 | Medium | Product, DX and Observability | `dot ai` showed a list in place of its screen: the program of the screen was in no package | read in the recipe; it is built from the same commit now, and the image test talks with it. The image test talks with it on image 413c43f, with a stand-in for the model | Verified | Done | P1.49 |
| F466 | Medium | Product, DX and Observability | The letters of Terminal fell below 7 to 1 over a picture, because its ground was 88 % solid | calculated over the six wallpapers: 5.57 dark, 5.81 light. The ground is solid now (D264). Seen in light and dark on image e8d4f98 | Verified | Done | P1.49 |
| F467 | Medium | Product, DX and Observability | About fifteen texts and marks of the desktop and the sign-in screen were below 7 to 1 or 3 to 1, down to 3.1 for a hint and 1.9 for the mark of a workspace | measured by beonux-github-io on 2026-12-31; five tests that failed before. Its test passes, and image 96bdd56, which has the repair, passed every image test on 2026-12-31 | Verified | Done | P1.49 |
| F468 | Medium | Product, DX and Observability | The dock had no small picture of some windows: the window manager refused memory whose rows are longer than the picture | beonux-a9 on image 245; two screen tests of beonux-makiniri that fail on the old program. Its test passes, and image 96bdd56, which has the repair, passed every image test on 2026-12-31 | Verified | Done | P1.41 |
| F469 | Medium | Product, DX and Observability | On the sign-in screen the button of the security key took the keyboard: after the key was pulled out a typed password was lost, or half of it was sent | beonux-a9 on image 245 with a real screen; a test of the patch. 2026-12-31: beonux-a9 saw it right on image 96bdd56, with a made-up key: no letter lost | Verified | Done | P1.54 |
| F470 | Low | Product, DX and Observability | A double click on the handle of a window chose the first word of its pill | a screen test of beonux-makiniri that failed before, three runs of three pass now. Its test passes, and image 96bdd56, which has the repair, passed every image test on 2026-12-31 | Verified | Done | P1.41 |
| F471 | Medium | Verification and Reliability | No test pressed the keys that the handbook names for windows and for Terminal | the image test presses them now; written by beonux-github-io, not yet run on an image. They pass on image e8d4f98 | Verified | Done | P1.41 |
| F472 | Low | Product, DX and Observability | In a new account `wget` stopped because a file it was told to read is not there, and `cat` had colours for dark grounds only | tried in three shells; repaired in the dotfiles, commit `c1b3abb`. Its test passes, and image 96bdd56, which has the repair, passed every image test on 2026-12-31 | Verified | Done | P1.49 |
| F473 | High | Product, DX and Observability | The card for a sum under the clock was on no image. QML refuses a part that has a name of the language, here `escape`, and only a line of the journal said so | journal of runs 3 and 4 and picture `clock-panel`; a test looks for such names in every file, and the image test stops at a refused card. Seen in the picture `clock-panel` of image e8d4f98 | Verified | Done | P1.53 |
| F474 | Medium | Product, DX and Observability | The mark of an event had the colour of the day under it, so today never showed that it has one | picture `clock-panel`; drawn again on Linux in light and dark. Seen in the picture `clock-panel` of image e8d4f98 | Verified | Done | P1.53 |
| F475 | Medium | Product, DX and Observability | A click on the time showed neither the next events nor the time in other cities, against D231 | built in beonux-shell `7a86e7b`, five tests, drawn on Linux in light and dark. Seen in the picture `clock-panel` of image e8d4f98 | Verified | Done | P1.53 |
| F476 | Medium | Verification and Reliability | An image was not built because a recipe asked for all of `gcc-libs`: eight packages came along, one without its licence text | run 52870544489; the recipe names the two that it needs, and a test refuses the bundle | Verified | Done | P1.49 |
| F477 | Medium | Product, DX and Observability | On a text console the colours were below 7 to 1 and the prompt had signs that its letters do not have. In a sign-in shell of zsh the prompt stayed green after a fault | seen by beonux-a9 on image 245; the colours measured again here, three tests. Seen right by beonux-a9 on image 251 | Verified | Done | P1.49 |
| F478 | Low | Product, DX and Observability | Light by day looked at the clock only once: after a start with a wrong clock the desktop stayed dark all morning | beonux-a9 on image 245; it looks every minute now. Its test passes, and image 96bdd56, which has the repair, passed every image test on 2026-12-31 | Verified | Done | P1.49 |
| F479 | Low | Product, DX and Observability | The temperature of the colours at night has one timer, which does not see that the clock was set | read in the source by beonux-a9; for 0.0.2. 2027-01-01: the hour is compared with the time that passed, once a minute. Left: see it on an image | Read | Partial | P1.49 |
| F480 | Low | Product, DX and Observability | A question of Terminal put a second symbol into the dock | beonux-a9 on image 245; a test that failed before. Its test passes, and image 96bdd56, which has the repair, passed every image test on 2026-12-31 | Verified | Done | P1.41 |
| F481 | Low | Product, DX and Observability | In the overview the empty workspace that follows stands half behind the dock | beonux-a9 on image 245. The workspaces are a strip that goes on to the right; a better end of it is for 0.0.2 | Verified | Open | P1.41 |
| F482 | Low | Verification and Reliability | A test of Calendar failed on the last day of a month, because the next day is on another page | run 52873665640 on 31 December; the test begins in the middle of the month now. The app was right | Verified | Done | P1.53 |
| F483 | Medium | Verification and Reliability | Thirteen of our repositories had no check for how complex a function is. There are 553 lines over a limit, 226 of them in beonux-makiniri | measured with rust-code-analysis on 2026-12-31, this repository 55. Each has a list that may only shrink, checked in CI, except beonux-typography; the functions on the lists are still too complex | Verified | Partial | P1.25 |
| F484 | Medium | Product, DX and Observability | In Terminal, Control and + made the lines higher and the letters no wider, so it looked as if nothing happened | the keys of a person, pressed on the image of run 52873920039: 91 columns before and after. A letter is a whole number of pixels wide, 8 at 13 and at 14 points. One press goes on until the width changes, in 5c19439. The size keys pass on image e8d4f98, and beonux-a9 pressed them | Verified | Done | P1.41 |
| F485 | Medium | Verification and Reliability | The tests of beonux-mac stopped on GitHub's Mac with Intel and said nothing | They do not hang. Two tests resize a real disk image and take 755 to 880 seconds there (the green runs of 2026-12-30); the limit of the job stopped them first. They have 35 minutes since 53e4f8a. The run of 53e4f8a is green, 11 minutes on that Mac | Verified | Done | P1.51 |
| F486 | Medium | Product, DX and Observability | On the sign-in screen the button of the keyboard for a finger kept the focus, and what a person then typed on the real keyboard was lost | beonux-a9 on image 250, who tried the repair in the running machine; a test runs the step. 2026-12-31: beonux-a9 saw it right on image 96bdd56 | Verified | Done | P1.54 |
| F487 | Low | Product, DX and Observability | On the sign-in screen the symbol for a security key says nothing while no key is plugged in. The lock screen says "Insert your security key…" | beonux-a9 on image 250 | Verified | Open | P1.54 |
| F488 | Low | Product, DX and Observability | The row of words that opens once on the first window lies over the search field of System Settings until a person clicks | beonux-a9 on image 250. 2027-01-01: the row goes when a person types, tried with a real key on a virtual screen (beonux-makiniri). Left: see it on an image | Verified | Partial | P1.36 |
| F489 | High | Product, DX and Observability | The window of Software Update closed the moment it was finished. Nobody could read "Version … is ready", or why an update was refused | beonux-a9, who updated image 250 to 251 on the screen. Repaired and seen in the running machine; a test drives it on a real terminal. Seen right on image `0.0.1-dev.273` by beonux-a9, 2026-12-31 | Verified | Done | P0.10 |
| F490 | Medium | Product, DX and Observability | That window said nothing during the whole download, and the dock showed it as a letter B with the name Terminal | beonux-a9 on image 250. It now says that it works, and has its name and icon. Seen right by beonux-a9 on image e8d4f98 | Verified | Done | P0.10 |
| F491 | Low | Product, DX and Observability | Nothing on the desktop says that a new version runs on trial. Whoever does nothing is back on the old one after the next restart, without a word | beonux-a9 on image 251. The update window says it before the restart. System Settings does say that the next start brings the old one back. A notice after sign-in follows after 0.0.1 | Verified | Open | P0.10 |
| F492 | Medium | Product, DX and Observability | Searching in Files also finds what lies in hidden folders, such as `~/.cache`, although hidden files are not shown | beonux-a9 on image 250, twice. It comes from GNOME Files 51.2; no setting is known | Verified | Open | P1.36 |
| F493 | Low | Product, DX and Observability | "Keep in view" makes a window narrower, and taking it back leaves it narrow | beonux-a9 on image 250. 2027-01-01: a window gets its width back when it scrolls again (beonux-makiniri 77fb3a2, two tests) | Verified | Done | P1.36 |
| F494 | Medium | Product, DX and Observability | In the panel under the clock the button for today looked broken: it was switched off while today was chosen, with 2.2 to 1 in light | beonux-a9 on image 251; since beonux-shell d215ae0 it is only there when it does something. Not there on image e8d4f98 while today is chosen | Verified | Done | P1.53 |
| F495 | High | Product, DX and Observability | With no newer version the update window showed twenty lines of a program's own words | beonux-a9 on image 251; `systemd-sysupdate check-new` ends with 1 for nothing new and for a failure. beonux-upgrade 1645a19 tells them apart, with a test 2026-12-31: beonux-a9 saw one line, "No updates yet", on image 96bdd56 | Verified | Done | P0.10 |
| F496 | High | Product, DX and Observability | Notepad lost words. What a person had typed into an opened file and not saved was only in memory, and gone after a restart; a tab in the background closed with such words and did not ask | beonux-a9 on image 251. beonux-shell b9c30e7 keeps them on the disk and asks. A file opened first after a start also threw away the list of tabs, and with it every note; such notes get their tab back. beonux-a9 saw all six cases right on a screen. On image 31468c7 unsaved words came back after a restart of the desktop, also in the side panel, and kept edits after a restart of the computer | Verified | Done | P1.53 |
| F497 | Low | Product, DX and Observability | In the window of Notepad the handle touches the title | beonux-a9 on image 251; System Settings leaves more room. 2027-01-01: the title stands lower under a handle, and the picture of image 6e30882 shows it | Verified | Done | P1.36 |
| F498 | Medium | Product, DX and Observability | The chosen row of the launcher, the one that Return opens, differed from the ground by 1.7 to 1 in dark and 1.4 in light | measured by beonux-a9 on image 251; with a line in the accent, beonux-shell a7fa6be, 7.3 and more. Seen in the pictures `launcher` of image 413c43f | Verified | Done | P1.53 |
| F499 | Low | Product, DX and Observability | The symbols on the blue folders have 1.9 to 2.5 to 1, and the chosen "All" in the launcher differs by its fill only. Each folder has its name in words below | measured by beonux-a9 on image 251; 08265A for the symbols gives 3.03 or more on every blue | Verified | Open | P1.3 |
| F500 | Medium | Product, DX and Observability | Beonux reads and writes sticks with FAT and exFAT but cannot format one: Disks shows both choices in grey and gives no reason. The start partition is never checked after a power cut either | seen by beonux-a9 on image 251; udisks answers that `mkfs.vfat` and `mkfs.exfat` are missing; `dosfstools` and `exfatprogs` are in the image since D266, and `scripts/vm_sticks.py` formats both kinds in its test. The test of both sticks passes on image 96bdd56 | Verified | Done | P1.11 |
| F501 | Low | Product, DX and Observability | On the page of the security keys, Remove of a new key stands exactly where Add was. The question that follows catches a second press | seen by beonux-a9 on image 251 with a key made in software; adding, removing and the lock screen were right. 2027-01-01: "Add" stands first. Left: see it with a real key | Verified | Partial | P1.54 |
| F502 | Low | Architecture and Features | An app that is closed and started again within about 0.1 s does not open, because the old one still holds its name | seen by beonux-a9 on image 251, by script only. On image e42d34ae six apps closed and started at the same moment gave a window in 30 of 30. One cause was left: with a desktop portal that is silent no window came, in beonux-common, System Settings and Terminal. Repaired in beonux-common f89e863, System Settings 1ada900 and Terminal d5e4f20, each with a test; to be seen on the next image | Verified | Partial | P1.53 |
| F503 | Low | Architecture and Features | After signing out, a program of the person kept running once: the sign-in screen came, but 60 s later their service manager had not ended | image test `signin` of e8d4f98, run 52886036565; the same test passed on a409cad. The kept journal was too short to name the program; the test names it from now on. Not the same as F510: there the system told the session to end, here it did not. Compare F237. 2027-01-01, beonux-a9 on image 0.0.1-dev.288, 15 sign-outs by hand: 13 took about 11 s, two took 29 and 39 s while the disk was busy. The shell waited for the disk to confirm the store of the screen time (`wellbeing/db`), which it writes as it ends; no program stays for good. Left: that last write without the wait, in all three places that make it, without putting the history at risk in a power cut | Verified | Open | P0.11 |
| F504 | Low | Verification and Reliability | Two image tests failed for reasons of their own: `store` typed the password before the field took keys, and the check of `dot ai` waited for a window that stays open | run 52886036565; the journal shows the first key about 0.4 s after the screen read its settings. That letters were lost is concluded from it, not seen. Both pass on image 413c43f | Inferred | Done | P0.11 |
| F505 | Low | Product, DX and Observability | In the panel under the clock the cards on the right stand at uneven distances, and the button below them stands alone | the picture `clock-panel` of image e8d4f98. 2027-01-01: the events and the cities stand together. Left: see it on an image | Verified | Partial | P1.53 |
| F506 | Low | Product, DX and Observability | In our GTK apps and in Files some capitals lose their top row of pixels at 200 %: the upper stroke of an R is one pixel high, and the others two or three | the pictures `songs`, `music`, `settings` and `files` of image e8d4f98, enlarged. The font is right: Pango and GTK's slow renderer draw the letter whole. GTK 4.24.1 with its fast renderer leaves out a row that is 90 % full, also outside Beonux. With `gtk-font-rendering` manual, `gtk-hint-font-metrics` off and no hinting the row is there. This changes the text of every GTK app, so it comes after 0.0.1 and is looked at in each of them | Verified | Open | P1.53 |
| F507 | Medium | Architecture and Features | The installer refused disks that are sold as 32 GB: makers count in thousands, and some hold a little less than our limit | since `bee3187` a test holds the sizes of such disks; not tried on a real one | Verified | Done | P1.5 |
| F508 | High | Architecture and Features | The computer could go to sleep while the disk was written, also when its lid was closed | During the [dev.324 512-byte installation](https://github.com/beonux/beonux-core/actions/runs/53251323895/job/164916371726), logind reported Beonux holding sleep and handle-lid-switch in block mode while the writer ran. The inhibitor list was empty when writing finished. A real lid has yet to be closed during an owner-approved installation. | Verified | Partial | P1.5 |
| F509 | Medium | Architecture and Features | A full disk or a power cut at the first sign-in could leave a settings file cut short, and it was never written again | `beonux-first-login` since `bee3187` writes each file beside its place and gives it its name when it is whole; tests | Verified | Done | P1.6 |
| F510 | High | Architecture and Features | Now and then the old session of a person who signs out never ends: `mpris-proxy` of bluez, a helper for the buttons of headphones, waits for itself when it is told to end while it handles a message. A person who signed in again 10 to 100 s later looked at a black screen for up to 87 s | beonux-a9 on the image of e8d4f98, 2026-12-31: the one program left after 50 s; and 5 of 1200 starts of bluez 5.88 on its own computer, four of them looked at. With a limit of 2 s and a helper that never ends, the old session was gone after 12.6 s, and a person who had signed in meanwhile had their desktop after 13.4 s. Within the first 10 s signing in was never held up. How often it happens at a real sign-out is not known. Switching off was not tried. The test `signin` of image 31468c7 signs out with such a helper and passes. On its screen beonux-a9 was back on the desktop 15.7 and 17.9 s after signing out with such a helper | Verified | Done | P0.11 |
| F511 | Low | Product, DX and Observability | Notepad keeps an empty tab "Untitled" beside the first file that a person opens, since it keeps all tabs. With three tabs the open one is cut off at the right edge | the pictures `trip` of image 413c43f; on e8d4f98 the file took the place of the empty tab. 2026-12-31: repaired in beonux-shell 33fe250 with two tests: the first file takes the place of an unused note, and the open tab is seen whole. The next image has to show it | Verified | Partial | P1.53 |
| F512 | Low | Product, DX and Observability | With a second screen to the left of the first, the launcher opens on the wrong one, but only the first time after signing in. A second press shows it on the screen in use | seen by beonux-a9 on image e8d4f98, one wrong opening and six right ones, and missing in the picture `ai-opens` of four images, which nobody had looked at. The window reports the right screen before it is shown, so none is set. With one more line that sets it, the first opening was right, seen once by call; not tried by key. Four other panels of the desktop open on the right screen. Repaired in beonux-shell 660d32e with a test of the order of the two steps. 2026-12-31: beonux-a9 saw it right on image 96bdd56 | Verified | Done | P1.35 |
| F513 | Low | Product, DX and Observability | After "Keep My Edits" in Notepad the text no longer has the keyboard: letters typed next do not appear until a person clicks into the text | seen by beonux-a9 on image 31468c7; nothing that was written is lost. Repaired in beonux-shell 660d32e: the text asks for the keyboard after the question. 2026-12-31: beonux-a9 saw it right on image 96bdd56 | Verified | Done | P1.53 |
| F514 | High | Security and Supply Chain | The rules that keep messages, the clipboard and the password window out of a shared screen were never written to their file, while System Settings said that they are on. The colours of windows did not arrive either | found by beonux-a9 on image 31468c7: no file `private.kdl`, and an empty `colors.kdl`. Two callers wrapped a command twice since beonux-shell 698e90d, and two tests had a stand-in in its place. The panel under the clock, which lists messages, was not marked as private, and the launcher could list what was copied. With the colours the shadow of windows went away, for want of the word `on`. Repaired in beonux-shell 74d1454, 4ffc75e and 08121f5 with tests that failed before; the image test reads both files. In a live shared picture beonux-a9 saw four of four private things before, and none of six after. The launcher lists a copied word before and after sharing and not during it, and a password window is empty for the others in "Show All Windows". On the image of e4597cb beonux-a9 saw all of it right again, after a sign-out and a restart too; there the Wi-Fi password was not tried | Verified | Done | P1.41 |
| F515 | Low | Verification and Reliability | xdg-desktop-portal-wlr 0.8.4, the program that shares the screen, crashed three times when a sharing session ended. It is back within 0.3 s, and the next sharing worked each time | seen by beonux-a9 on image 31468c7; a fault of that package | Verified | Open | P1.41 |
| F516 | Low | Product, DX and Observability | As long as nothing is released, the window of Software Update shows ten technical lines with "code 404" and says that the search did not work. System Settings says "No updates yet" for the same | seen by beonux-a9 on image 31468c7; it goes with the first release. 2026-12-31: beonux-a9 saw "No updates yet" on image 96bdd56, also after "Look now" | Verified | Done | P0.10 |
| F517 | Low | Product, DX and Observability | Where the password window stands, the others see its soft shadow in a shared picture. It has no words in it | seen by beonux-a9 on the image of e4597cb. 2026-12-31: repaired in beonux-makiniri 20c993c with a test on a virtual screen that failed before. The next image has to show it | Verified | Partial | P1.41 |
| F518 | Medium | Architecture and Features | Sharing the screen does not always start, mostly the first time after the computer was started: the others see black, and the person has to share again. Nothing is lost and nothing private is shown | beonux-a9 on the images of e4597cb and be24512 with a test client: at the first share after a start of the computer 2 of 5 failed, of all others 1 of 72; the next one always worked. xdg-desktop-portal-wlr 0.8.4 ends with "create_frame sent before the previous frame was destroyed"; its authors closed issue 404 about it, and 0.9.0 was not tried | Verified | Open | P1.41 |
| F519 | Low | Product, DX and Observability | A second click on "Private lookups" while the password window is open asks for the password once more, although the switch is already right | seen by beonux-a9 on the image of e4597cb. 2027-01-01: repaired in beonux-settings 2338aff; to be seen on an image | Verified | Partial | P1.54 |
| F520 | Medium | Security and Supply Chain | Whoever presses the eye beside a password while the screen is shared shows the password to the others, on the lock screen and in Change Your Password; other forms were not tried. Without the eye they see dots, which show how long it is, and the password window of the system is left out whole | seen by beonux-a9 in a live shared picture of the image of e4597cb. Idea for 0.0.2: no eye while the screen is shared. Repaired in beonux-shell 660d32e: no field of the shell has an eye while the screen is shared, and a shown word goes back to dots. 2026-12-31: beonux-a9 saw it right on image 96bdd56 | Verified | Done | P1.54 |
| F521 | High | Security and Supply Chain | "Clear" in the clipboard's history promises to delete everything for good, but a second program, cliphist, kept a copy of every word and picture in the person's own folder. Its package switched itself on, and nobody had chosen it. Words marked as secret, as password managers can do, were in neither store; tried with the mark, not with a real password manager | measured by beonux-a9 on the image of e4597cb: nothing left in the desktop's store, all of it in the second. With that service off, copying, pasting, the history and "Clear" worked. The package is out, and `beonux-search` asks the desktop's store, with a test that failed before; the image test looks for a second store. Passed on the image of be24512, and beonux-a9 found no word left after "Clear", a sign-out and a restart | Verified | Done | P1.54 |
| F522 | Medium | Architecture and Features | After deep sleep the test machine showed no picture with its usual virtual graphics card. With another one, the same image showed the lock screen, and the password opened it. It locks before it sleeps. Nobody has seen it wake on real graphics, nor from the light sleep that many newer laptops use | On [dev.324](https://github.com/beonux/beonux-core/actions/runs/53251323895/job/164916371566) QEMU reached S3. The system returned from sleep on the same boot, the shell answered and the session reported locked. The screen still displayed no desktop, so the test stopped before password entry. Both guest and host recorded virtio GPU error 0x1203. A9 previously saw a visible lock and successful unlock with bochs-drm. Keep the accelerated path, compare standard VGA, and check a real lid and GPU. | Verified | Open | P1.39 |
| F523 | Low | Product, DX and Observability | When a timer or an alarm rings while the screen is locked, the lock screen does not say why. The person hears it and sees the reason after signing in | seen by beonux-a9 on the image of be24512: both rang with the Clock closed and the screen locked, by the record of the player; nobody listened. beonux-shell b493914 shows the kind and the time on the lock screen, with the two buttons of the card; Beonux Clock writes the file for it. 2026-12-31: beonux-a9 saw it right on image 96bdd56 | Verified | Done | P1.54 |
| F524 | High | Security and Supply Chain | The licence record of beonux-shell named only Sebastien Rousseau and MIT or Apache-2.0 for every file, while 2166 of its 3342 files are unchanged files of Dux Shell, under MIT, and some sounds and pictures have other licences again. The licence file of Dux Shell was there all the time | found by beonux-a9 at 08121f5, by comparing the files with the revision in `upstream.lock`. `REUSE.toml` is made from the comparison with Dux Shell, and CI fails when it is old (ac449b5) | Verified | Done | P1.54 |
| F525 | Medium | Verification and Reliability | `make DESTDIR=... install` of beonux-shell wrote its service into the home of whoever builds a package, over their own one, and gave no error. The package of Beonux does not use it | tried by beonux-a9 at 08121f5. The service goes below `DESTDIR`, and CI installs into an empty folder and looks at each file (ac449b5) | Verified | Done | P1.54 |
| F526 | Medium | Performance and Resources | The image held parts that nothing uses: a second updater with its four helpers, a service for priorities without any rule, the tools that build a start file, files for building programs, and the texts of languages that cannot be chosen. A timer asked the network for the keys of Arch's packagers | read from a running image 0.0.1-dev.259 by beonux-a9. Taken out of 0.0.1-dev.263: its two image files together are 181 MB smaller than those of dev.261 (3,472 instead of 3,654 MB), and the limit for a test build went from 1,900 to 1,800 MB. podman and distrobox are still there without a user, and wait for the owner | Verified | Partial | P1.24 |
| F527 | Medium | Product, DX and Observability | Beonux AI offered a permission to change system settings, in the launcher and in System Settings. The choice was saved and nothing read it: the assistant cannot change a setting | read in `beonux-assist` on 2026-12-31. The switch, the option and its words are out of beonux-ai (ae17dd4), and a test compares the permissions that are offered with those that are asked for. System Settings has no such switch any more (its CHANGELOG), and image 96bdd56 has both | Verified | Done | P1.48 |
| F528 | Low | Product, DX and Observability | `makiniri validate` took a misspelt section of the settings without a word, and words on the command line that mean nothing ended with the status 0 | tried on 2026-12-31 with `layoot {}`. Both are told now, on beonux-makiniri b37261d. Its test passes, and image 96bdd56, which has the repair, passed every image test on 2026-12-31 | Verified | Done | P1.54 |
| F529 | Low | Verification and Reliability | The pages and packages of beonux-shell said that the finished program is under the GPL-3.0 because of the library go-udev, which left on 29 December | compared with `go.mod` on 2026-12-31. Corrected in ee19610; a test fails when a page names a library that is gone | Verified | Done | P1.54 |
| F530 | Medium | Verification and Reliability | The shell wrote a colour for the ring of windows that the window manager never read. Since the window manager names such lines, the sign-in test of a whole image stopped there | image c0bfc00, 2026-12-31. The line is gone in beonux-shell 5f52bf7, whose own test now refuses it; image b80d6e5 passed the sign-in test | Verified | Done | P1.54 |
| F531 | Medium | Product, DX and Observability | With two screens and a row for each, the second screen shows the shadows of windows that wait outside the edge of the first one | beonux-a9 on image b80d6e5, 2026-12-31, twice, light and dark. All shadows are drawn on every screen. The repair is beonux-makiniri c48e8a8, with tests on virtual screens. 2026-12-31: beonux-a9 saw it right on image 96bdd56 | Verified | Done | P1.55 |
| F532 | Low | Product, DX and Observability | The strip with Width, Keep in view, Hide and Close, which shows itself once at the first start, stays when its window has scrolled away, and covers the tabs of another one | beonux-a9 on image b80d6e5, 2026-12-31. The repair is beonux-makiniri c48e8a8, with tests on virtual screens. 2026-12-31: beonux-a9 saw it right on image 96bdd56 | Verified | Done | P1.55 |
| F533 | Medium | Verification and Reliability | The tests of an image gave their virtual computer ten seconds to start, and its report crashed when it did not. Nobody could say whether Beonux or the test was at fault | image b80d6e5, 2026-12-31: `store` once and `screens` twice. It gets a minute now, and the exit status is named. Its test passes, and image 96bdd56, which has the repair, passed every image test on 2026-12-31 | Verified | Done | P1.54 |
| F534 | Medium | Security and Supply Chain | The packages of eight repositories did not carry the licence texts of the libraries inside their programs | the trial releases of 31 December, read package by package. Each package has them now, and in the shell a list that gives the same 62 Go libraries as its CycloneDX file (trial 52968814757) | Verified | Done | P1.46 |
| F535 | Medium | Product, DX and Observability | `make uninstall` in several repositories deleted a whole folder, also files that somebody else had put there | read in the Makefiles, 2026-12-31; the owner: only own files. It names each file now, and a test puts a strange file beside them that has to stay | Verified | Done | P1.25 |
| F536 | Medium | Verification and Reliability | The way from a tag to a draft had never run as a whole, because `main` is empty and GitHub starts such a workflow by hand only from there | `release.yml`, 2026-12-31. A change of it on a night branch is a trial now, with everything except the draft; the first run has to show it. The trial of the whole way passed at 0b0cc9f (run 52989157497), up to the draft | Verified | Done | P1.25 |
| F537 | Medium | Verification and Reliability | A terminal process that runs out of open files ended with every shell in it. Reckoned from a test with a lower limit, that is at about 80 windows | beonux-terminal, 2026-12-31. b1349b9 raises the limit, gives programs the old one, and refuses a window when there is no room; a test asks for 12 windows with 200 files | Verified | Done | P1.35 |
| F538 | Low | Product, DX and Observability | The launcher shows Notepad twice, and the entry without a file answers Too few arguments | beonux-a9 on image b80d6e5, 2026-12-31; for 0.0.2. 2027-01-01: without a file the entry opens the notes. Left: see it on an image | Verified | Partial | P1.34 |
| F539 | Low | Product, DX and Observability | An empty note that was made in English keeps the title Untitled when the desktop speaks French | beonux-a9 on image b80d6e5, 2026-12-31; for 0.0.2. 2027-01-01: a note without a name is saved without one. Left: see it on an image | Verified | Partial | P1.32 |
| F540 | Low | Product, DX and Observability | The gate for the Go code of the shell ended with a traceback in a fresh clone | beonux-a9, 2026-12-31. beonux-shell 374b17d names the command that is missing | Verified | Done | P1.25 |
| F541 | Critical | Verification and Reliability | The image from d8b9e65 showed only the wallpaper: no bar, no dock and no welcome. A property of the button of The Wiser One had a name that Qt keeps for itself, and one refused file took the whole desktop along. The drawings before had shown only the card and the break | run 52976977961, five test cases red; repaired in beonux-shell 9f319ce, and beonux-a9 saw the bar on an image dev.267 with it. New check: `make load-shell` loads every file in Qt, on each change | Verified | Done | P1.55 |
| F542 | High | Product, DX and Observability | A break showed neither "Remind me in 5 min" nor "End break"; only Escape ended it. Their row and the buttons waited for each other to be seen | beonux-a9 on an image dev.267, 2026-12-31; repaired in beonux-shell a30f073, with a test that refuses such a pair in every file. Seen right on image `0.0.1-dev.273` by beonux-a9, 2026-12-31 | Verified | Done | P1.55 |
| F543 | Medium | Product, DX and Observability | Windows began to move at their highest speed, a new one came without a movement, and the seven springs of our settings file were never read | the source of beonux-makiniri c48e8a8; repaired in ebcc7b6 (D300). 34a3954 counts late pictures: ten windows and a held key gave 1 of 48 on a virtual screen. To be seen on a real screen, with the time for a picture measured | Verified | Partial | P1.37 |
| F544 | Medium | Security and Supply Chain | The guard handed on every member of what a tool server says about itself and its tools, except the instructions it knew. An order to the model under another name would have reached the agent | The dev.323 image [package list](https://github.com/beonux/beonux-core/actions/runs/53247063735/job/164895518543) includes tunnelward-guard 0.0.1-1. Its recipe builds b6dc845, which contains the [reviewed fix 656d126](https://github.com/sebastienrousseau/tunnelward/compare/656d126...b6dc845). | Verified | Done | P1.57 |
| F545 | Medium | Product, DX and Observability | After "Stop" on the lock screen the button kept the keyboard, so the next letters of the password were lost | beonux-a9 on image 96bdd56, 2026-12-31; its repair is in beonux-shell, with a test, and worked in the running machine. Seen right on image `0.0.1-dev.273` by beonux-a9, 2026-12-31 | Verified | Done | P1.54 |
| F546 | Low | Product, DX and Observability | A tap on empty space above a short text in a terminal opens the keyboard on the screen, though nobody wants to write there | beonux-a9 on image 96bdd56, 2026-12-31, twice of two. 2026-12-31: repaired in Terminal. Left: see it on an image | Verified | Partial | P1.42 |
| F547 | Medium | Product, DX and Observability | On a screen of 1280 by 800 a window at half or a quarter of it was cut at the right, and buttons were lost: in Clock, Calendar, Preview and System Settings at a quarter, in Clock also at half. In Notepad the state of the file was cut in French | beonux-a9 on image `96bdd56`, 2026-12-31. Repaired and held by tests: Notepad in beonux-shell `6103aec`, Clock `3619a64`, Calendar `60c4d69`, Preview `caec43a`. System Settings `64db55c`, Terminal `c8172bc`, Video Player `77ede27`, Audio Player `dbe2e0a`. Clock, Calendar, Preview, System Settings and Notepad were seen in French at a quarter on image 0.0.1-dev.275 and nothing was cut; the two players and Terminal are to be seen on the next one | Verified | Partial | P1.55 |
| F548 | Medium | Security and Supply Chain | A second look by the session beonux-qr at the questions about an agent and its tools found that a press could count which the person had not meant for them, and that a part of what a tool is given could be missing on the card | tests in beonux-makiniri and beonux-ai that failed before, 2026-12-31. Repaired in two rounds, the last in beonux-makiniri `dc00cfa` and beonux-ai `fc3bd41`. Seen right on image 0.0.1-dev.281 (`98af67d`), whose ten test cases and pictures all passed, 2026-12-31: the case `signin` asks and answers as a person does | Verified | Done | P1.57 |
| F549 | Medium | Product, DX and Observability | The guard counted an agent that had ended abruptly as one that still runs | beonux-a9 on image 0.0.1-dev.275, 2026-12-31. Repaired at `e5294a4` with a test that kills a real guard; beonux-terminal saw it right with System Settings `8cf6fe1`. Seen right on image 0.0.1-dev.281 (`98af67d`), whose ten test cases and pictures all passed, 2026-12-31 | Verified | Done | P1.57 |
| F550 | Medium | Performance and Resources | The lock screen stayed black for more than three seconds while a program loaded one gigabyte. Without such a load it needs a tenth of a second | beonux-a9 on image 0.0.1-dev.273, 2026-12-31. Cause seen on 0.0.1-dev.288, 2027-01-01, while 5 GB were written: the lock waits for three files before its first picture, the cache of Qt Quick for the graphics, `/etc/pam.d/dankshell-u2f` and the blurred wallpaper, and the key starts a program that is read from the disk first. The old picture stays for about 7 s and the screen is black for 8 to 11 s; it locks. For 0.0.2: a first picture without any file, the PAM files asked beside the main thread, and a key that starts no program | Verified | Open | P1.14 |
| F551 | High | Security and Supply Chain | The check of an update had gaps beside beonux-upgrade. No version was released with them | the session beonux-qr, 2026-12-31, confirmed by beonux-core and beonux-terminal. Repaired here and in beonux-upgrade `cd2c68a`, with tests of the build and of the finished image. Seen right on image 0.0.1-dev.281 (`98af67d`), whose ten test cases and pictures all passed, 2026-12-31 | Verified | Done | P0.8 |
| F552 | High | Security and Supply Chain | The installer could not tell two disks of the same kind apart, took the only disk without a question also when it was outside, and copied what somebody had put beside the system of the key | The installer tests distinguish disks with matching models, refuse to erase disks that changed places and identify a lone external disk. The dev.323 [4096-byte installation](https://github.com/beonux/beonux-core/actions/runs/53247063735/job/164903752786) and [512-byte installation](https://github.com/beonux/beonux-core/actions/runs/53247063735/job/164903752823) started from the installed disk and checked that none of the nine extra files on the USB stick had reached it. | Verified | Done | P1.5 |
| F553 | High | Security and Supply Chain | The script that signs a release believed the name of a tag. It left old sums in the notes, and an upload that broke off could not be repeated | the session beonux-qr, 2026-12-31, with three tests that failed. Repaired in two rounds, with 19 tests on real tags and signatures. The rule on GitHub that only the owner makes tags `v*` is set since 2026-12-31 | Verified | Done | P0.7 |
| F554 | High | Security and Supply Chain | With Secure Boot on, the first update with a newer systemd would have left a computer that does not start: a service of systemd puts its own start menu over ours, and that one carries no signature | the session beonux-qr, 2026-12-31, read in the source and in three build logs; no computer was started with it. The service is off, a test holds it, and the image test `secureboot` asks for it. Seen right on image 0.0.1-dev.281 (`98af67d`), whose ten test cases and pictures all passed, 2026-12-31. beonux-a9 also updated a computer with Secure Boot on, with keys made for the trial, from dev.279 to dev.280 | Verified | Done | P0.7 |
| F555 | Medium | Security and Supply Chain | An installed computer keeps the start menu that it was installed with, also when systemd repairs a fault in it | follows from the repair of F554. A later version has to bring a signed one as a file of the release, and beonux-upgrade has to put it in place | Verified | Open | P0.7 |
| F556 | Medium | Verification and Reliability | Keys that somebody typed before the installer asked counted as the answer: a 2 chose the second disk before the list could be read | beonux-a9 on image 0.0.1-dev.279, 2026-12-31. Repaired: before each question the installer throws away what was typed, held by a test on a terminal that failed without it. Seen right on image 0.0.1-dev.281 (`98af67d`), whose ten test cases and pictures all passed, 2026-12-31; beonux-a9 typed "2", "us" and half a line too early, and all of it was forgotten | Verified | Done | P1.5 |
| F557 | Medium | Verification and Reliability | An app shows no window for up to half a minute, and says nothing, while the desktop portal does not answer | beonux-terminal, 2026-12-31: with the portal stopped System Settings had no window after 23 seconds, otherwise after 0.3. It fits a window that did not come in one test of image 0.0.1-dev.279, which is not proved. System Settings and Terminal now wait one second for it and then go on without it (settings `2cad2b5`, terminal `1f5291e`); the other apps still wait. The test asks the portal when a window is missing. On image c0bdbac, 2027-01-01, with the portal stopped, all eight apps have their window after 1.2 to 1.7 seconds (beonux-a9; Terminal and System Settings on 98af67d) | Verified | Done | P1.14 |
| F558 | Low | Performance and Resources | The first film or song of a new person begins after 3.5 to 4 seconds, because GStreamer lists its parts then, and it writes that list again at most starts | beonux-a9 on image 0.0.1-dev.279, 2026-12-31. A list that comes with the image would close it. 2027-01-01: beonux-a9 measured 1.24 s in place of 2.66 for the first song; `beonux-media-list.service` makes the list after each sign-in | Verified | Done | P1.14 |
| F559 | Low | Product, DX and Observability | In French the names of what lies on a disk stand in English quotes in the installer | beonux-a9 on image 0.0.1-dev.279, 2026-12-31. 2027-01-01: the quotes go through the table of texts, with a test | Verified | Done | P1.5 |
| F560 | Medium | Product, DX and Observability | `dot ai install` ended with "install failed" and no reason for every tool that mise brings: the image had left out the file with their versions | beonux-a9 on image 0.0.1-dev.279, 2026-12-31. With the file laid back OpenCode was there after 14 seconds. Repaired, with a test that failed before. Seen right on image 0.0.1-dev.281 (`98af67d`), whose ten test cases and pictures all passed, 2026-12-31; beonux-a9 had OpenCode after 12.5 seconds, without help | Verified | Done | P1.14 |
| F561 | High | Product, DX and Observability | The guide to the USB key leaves out steps that a stranger needs: the key of Beonux for Secure Boot, the first password, that it holds again after the installation, and the check of a release | beonux-terminal read LIVE-ISO.md and USER-MANUAL.md as a stranger, 2026-12-31, and compared them with the installer. Both are written anew after the words of the installer; the steps in the firmware were tried in a virtual computer only | Verified | Partial | P1.5 |
| F562 | Medium | Product, DX and Observability | Pages told of programs and options that do not exist, and called 0.0.1 a source preview | the same reading. PRODUCT-EXPERIENCE.md is written anew after the programs and the image tests; README, RELEASE-CHECKS and VERIFYING say what stays right after the release | Verified | Done | P1.5 |
| F563 | High | Security and Supply Chain | The key for the second signature was not among the files of a release, so a person with only the downloads could not check it, and the page named a file that a release does not have | beonux-terminal read VERIFYING.md against release.yml, 2026-12-31; the list of two trial releases shows it. release.yml adds `update-key.pem`, the page names each file, and a test holds both together. The trial release of 740dc01 (run 53051282289) lists it, with the hash of the key in the source | Verified | Done | P1.5 |
| F564 | Medium | Product, DX and Observability | The page for Macs did not say that "No Security" counts for macOS too, nor how to undo it, nor which Macs it is for | the same reading; the words are from Apple's pages and the handbook. Nobody has tried it on a Mac | Verified | Partial | P1.5 |
| F565 | High | Architecture and Features | NVIDIA is not in 0.0.1, though D145 says that it is | beonux-terminal compared the decision with the image, 2026-12-31: the release builds x86-64-v3 without the driver, and nobody has such a card to try it. README and HARDWARE.md say now that it is missing. D150 wants the owner asked again before 0.0.1. 2027-01-01: D316 leaves it out, and docs/HARDWARE.md, the website and the handbook say so | Verified | Done | P1.9 |
| F566 | Medium | Product, DX and Observability | The packages bring manual pages, and the image takes them out and has no reader for them, so `man beonux-update` fails on Beonux itself | the same reading: `RemoveFiles` in mkosi.conf. A reader is a new package and needs the owner's yes by name. For 0.0.2 | Verified | Open | P1.5 |
| F567 | Medium | Architecture and Features | The profiles znver4 and x86-64-v4 lack `sof-firmware`, so newer laptops could be silent with them | the same reading. No release holds these images. Repaired: the package is in `mkosi.conf.d/x86-64.conf`, for every image for a PC, held by a test | Read | Done | P1.39 |
| F568 | High | Security and Supply Chain | A rule in `.aiignore` or in the permissions could leave nothing out, without a word: `~/private` or a whole path in the list, `/private` in the permissions, and `**/private/**` for a folder right in the home folder. A damaged list ended the search with an error | the new test for F78, 2026-12-31, which failed 578 times before the repair. Files are read only after a person allows it, and no version was released with it. Repaired; the speed is the same | Verified | Done | P1.19 |
| F569 | Low | Product, DX and Observability | A Return typed too early closed the installer's window before a person could read that Beonux is installed. The guide did not say that ERASE must be in capital letters, nor that the field for the passphrase goes away while it is checked | beonux-a9 followed `docs/LIVE-ISO.md` word for word on image 98af67d, 2026-12-31. Repaired: the window forgets early keys, with a test that failed before on macOS and Linux, and the guide says both. On image c0bdbac beonux-a9 pressed Return early six times, and the last words stayed until one more | Verified | Done | P1.19 |
| F570 | High | Verification and Reliability | An image could lack drivers in its start system by chance, among them those that open the encrypted disk: such a computer never starts after the installation. mkosi reads what a module needs up to its name; our kernel writes the name first, so the needs of the last module on a list were lost, and the order of that list is random | image 740dc01, 2026-12-31: `install` and `secureboot` did not start, `tee` and `asn1_encoder` were missing; 98af67d with the same 669 packages lacks nothing. The real mkosi on the modules of our kernel: 38 of 200 builds incomplete, 0 of 200 with the repair in `scripts/install-mkosi.sh`. `scripts/check-start-drivers.py` now refuses an image where a driver lacks what it needs: it passes 98af67d and stops 740dc01. Image c0bdbac (0.0.1-dev.283) is built with the repair: the check passes it, and all ten test cases are green. By reading, the newest mkosi has the fault too; the owner decides about a report | Verified | Done | P1.19 |
| F571 | High | Performance and Resources | Beonux Terminal goes over its limits under a long load: 48.2 MB of its own memory after 19 minutes with eight tabs that write without a pause, still rising, where 40 is the limit, and about 6 % of a core where 5 is. Nobody knows where the memory ends | beonux-a9 on image 0.0.1-dev.281 and beonux-terminal on the GEEKOM, 2026-12-31. At rest it has 13.4 MB. The holes that the history leaves are the cause; with a repair the whole app stayed between 25.8 and 26.3 MB for eleven minutes, where the version of today rose from 29.2 to 35.0. Terminal `ea5029d` has the repair, and the image takes it. The load: two thirds of it is reading the text, about 2.7 MB a second; a reader that wakes less often saved nothing and made hurried programs slower, so it was thrown away. Left: the same long run on an image, a second look at the change, and a faster engine for the load (D312) | Verified | Partial | P1.19 |
| F572 | High | Product, DX and Observability | The file for the USB stick could not be written as the guide says: Fedora Media Writer and balenaEtcher do not unpack `.zst`. They put it on the stick as it is, and no computer starts from that | beonux-github-io read the source of Fedora Media Writer 5.3.2 and balenaEtcher 2.1.12 on 2027-01-01, and beonux-core read it again. The release publishes `.raw.xz` now, which both unpack, made of the image that the tests saw and compared with it byte for byte; the signing and the pages follow, and a test holds the name together. Left: a real stick, written with both programs | Read | Partial | P0.6 |
| F573 | Medium | Product, DX and Observability | After a change of the keyboard layout in System Settings, the sign-in screen uses the new layout at once and the passphrase of the disk keeps the old one, and nothing says so. Whoever presses the same keys as before is refused | beonux-github-io and beonux-a9 on image 0.0.1-dev.288, 2027-01-01. A note on that page is written in both languages and waits for the owner's yes | Verified | Partial | P1.19 |
| F574 | High | Product, DX and Observability | The guide said that capital letters, spaces and dashes of the recovery key do not matter. That holds when the installer asks for it back, and not when it opens the disk: without its dashes the disk stays closed | beonux-a9 on an installed disk of image 0.0.1-dev.288, 2027-01-01; docs/LIVE-ISO.md and docs/USER-MANUAL.md corrected on the same day. beonux-a9 tried capitals with dashes on the same disk as well: refused. That the disk takes the key without dashes too is for 0.0.2 | Verified | Done | P0.6 |
| F575 | Medium | Verification and Reliability | The release notes take the first highlights of the change log and said nothing about those they left out: two stood there twice, and the warning about an early version would have been missing | beonux-github-io on e42d34ae, 2027-01-01; scripts/release.py refuses more than four, tests/test_release.py | Verified | Done | P0.3 |
| F576 | Medium | Product, DX and Observability | An update whose first signature is wrong is refused, and the person reads that the search did not work and to try again later. That sounds like a bad connection. The image test looked for the old words and failed, while its stand-in still answered with them | run 53086694908 of e42d34a, 2027-01-01; cause by beonux-qr: beonux-upgrade 7a06497 sends the reason to the journal. The test reads the reasons there and the stand-in answers like the program. beonux-upgrade 7c4107de says it in a sentence of its own, and the test asks for that sentence | Verified | Done | P0.11 |
| F577 | Low | Performance and Resources | Signing wrote each start program beside the old one, so the old ones stayed in the free space and made the download 173 MB larger | beonux-terminal signed the real image of b8a5732 with throwaway keys, 2027-01-01; scripts/sign_image.py fills the free space with zeros, tried with the real mtools on a small disk, tests/test_sign_image.py | Verified | Done | P0.7 |
| F578 | Low | Product, DX and Observability | A window that stands alone jumps to a new width. Only its place moves evenly, not its size | beonux-a9 on image e42d34ae: the last changed picture came 42 to 68 ms after the key, and with two windows the movement took 380 to 396 ms. So beonux-makiniri was made: glide.rs keeps a place for each window and no size, and ADR 0066 does not name size. An even change needs a way to draw a window while its program is still at the old size, which is new work for 0.0.2 | Verified | Open | P1.37 |
| F579 | Medium | Performance and Resources | Each start lost about 0.8 seconds: the start partition was mounted only when a second was over, and the sign-in screen waited for it | After the mount limit was raised, A9 found the delay gone in 15 of 15 starts. In the last of the [five starts of dev.323](https://github.com/beonux/beonux-core/actions/runs/53247063735/job/164903752756), the EFI filesystem check started at 1.005 s and took 142 ms. The mount began at 1.182 s, 35 ms after the check ended. Median userspace time was 1.97 s. | Verified | Done | P1.24 |
| F580 | Medium | Product, DX and Observability | In French at the largest text size a hint at the lower edge of the launcher lay on a button, and letters touched the edges of a row | beonux-a9 on image e42d34ae at 1280 by 800; repaired in beonux-shell efdb940, with tests that fail with the old numbers. To be seen on the next image | Verified | Partial | P1.39 |
| F581 | Medium | Product, DX and Observability | At the largest text size typed words were cut in fields, names lay on other tiles in the control centre, filters lay on other words in the system monitor, and a symbol of Notes went over the edge; the list of keys was English on a French computer | beonux-a9 opened every panel at 1280 by 800 on image e42d34ae; repaired in beonux-shell a2c419b, 08f8bd6 and 21e1ce5, with tests, and seen by beonux-a9 in its machine, signs of media keys that showed as boxes included. e601c05 takes the red from the disk page for the system that is always full; not seen on a screen yet. The memory column of the system monitor stays cut in a narrow window. To be seen on the next image | Verified | Partial | P1.39 |
| F582 | High | Security and Supply Chain | No release could be drafted: collecting the source stopped for 21 parts, and what it kept took 12.8 GB, where GitHub takes files under 2 GiB. Sums were reckoned without the files that a project leaves out of its archives, and the whole history of each repository was kept | Trial release 53093766816, 2027-01-01. Repaired: sums as makepkg reckons them, one version instead of the history, files of 1.9 GB at most, and a check of its own that needs no image; ten of the 21 parts tried for real. beonux-qr then found that the libraries of six Rust programs of others were in no list; they come along now, tried for real, and a recipe that fetches by itself stops the release. It also found that changes which a recipe takes out of a history, as Qt does, were missing; each is kept as a patch now. Only the one version is asked for, so servers give it: 29 of the hardest recipes came whole in six minutes, with 13 such changes. The whole list and the draft are still to be seen | Verified | Partial | P1.46 |
| F583 | High | Verification and Reliability | At some starts no login screen came, only a login in text. The watch for the first password waited for the account and the account waited for the watch, so systemd left one of them out, another one each time | image 84d8292, CI run 53129732453, 2027-01-01; in every image since c72bf1d of the same morning. Shown with `systemd-analyze verify`, gone after the repair; a test holds it, and every image test now fails when systemd finds such a circle. To be seen on the next image. Seen on `7d077fc`: the sign-in test passed, and beonux-a9 had a login screen at five of five starts | Verified | Done | P1.39 |
| F584 | High | Verification and Reliability | The layer in memory that a disc needs was laid over ordinary disks too, so whatever a person saved would have been gone after a restart | image 0e12f9b, CI run 53132749145, 2027-01-01, in that image only: five tests stopped on it. Since `7d077fc` ordinary disks keep what is saved: starts, update and rollback passed in run 53137926217. The same repair left the layer out on a disc as well, because systemd reads a disc through a device that says it can be written; the drive itself is asked now, with a test, and image `bea6863` started from a disc | Verified | Done | P0.2 |
| F585 | Medium | Product, DX and Observability | System Settings did not open once when the desktop was asked for it, without a word in the log | image 84d8292, trial release 53129732407, 2027-01-01; once, and the cause is not known. The desktop threw away what the app says; from `5688a1c` of beonux-shell on it stands in the log. beonux-a9 opened it about 80 times on dev.299 without a miss, five of them right after a sign-in on a busy computer | Verified | Open | P1.39 |
| F586 | Low | Product, DX and Observability | For about a second after a sign-in an app from the store stood in the dock in another size, with the picture of its maker | seen and measured by beonux-a9 on image dev.303, 2027-01-01. The dock waits for the list of icons now, five seconds at most (`f14a0db` of beonux-shell). To be seen on the next image | Verified | Partial | P1.1 |
| F587 | Medium | Verification and Reliability | No image test had ever started Beonux without a network | found by beonux-github-io while it listed the states that have a test, 2027-01-01. The case `starts` ends with a start without a network card: a person signs in, an app opens, and nothing may have failed. It passed on image `1b63fd0`. The account exists already by then, so the case `screens` runs without a network card from its very first start now, with the first password. It passed on image `3a9b576` (run 53166516912) | Verified | Done | P0.2 |
| F588 | Medium | Product, DX and Observability | The open pill lay over the title and the buttons of its window | seen by the owner and beonux-github-io on image dev.303, 2027-01-01. The window makes room now (`3b32e21` of beonux-makiniri): a test moves a real one 51 points down and back. Seen right on image `1b63fd0`. While Super was held the pill still lay over the title there; it stands above the window now (`d998752`). Seen right on image `d7ed56e`, where the window does not move either. No check had caught it, because the image test only asked whether anything is offered. It asks now that nothing of the window changes: the pictures of `1b63fd0` fail it, those of `d7ed56e` pass | Verified | Done | P1.1 |
| F589 | Medium | Product, DX and Observability | Files drew 21 symbols itself, with heavier lines than ours, and a star that was set was solid | seen by beonux-github-io and the owner on image dev.303, 2027-01-01. Each name has our drawing now (`c01429f` of beonux-icons): GTK 4 takes none of the 21 from Files any more, and the list of required names holds them. Seen on image `1b63fd0`: the lines are even, but the star with a star inside looked heavier. It has a dot inside now (`100f0c2` of beonux-icons). Seen right on image `d7ed56e`, in light and dark | Verified | Done | P1.1 |
| F590 | Medium | Performance and Resources | Each start waited for the network, 1.9 s in our tests and two minutes without one. The image switched that service off, and systemd-networkd switched it on again with itself | found on image bea6863 by the first start without a network card, 2027-01-01. It is masked now, held by `test_no_start_waits_for_a_network`. The first start without a network card passed on image `1b63fd0` (run 53151666304) | Verified | Done | P0.2 |
| F591 | High | Verification and Reliability | A red test of the starts ended in a green run: it was once only a table of times and was allowed to fail | CI run 53143757524, 2027-01-01. Only the store may fail now, as it needs Flathub, and `test_only_the_store_may_fail_in_a_green_run` holds it | Verified | Done | P0.2 |
| F592 | Medium | Verification and Reliability | Sleep was never tried with Beonux, neither in a virtual computer nor on a real one | beonux-a9, 2027-01-01: in a virtual computer every step of it comes back, told over the network. A real sleep of two minutes ended by the clock of the computer, and an alarm and a timer that were due then both rang, on the lock screen and after sign-in; their sound was not listened to. A sleep of 19 minutes ended as well, and showed F593. The owner closes the lid of a real laptop in the test of the stick | Verified | Partial | P0.2 |
| F593 | Medium | Product, DX and Observability | After a long sleep an alarm that could not ring any more stood in front of a timer that should ring, so the timer waited until somebody signed in and closed the alarm | beonux-a9 on image dev.304 in a virtual computer, 2027-01-01: asleep from 14:14:29 to 14:33:59, the alarm due at 14:16:00 and the timer at 14:16:20. The order is repaired in beonux-clock (`f08b04a`), with a test. Two more long sleeps of the virtual computer ended right, one with both and one with a timer alone: it rang on the lock screen, and Stop worked there without a password. The app says so now. Not tried: a real computer, the sound, a whole night. To be seen on the next image | Verified | Partial | P0.2 |
| F594 | Low | Product, DX and Observability | The screen of `dot ai` said "Version vunknown" | the image test of two screens on `1b63fd0`, 2027-01-01. Our package took the folders of dotfiles and left out `package.json`, which holds the version. The file comes along now, and the image test reads the line; the whole talk was tried with the same program in a virtual computer. Seen on image `d7ed56e`: the case `screens` passed | Verified | Done | P1.1 |
| F595 | Low | Product, DX and Observability | The chosen tab of the print window had a line in GNOME's blue, not in ours | the pictures of image dev.303, and beonux-a9 in the real window on dev.305, 2027-01-01. Our rule did not name the edge of the tabs, and Adwaita's does, so ours lost. It names all four now, held by `test_the_chosen_tab_has_our_line_at_every_edge`. beonux-a9 saw the line for tabs at the top in light and dark. Seen in our colour on image `3a9b576` | Verified | Done | P1.32 |
| F596 | Low | Security and Supply Chain | Two builds of one commit differed in the archive with the files outside of `/usr`, and `compare-builds.py` stopped at a file name with a backslash | beonux-qr compared run 53143757524 with trial 53143761924 of `bea6863`, 2027-01-01: 3 of 102,391 files differ. Two hold the version. In the third, tar kept when the build last read and changed each file; shown with two equal folders, which differ before the repair and not after it. Both repaired, each with a test that failed before. Whether that was the only cause is seen when the next pair is compared | Verified | Partial | P0.3 |
| F597 | High | Verification and Reliability | Public texts say that Beonux AI answers without the internet, and no run shows the real model doing so on Beonux | found by beonux-github-io, 2027-01-01. The image test speaks with a stand-in (`scripts/vm_ai.py`), and `docs/BENCHMARKS.md` of beonux-ai says that answers, memory and Beonux itself are not measured. beonux-a9 had the real model at work in a virtual computer (F253), with no word about the network. The service may open local sockets only. Left: a run without a network card, with time, memory and each answer; or narrower words | Verified | Open | P0.21 |
| F598 | High | Verification and Reliability | The installer used to copy the start partition as blocks. The original explanation relied on a 512-byte FAT in dev.307. Its boot sector records 4096 bytes. | All four combinations of 512-byte and 4096-byte FAT and device sectors were tried on Linux. Only a 512-byte FAT on a 4096-byte device failed to mount. The installer now formats the destination and copies the boot files. The historical measurements are in IMG-2 and the installation trials in IMG-1. | Verified | Done | P1.38 |

## 7. The Plan

Marks compare with plan version 2. Items that depend on an open decision say so. No new package or crate is added without the owner's approval of it by name.

### Work Until 5 January 2027

Written by Claude Code (session beonux-core) on 1 January 2027, 22:00, from the lists of seven sessions: beonux-a9, beonux-terminal, beonux-github-io, beonux-qr, dotfiles, draft and neo. It is for every AI that goes on with the work, such as Codex and agy, and it assumes that you know nothing of what came before.

**The goal:** every task below is done and proved, and Beonux 0.0.1 can be released as soon as the owner says "ready".

**The honest view:** the work on what already exists can be finished by Tuesday. Two new apps, the Text Editor and the app store, decide whether the whole plan can. Two sessions say that they cannot both go from nothing to our standard by then (beonux-qr), and that pictures, proofs and release words need a final image by Monday morning (beonux-github-io). Nobody lowers a limit to meet the day. A task that is not proved stays open and is reported as open.

#### Part 1. Start Here

1. Read `~/Code/AGENTS.md`, then the `AGENTS.md` of the repository you work in, then parts 2 and 3 here, then your own work package in part 5.
2. Take the first task of your package that waits for nothing. Look first whether it is done already: read the newest commits on the branch. This file is older than they are.
3. Show the fault before you repair it: a test that fails. Then repair, run the gate (part 7), commit, push to the night branch, read the checks on GitHub.
4. Write what you did into the notes of your package: `~/.local/share/beonux-handover/<repository>.md`. One line for each task: done, commit, proof. Nobody else can see your session.
5. A question for the owner is short, holds one decision, and has ready answers with the recommended one first. No answer is not a yes. Go on with something that does not wait for it.

Each fact here is marked where it matters: **seen** (somebody ran or read it on 1 January) or **believed** (concluded, please check first).

#### Part 2. Rules That Nobody Breaks

Only after the owner's yes to that one thing:

- merge, tag, sign, release, publish, deploy, upload, or write to other people or projects;
- push to `main` or `feat/v0.0.1`, force-push, rebase, `reset --hard`, stash, or delete a branch;
- add a package, crate, tool, GitHub action or container image, or download a large file;
- create, rename or archive a repository, or change its description or its rules;
- show new visible words or a new design to the public. Words need a yes in English and French.

Never, by any AI:

- Erase or write a disk or a USB stick. Touch the MacBook Air. Run the installer on a real disk. Use `sudo` on the GEEKOM.
- **Install Beonux on a Mac before task IMG-1 is proved.** Starting from the stick changes nothing.
- Read or ask for passwords, the KeePassXC database, private keys, tokens, Apple's certificate or the PIN of the security key.
- Raise a limit, widen an exception list, or skip or loosen a test to get past a check.
- Go around a refusal of the permission check by another way. Tell the owner.
- Use or name the owner's private repositories.
- Say in a public text that two builds are equal, that apps are safe, that NVIDIA is supported, that Beonux AI was tried without the internet, or that Beonux was tried on a Mac, before there is a proof.
- Write about an open security gap in a commit, an issue or a public text. The private notes hold the details.

Work of others: nobody changes files in a folder where another AI is working. On 1 January these were busy: agy in the Calendar on the GEEKOM, Codex in beonux-core and in beonux-text-editor on this Mac.

#### Part 3. Where the Work Lies

- **Repositories:** `https://github.com/beonux/<name>`. Work goes to the branch `night/2026-12-31` everywhere. Three exceptions: beonux-terminal pushes to its own `feat/v0.0.1`, beonux-qr to `feat/v0.0.10`, dotfiles to `feat/v0.2.584` and `feat/v0.2.585`.
- **Commits** on the night branches are unsigned: `git commit -s --no-gpg-sign`, so that the hooks of the repository run, with the line `Assisted-by: <agent>:<model>`. The sign-off names only the owner. The owner signs everything later.
- **Push, never forced:** `git push --no-follow-tags https://github.com/beonux/<name>.git HEAD:refs/heads/night/2026-12-31`
- **Trap: the signed branch is old.** `feat/v0.0.1` of beonux-core is 260 commits behind the night branch. Whoever starts from it repairs things that are repaired already. Always start from `night/2026-12-31`.
- **Trap: old clones.** Many folders in `~/Code/Beonux/Public` are far behind GitHub, and Git refuses to merge unsigned commits there. That stays so. Fetch, and work in a worktree: `git fetch https://github.com/beonux/<name>.git night/2026-12-31 && git worktree add --detach FOLDER FETCH_HEAD`.

| Computer | What it is for | Limits |
| --- | --- | --- |
| The owner's Mac (8 cores, 16 GB) | core, shell, window manager, Settings, AI, website, handbook, Text Editor, store | one heavy job at a time. Linux windows only in the virtual computer `beonux-builder` (Lima) |
| GEEKOM A9 (Linux, 15 GB) | Calendar, Terminal, Recovery, dotfiles, every test of a whole image in a virtual computer, the sticks | one virtual computer at a time; the owner works there every day |
| MacBook Air with T2 chip | the owner's trial from the stick | the owner only |
| GitHub | building and testing images | 5,000 requests an hour for all of us together. Never ask in a loop. An image takes about two hours |

#### Part 4. The Order, Day by Day

The times are a proposal. The order is not: each step needs the one before.

| When | What has to be finished | Packages |
| --- | --- | --- |
| Friday night | the installation test is green; the two red checks of ours are repaired | IMG-1, SHL-1, AI-1 |
| Saturday | Recovery, Terminal, small faults; Calendar's pictures shown to the owner; the drawing of the store shown to the owner; the owner releases `qrc` 0.0.10 | REC, TRM, APP, STO-1, QR |
| Sunday, until 18:00 | Text Editor and store work on a trial image. **Last moment for a new head of any part** | EDT, STO, DOT-6, IMG-3 |
| Sunday night | the last image is built, all its tests are green, the trial release reaches its last step | IMG-4, IMG-5 |
| Monday | the image is tried by hand, installed on a virtual disk with 4096-byte blocks, and then on a stick by the owner; pictures, handbook, website, proofs | IMG-6, MAC, WEB |
| Tuesday | dotfiles 0.2.584, then 0.2.585 (DOT); a last image with them, tested again. Then the owner says "ready" and names the day; the release takes about nine hours | DOT, REL |

**If a new app is not ready on Sunday at 18:00,** the release moves to a later day. The owner decided on 1 January that 0.0.1 waits for both apps (D349). Bazaar stays in the image as long as the new store does not work.

**Dotfiles wait until Tuesday.** The owner decided on 1 January: no work on 0.2.584 and 0.2.585 before then (D349). As 0.0.1 waits for 0.2.585 (D341), the release cannot be on Tuesday itself. Everything else is prepared as if it were.

#### Part 5. The Work Packages

"0.0.1" says whether the release waits for the task.

##### 5.1 The Image: IMG (beonux-core)

Codex handles OS integration on `feat/nightly-v0.0.1`. The owner signs the release work on `feat/v0.0.1`.

**IMG-0. Move to the newest branch first. Done.** The comparison covered all 13 files. The nightly branch already had the offline startup and the macOS mount diagnostic. Commit `7bc22d9` carried the remaining startup checks forward. The integrated revision `9816a38` passed [OS CI](https://github.com/beonux/beonux-core/actions/runs/53226259528). Check the published branches again before each group of changes.

**IMG-1. An installation on a disk with 4096-byte blocks. 0.0.1: yes. Nobody installs on a Mac before.**
- On 2 January the GEEKOM session reported installing dev.318 (`79157a4`) in two virtual machines, one with 4096-byte sectors and one with 512. Both started from their installed disks with the stick removed. All nine foreign files stayed on the stick. The hosted 4096-byte trial passed on that same commit. [GitHub installation result](https://github.com/beonux/beonux-core/actions/runs/53216755197/job/164806001627)
- This completes the virtual installation check for dev.318. Each later candidate needs its own results. Installation on a physical Mac still awaits the owner.
- On dev.321 the installer reached the desktop on the 4096-byte disk. The next start from the recovery stick failed before the target EFI mount was logged. The hosted 512-byte and Secure Boot installations completed the recovery and disk-only restart. [PC trial results](https://github.com/beonux/beonux-core/actions/runs/53234133342)

- On dev.322 the 4096-byte target mounted from the stick and both repair shells closed. After installing the update, the guest booted the old version pinned during recovery. The trial had staged the files with the low-level installer. The desktop uses Try once to select a single boot and Keep to select following boots. Check both starts and the final recovery against the two installed versions. [Installation and boot logs](https://github.com/beonux/beonux-core/actions/runs/53241243995/job/164883962896)

- On dev.323, the [4096-byte trial](https://github.com/beonux/beonux-core/actions/runs/53247063735/job/164903752786) booted the encrypted installed disk, tried dev.324, kept it across a separate disk-only reboot, then selected dev.323 from the recovery USB. The final disk-only boot returned to dev.323 with the saved file intact. The separate [512-byte trial](https://github.com/beonux/beonux-core/actions/runs/53247063735/job/164903752823) and [Secure Boot trial](https://github.com/beonux/beonux-core/actions/runs/53247063735/job/164903752896) also passed.

**IMG-2. Check the cause of F598. Done on 2 January.** The EFI partition begins at byte 1048576 in both archived disks. Their GPTs use 512-byte logical sectors. The FAT32 boot sectors themselves record 4096 bytes per sector at offset 11. The Linux trial that reproduced the mount failure used a 512-byte FAT. Its result applies to that configuration. The changelog already describes what the installer does on the target. [dev.307 build](https://github.com/beonux/beonux-core/actions/runs/53166516912) and [dev.308 build](https://github.com/beonux/beonux-core/actions/runs/53175733260)

**IMG-3. Take the newest heads into `packages/`. 0.0.1: yes.**

| Part | In the image | Newest | What is missing |
| --- | --- | --- | --- |
| beonux-shell | `c4e4f07` | `99aaba1` | SHL-1, and `qrc` 0.0.10 must be public (QR-3). Package for it: `~/.local/share/beonux-night/qr-part` |
| beonux-terminal | `1a58603` | `6c435f0` | TRM-1 to TRM-4, then the new head |
| beonux-recovery, beonux-upgrade | older heads; Upgrade has `526613e` | `75f9f06`, `5621eb8` | REC-1, then the new head |
| beonux-calendar, -music, -video, -preview | taken in on 1 January | `599c319`, `32b99f1`, `71b7bbf`, `88d91ef` | nothing |
| dotfiles | 0.2.583 | 0.2.585 | DOT-6 |
| beonux-text-editor, beonux-app-store | not there | not ready | EDT, STO |

- After each pin: a changelog line, the gate, one push for several pins together.
- Before the last image: every pin is the newest head of its branch, or differs only in files that are not installed.

**IMG-4. One image with every test green. 0.0.1: yes.**
- Done when: the run "Build & Test Beonux Candidates" on the last commit is green in all its tests. Only `store` may fail while it asks Flathub, and then it is run again until it passes once.
- If a job is red with "API rate limit exceeded", nothing is wrong with the image. Wait an hour, then: `gh api -X POST repos/beonux/beonux-core/actions/runs/ID/rerun-failed-jobs`

The [dev.323 sign-in job](https://github.com/beonux/beonux-core/actions/runs/53247063735/job/164903752791) passed, including both native GTK buttons in the 614-point-wide header at scale two. The offline Distrobox test misread a normal cancellation as an error. The S3 trial saw the guest suspend. After the wake request the display remained inactive and the guest control port timed out. Both trials need another run. The idle guest measured 724 MB overall, 187.7 MB for the shell and 61.4 MB for the compositor against its 50 MB budget.

**IMG-5. A trial release on exactly that commit. 0.0.1: yes.**
- Done when: `release.yml`, started by hand on the night branch, is green to its job `draft`, with every file, its sums, the source list and the provenance.

**IMG-6. Try that image by hand in a virtual computer on the GEEKOM. 0.0.1: yes.** Each point needs a picture or a log.
1. On dev.318 the GEEKOM session reported completing the two disk-only starts in IMG-1. Repeat both on the final candidate, keeping the sign-in pictures for each disk. The `install` image test uses a 4096-byte logical sector and `install-512` uses 512.
2. Recovery from the stick against that disk: status, rollback, check-fs, chroot, repair-boot, each with `--efi`, also with Secure Boot on. The disk starts afterwards.
3. On dev.321, setup from the desktop and from Terminal both opened the launcher. The focused input contained `? ` in both trials. The guest had no network card and used a small local test file. Inference with a real model is point 12. [Setup screenshots and logs](https://github.com/beonux/beonux-core/actions/runs/53234133342/job/164863021073)
4. On dev.321 the 375-point GTK 3 file chooser clipped Open at scale 2. The 614-point chooser on dev.322 shows all four corners and both buttons. Its accessibility check counted the invisible margin in the GTK coordinates. Check the actions against the visible header again on the final image. [dev.321 chooser](https://github.com/beonux/beonux-core/actions/runs/53234133342/job/164863021040) and [dev.322 chooser](https://github.com/beonux/beonux-core/actions/runs/53241243995/job/164883962871)
5. The battery: shown on a laptop, not shown on a desktop computer. Needs the new shell.
6. On dev.320, the General page's application registry selected Preview for images, Video Player for films, Audio Player for audio and Notepad for text. The text choices also included Neovim. Browser and mail had empty lists because the image ships neither. The [sign-in trial](https://github.com/beonux/beonux-core/actions/runs/53226259592/job/164836760574) saves all six rows in `settings-default-apps.json`. Check the visible choices on the owner's Mac and again when Text Editor joins the image.
7. The page Apps: install and remove one app, in English and French.
8. An AppImage by double click in Files and typed in Terminal. Distrobox without `--yes`.
9. On dev.321 the same DNS question received an answer in each mode. With Private lookups on it went to 1.1.1.1 over TCP port 853. Before and after, the network's resolver at 10.0.2.3 received it on UDP port 53. The sign-in artifact keeps the three `dns-*.json` reports. [DNS trial](https://github.com/beonux/beonux-core/actions/runs/53234133342/job/164863021040)
10. The desktop checks GitHub for a Beonux release. On a new account the scheduler waits two minutes, then checks daily. Both privacy texts name it. Image [run 53215810747](https://github.com/beonux/beonux-core/actions/runs/53215810747) recorded github.com after sign-in and only the time servers before it. The recording lists names, without the calling process.
11. On dev.320, the two [display pictures](https://github.com/beonux/beonux-core/actions/runs/53226259592/job/164836760566) show the dock on the main screen alone. The [print picture](https://github.com/beonux/beonux-core/actions/runs/53226259592/job/164836760574) shows Print to File, page range and copies. The [dev.321 sign-in picture](https://github.com/beonux/beonux-core/actions/runs/53234133342/job/164863021040) shows Files, the launcher, the browser, Terminal, the store and Settings in the dock. The trial captured it before opening the test apps. Check the window handle by mouse and finger and the screens after waking. Repeat on the final candidate.
12. Beonux AI without a network card: three questions to the real model, one in French, recorded. Without this proof the texts say "The assistant whose model stays on your computer." Ask the owner before you download the model.
13. The security key once more, its PIN typed by the owner only.

**IMG-7. Smaller faults of core. 0.0.1: yes, if there is time.**
- Commit `3a9b576` fixed the checksum reader for paths with backslashes and added the regression with `system-systemd\x2dcryptsetup.slice`.
- The same commit removed access and change times from the install archive. Compare the candidate and release trial's `seen` artifacts on the same commit to check whether anything else differs (F596).
- On `9816a38`, the French privacy text uses “app” and “apps” in both paragraphs about the store.
- System Settings once failed to open (F585). In run 53129732407 the shell acknowledged the Wallpaper request, no Settings window appeared within 30 seconds and the desktop portal returned the requested settings. The old journal did not record an application error. On recurrence the VM trial saves the original screenshot, signed-in user's journal, process and window lists and bus names before trying a direct launch. Keep the original failure open until its cause is established.

##### 5.2 The Owner's MacBook Air: MAC

**MAC-1. Sound. 0.0.1: yes.** Settings shows "None found" for speakers and microphone (seen by the owner). The driver `t2bce_audio` is in the kernel.
- Waits for the owner: a photo of `cat /proc/asound/pcm`, `lsmod | grep t2` and `wpctl status`.
- If the sound card is there, write our own small profile files for PipeWire and one udev rule. Others solved it in `github.com/kekrby/t2-better-audio` (MIT): read it, copy nothing without the owner's yes. If the card is missing, read `journalctl -k -g t2bce`.
- Done when: the owner hears a sound and the microphone shows a level.

**MAC-2. Starting without typing. 0.0.1: yes.**
- The screen stayed black until words were added in the start menu. The image has the word `efi=no_disable_early_pci_dma` since `9cfedb9`. Whether that word alone is enough has not been tried on the Mac.
- The owner's step: part 6, step 3. Afterwards the decision whether the word stays for every computer or only for Macs. It switches off an early protection against Thunderbolt devices, so only Macs is safer: a small add-on that the Mac script puts on the stick.

**MAC-3. A new stick from the last image. 0.0.1: yes.** Waits for IMG-4 and IMG-6, point 1.
- Prepare the script after `/tmp/beonux-a9/write-new-stick.sh` with the new image and its sum. Its start partition has 512-byte sectors, so that macOS can open it. It refuses a wrong serial number, model or size, and a missing ERASE. Only the owner runs it, and never on the old stick.

**MAC-4. The owner's list on the Mac. 0.0.1: yes.** Camera, Bluetooth, brightness, sleep with the lid closed for a minute, Wi-Fi after sleep, and back to macOS. Works already (seen by the owner): start, sign-in, Wi-Fi, printer, wallpapers.

##### 5.3 Text Editor: EDT (beonux-text-editor)

Owner of the package: Codex on this Mac. Full order: `~/.local/share/beonux-handover/beonux-text-editor.md`. Design approved by the owner on 1 January (`docs/DESIGN.md`). Nothing is pushed yet; two commits lie in the folder (seen).

| ID | Task | Done when |
| --- | --- | --- |
| EDT-1 | Push what is there, and push at the end of every work session | the branch is on GitHub and its checks run |
| EDT-2 | Core without a window: text, undo, lines, encodings, safe writing, recovery | 100 % of its lines are tested; a power cut, a full disk, a changed file and a vanished file lose no word |
| EDT-3 | Search, replace, go to a line, colours for the named languages | fuzzing of reading, patterns and colour tables; every colour 7:1 or more in light and dark |
| EDT-4 | The window: one file, then tabs, drafts after a restart, the view menu | pictures at 1280 by 800, at 640 by 400, at scale 2, with large letters, light and dark, English and French |
| EDT-5 | Touch, keyboard alone, screen reader names | each control is at least 44 by 44 points and has a name |
| EDT-6 | Speed: 10 MB file, a line of 1 MB | numbers in `docs/BENCHMARKS.md`; if GtkTextView is too slow, show the numbers before writing a view |
| EDT-7 | README, manual in English and French, packages, release workflow, the eight categories of part 8 | `make check`, and a green trial release |
| EDT-8 | Into the image: `packages/beonux-text-editor`, `mimeapps.list` (plain text, Markdown, C, Python, shell, JSON, TOML, YAML, CSS), `scripts/vm_text.py`, `tests/test_default_apps.py` | a double click on a text file in Files opens it there, seen on an image |
| EDT-9 | An icon in beonux-icons, words in beonux-i18n, an entry in beonux-inventory | each repository's gate |

Limits: no new crate. Approved are `gtk4`, beonux-common, beonux-look and beonux-texts. Not approved: GtkSourceView, libadwaita, tree-sitter, syntect, ropey, regex and everything else. GTK on this Mac through Homebrew is a question to the owner, and not needed: use the virtual computer.

##### 5.4 App Store: STO (beonux-app-store)

Owner of the package: **beonux-a9 on the GEEKOM**, by the owner's word of 1 January, about 23:00. Nobody else starts it. Three newer decisions come before the text here (D350): the app is called "Apps"; in 0.0.1 the list is only inside the image, so there is no list from the internet and no new key; the window begins with what a person wants to do. Full order, with a list of candidates: `~/.local/share/beonux-handover/beonux-app-store.md`. Decided by the owner (D348): our own signed list of about 25 apps, mostly in Rust, each tried on Beonux; Flathub hosts the files; nothing else is shown; Bazaar leaves.

| ID | Task | Done when |
| --- | --- | --- |
| STO-1 | One page on dangers first: who signs the list, what is checked before anything is installed, which rights the app has, what happens without a network, what an old or changed list does. Then a drawing, light and dark, and the name ("App Store" is Apple's) | the owner has said yes to the drawing, by form |
| STO-2 | Core: read the list, check its signature, order by task, the state of each app, install, stop, remove. Move the code from beonux-settings `src/core/src/more.rs`, do not write it twice | a changed, unsigned, older or damaged list is refused, each with a test; the reader is fuzzed |
| STO-3 | The window: tasks as titles, one sentence, one picture, size, one button (Install, then Open), Remove | pictures in all sizes, light and dark, both languages; touch and keyboard alone |
| STO-4 | The 25 apps: try each on an image: install, open, touch, large letters, light and dark, remove | a table with one row for each app, with picture, version and date. An app without a row is not on the list |
| STO-5 | In the right moment: typing "word", "excel", "letter" or "slides" in the launcher offers Documents and the others; a file without an app asks "Install Documents to open this?"; the welcome asks once "Do you write documents?" | each was seen on an image, in both languages |
| STO-6 | For people who write apps: the rules, a template in Rust with our look, one command that tries an app on their own computer, and a pull request as the way in | a stranger's sample app goes the whole way in a test |
| STO-7 | Ship a copy of the list in the image, so that the store is full without a network. Measure what the store contacts | a recording of its network traffic, and the privacy text says the same |
| STO-8 | Take Bazaar out, after STO-2 to STO-7 work on an image. The places are in the order, and for website and handbook in `beonux-github-io-left.md`, section C | a search for "bazaar" finds only history |
| STO-9 | Icon, README, manual, packages, release workflow, the eight categories of part 8 | as EDT-7 and EDT-9 |

The list is a part of the image, so the signature of the image covers it. A key of its own comes only with a list from the internet, after 0.0.1.

##### 5.5 Calendar: CAL (beonux-calendar)

Done on 1 January, 23:10 (told by beonux-a9): commit `599c319`, every check and the trial green, design and words approved by the owner. The list below stays as the record.

Owner of the package: agy on the GEEKOM.

**CAL-1. The redesign that the owner asked for. 0.0.1: yes.** Built (seen): the full date in the bar, Day, Week, Month and Year, a year view, +, a shorter form, colours. Left:
1. Three Clippy errors (`collapsible_if`, near the press in the year or month grid).
2. The full date is cut to "1 Januar…" in the normal width. It has to be whole in English and French, also with large letters.
3. In the virtual computer the keys Ctrl+2 and Ctrl+3 and the sample events did not arrive, and several windows opened. Cause unknown.
4. New pictures of day, week, month, year, plan and form, light and dark, with coloured events. The pictures of 21:45 show only the day view without events and prove nothing.
5. The manual: sentences of 19 words at most, paragraphs of 4 sentences at most. Changelog and README.
- Done when: every gate ends with 0, `make lean` and `make bench` too; the owner has seen pictures and the new words and said yes; pushed; all checks and the trial of that one commit are green; core and the handbook have the commit.
- Limits: no app asks the window manager. No AI, no account, no online calendar in 0.0.1. Nothing of other calendars is copied.

**CAL-2. Read it as an attacker. 0.0.1: yes.** Read only, by an AI that did not write it, above all the reading of calendar files. Done when: each finding has file, line and a failing case, or the report says "none" and what was not read.

##### 5.6 Terminal: TRM (beonux-terminal)

Best on the GEEKOM. Last pushed `6c435f0` on `feat/v0.0.1`. Everything green there but the macOS job, for which GitHub had no Mac.

**TRM-1. The first task in the private note of the Terminal. 0.0.1: yes.** Done when: each case is a test that failed before, and an AI that did not write the repair has looked at the new head.

**TRM-2. 64 tabs with agents take more than 5 % of a processor core. 0.0.1: yes, the owner's limit.**
- Numbers (seen): 2.3 % at 17:50, then 6.3 to 8.0 % between 18:37 and 18:42 on a quiet computer. Memory 44.6 MB of 50 allowed.
- Cause not known. Idea: on a quiet computer each event wakes the window by itself. Count rounds and wake-ups in `app/src/view/behind.rs`, and compare `1a58603` with `6c435f0` in turn.
- Done when: `make work` ends with 0 five times in a row on a quiet computer and five times while other work runs. The limit stays.

**TRM-3. Programs that change title, state or progress without a pause. 0.0.1: yes, unless the owner says otherwise.**
- Numbers (seen): one tab 61 % of a core, eight tabs 495 %.
- Cause (believed): `app/src/window/heard.rs` calls `show_list` for each event, and `rename` does too. Note that the list changed, and draw it once in each round.
- Done when: the window stays under one core with 1, 8 and 64 tabs (`terminal-tools/events.py`), a key is still answered at once, and `scripts/measure_work.py` has a case for it.

**TRM-4. One last head. 0.0.1: yes.** Take along commit `4659771` (the manual; only on the GEEKOM, also as a patch in `terminal-tools`). Done when: all checks with macOS and the trial are green on one commit. If GitHub has no Mac: `gh run rerun ID -R beonux/beonux-terminal --failed`. Then name the full commit to the image and the handbook.

##### 5.7 Recovery and Upgrade: REC

**REC-1. The open points of `bin/beonux-recovery`. 0.0.1: yes.** Any AI on Linux. Last head `75f9f06`. The list is in the private note.
- Done when: one test for each in `tests/test_menu.py` or `tests/test_repair_shell.py` failed before and passes now; the gate, the checks and the trial are green; the real trial is IMG-6, point 2.

**REC-2. The handbook names `/dev/nvme0n1p3` in the manual of Recovery. 0.0.1: yes.** After REC-1, in beonux-wiki. Done when: `make manuals && make check` pass and a search for it finds nothing.

##### 5.8 Shell, Window Manager and Beonux AI: SHL, AI

**SHL-1. Done on 2 January; GitHub has to confirm it.** The red check of beonux-shell `99aaba1`. Seen: "REUSE.toml is not the record of these files". Do: `git add -A; python3 scripts/licences.py write; git add -A`, look at the difference, run the gate, push. Done when: the workflow "Shell" is green.

**SHL-2. A second look at `34a4197`. 0.0.1: yes.** By an AI that did not write it. In the image, `command -v qrc` answers and the Wi-Fi window shows a code.

**SHL-3. The b of Beonux inside the Wi-Fi code. 0.0.1: if there is time (a wish of the owner).** `core/internal/server/network/qr_generator.go`, `saveQRCodePNG`, `Options.Logo`. The logo is made from `quickshell/assets/beonux-symbol-black.svg`. Without it the plain code is drawn. Done when: a test reads the picture back for a name of 32 and a password of 63 characters, and for short ones, and a phone reads it from the screen.

**AI-1. The red check of beonux-ai `70cf860`. 0.0.1: yes.** Seen: `test_one_yes_is_enough_until_the_agent_gives_it_back` in `tests/test_agent.py` looks at `self.desktop.heard` before the last "Windows" is written down. Believed: the stand-in desktop answers first and notes the question afterwards, so the test wins the race now and then. Do: let the stand-in note the question before it answers. Do not add a pause. Done when: the test passes 200 times in a row on a busy computer, and CI is green.

**AI-2. French and words of `usr/share/beonux/ai/help.json`. 0.0.1: yes, as French ships.** Read all of it. Known: "stopper claude code" got an English answer, "stop claude" and "stop codex" got none (perhaps repaired in `e5233e8`). Done when: same keys, the gate passes, the owner has read the changed sentences.

##### 5.9 Our Small Apps: APP

One push for each repository, by any AI. Heads: common `70116ba`, preview `845816e`, calculator `93d6636`, video `af43cee`, clock `075a285`, music `4afe9f5` (on `night/2026-12-31-words`), typography `c67365c`, passkey `83d7bf5`. All green (seen).

| ID | Repository | Task | 0.0.1 |
| --- | --- | --- | --- |
| APP-1 | preview | Done, `88d91ef`. `docs/USER-MANUAL.md` lines 21 and 62, `README.md` line 195: say "100%"; the size is a label, the button is "As wide as the window" | yes |
| APP-2 | video, music | Done, `71b7bbf` and `32b99f1`. `README.md` line 78: "Linux 6.2 or later" | yes |
| APP-3 | music | Done, `32b99f1`. tests for WAV and AIFF in `decoder/tests/process/plays.rs`, or fewer kinds in the manual, line 9. Changelog: the desktop fetches lyrics and moving covers | yes |
| APP-4 | calculator | `README.md` line 197: add Ctrl+Q if the app has it | yes |
| APP-5 | clock | French in `app/src/fr.txt`: Le plus rapide, Le plus lent, Remettre à zéro (the owner's yes first). A test for sunrise between 72° north and south | yes |
| APP-6 | clock | `app/src/card.rs`, `Card::add`: a press meant for a missed alarm can close a timer that has just begun to ring (read, not tried) | can wait |
| APP-7 | common | `look/src/portal.rs`, `run()`: an app that answers another code than 0 gets the same words again for five seconds | can wait |
| APP-8 | calendar, video, preview, calculator | three states without a test: power cut while writing, a file that cannot be read, the first start beside the package itself. Each test fails first | yes |
| APP-9 | typography | take `1a41fd0` of `try/text-size` into the last commit | yes |
| APP-10 | all apps | twelve French words that differ between the apps. The list is with the website's session; the owner chooses each word first | yes |
| APP-11 | music | the Audio Player on a real Mac: needs the owner's Apple certificate | the owner decides |

**APP-12. One licence. 0.0.1: yes, before the release.** GPL-3.0-or-later for Terminal, System Settings, Recovery and Upgrade (D351). Clock and both players have it already. These stay MIT or Apache-2.0: in Terminal `engine`, `session/` and `border/`; in Settings `src/core`, which our installer builds in. Done when: the SPDX lines, `LICENSES/`, `REUSE.toml`, `deny.toml`, `CITATION.cff`, README, packages and install checks agree, and the gate of each repository is green. Nobody has it yet.

**APP-13. "About" and the name as the last line of the b menu. 0.0.1: yes.** Still open in System Settings, Terminal, Notepad and the Text Editor (D352). The window is in beonux-common `f81417d`, newest `fb6a4b6`. After APP-12, because it shows the licence.

##### 5.10 Dotfiles: DOT (sebastienrousseau/dotfiles, on the GEEKOM)

**On hold until Tuesday by the owner's decision of 1 January (D349). Nobody starts before.** 0.0.1 waits for 0.2.585 (D341). Notes: `~/.local/share/beonux-handover/dotfiles.md` and `~/.local/share/dotfiles-0.2.585/NEXT.md` on the GEEKOM.

1. **DOT-1. Repair the one red check of 0.2.584.** ShellCheck on GitHub's Macs reports SC2337 for `tools/release/try-part.sh`, line 25. Change, not tried yet: `grep -qvx "plugins/$2" <<<"$(grep -oE 'plugins/[a-z]+' "$1/$file")" || printf '%s\n' "$file"`. Do not silence the rule. Run `tests/unit/release/test_pack_part.sh`, `tests/regression/test_compliance_guard_hard_fail.sh` and the gates, push once. Commits there are signed, so the owner has to be near. Done when: `gh pr checks 1592 -R sebastienrousseau/dotfiles` shows no failure and nothing waiting. The same change goes to `feat/v0.2.585`.
2. **DOT-2. Put the new commit into the release script:** `DOT_BASE=` in `/tmp/dotfiles/release-0.2.584.sh`. Done when: the script with `--check` ends with "Everything is ready. Nothing was changed on GitHub."
3. **DOT-3. The owner releases 0.2.584:** `zsh /tmp/dotfiles/release-0.2.584.sh`. Afterwards any AI closes #1589, #1590 and #1591 as replaced, and #1587 once the drift scan has passed.
4. **DOT-4. Push 0.2.585** (24 commits, only on the GEEKOM, at `2200ea1f7`): take along what 0.2.584 got since `98b99f374`, run `tools/ci/drill-upgrade.sh --pin 0.2.584`, then gates and push. Done when: `tests/unit/ci/test_drill_upgrade.sh` passes and CI is green.
5. **DOT-5. The five last parts:** theme, doctor, shell, system, then cli. `K/tools/all585.sh` and `K/tools/create.py`, where K is `~/.local/share/dotfiles-0.2.585`. Done when: each is green on Linux and macOS.
6. **DOT-6. Release 0.2.585:** make the script from the one before, with twelve parts, and rehearse it. Then the owner runs it.
7. **DOT-7. Into the image:** pin the commit and the sums; replace old names (`DOTFILES_FLEET_*`, `DOTFILES_SECRETS_*`, `DOT_SECRETS_*`, `DOTFILES_SECURITY_MODE`, `dot-launch-or-focus`); dot-policy as the owner decides. Try in a new account: the first zsh, Claude and Codex from menu and shell, `dot ai` in and out of tmux, `dot theme set`.
8. **DOT-8. The first zsh of a new account** takes 240 to 310 ms; the goal is under 200. Let the image or `dot apply` make the caches of starship, mise, zoxide and fzf. Done when: the same measure on a new Beonux account is under 200 ms.

May wait for a later version, if the owner agrees: copies of the parts in the dotfiles, the 17 READMEs (they need cloudcdn.pro #337 first), eight open Lean rows, the 24-hour run of `dot top`, packages for other systems.

##### 5.11 QR Codes: QR (beonux-qr, program `qrc`)

0.0.1 waits for `qrc` 0.0.10. Notes: `~/.local/share/beonux-handover/beonux-qr.md`.

1. **QR-1.** Pull request 106 has one failed check, "Package (macOS, Homebrew)": GitHub had no Mac. `gh run rerun 53175364809 --failed -R beonux/beonux-qr`, again until it ran. Done when: `gh pr checks 106 -R beonux/beonux-qr` shows no failure.
2. **QR-2.** On the day of the release: the date in `CHANGELOG.md` and `src/program/head.1`, `make generated`, the gate, the plan of `83dce0d`. Unsigned on a new `prepare/` branch. The owner signs and pushes.
3. **QR-3. The owner** merges 106, and runs the tag script that an AI prepared after `/tmp/beonux-qr/release-0.0.9.sh`. The crate on crates.io cannot be taken back. Then publish the draft, titled `qrc 0.0.10`.
4. **QR-4.** Audit after the release, then give beonux-core the sum of the crate.

##### 5.12 Website, Handbook and Press: WEB

Any AI on this Mac. Tasks with line numbers: `~/.local/share/beonux-handover/beonux-github-io-left.md`; rules and tools: `beonux-github-io.md`. Never touch the owner's folder `~/Code/Beonux/Public/beonux.github.io`.

| ID | Task | Waits for | Done when |
| --- | --- | --- | --- |
| WEB-1 | Newest manuals into the handbook. beonux-wiki `d4a223b` is red only because of this | TRM-4, REC-1, CAL-1, Settings, Upgrade, AI | all checks of beonux-wiki are green |
| WEB-2 | Manuals of the Text Editor and the store | EDT-7, STO-9 | the same |
| WEB-3 | Every page that names Bazaar or Flathub, English and French: solutions, privacy, `launch-proof.toml`, the handbook's apps, changelog and quickstart, the press questions and fact sheet | STO-7; the owner's yes to the new words | a search for Bazaar finds only history; gates green |
| WEB-4 | The handbook says how to add another app with `flatpak install`, and how to add Zed, Helix, Nushell, Zellij and Atuin. Run each command on an image first | nothing | the commands were seen to work |
| WEB-5 | Pages for the two new apps, with drawings from beonux-icons | EDT-4, STO-3 | both pages open in both languages |
| WEB-6 | New list of parts in beonux-inventory, its copy in the website | an image with both apps | `make check` in both |
| WEB-7 | Both new repositories in every table of our repositories, in all READMEs and in `.github/profile.toml` | their descriptions | a search finds both names in each table |
| WEB-8 | Mac steps equal to `docs/MAC.md` | IMG-1 | the pages say the same |
| WEB-9 | Distrobox: take `code` and its export out, or run them | nothing | as it says |
| WEB-10 | The passkey answer for the press. Only what the record of 1 January holds: tried in a virtual computer with a real key | the owner's yes | each sentence points to a line of the record |
| WEB-11 | The release texts: 27 become 29. Also the marks "TO FILL" in `~/.local/share/beonux-night/draft/4-pull-requests`, and the faults listed in `1-readmes.md`, `3-changelogs.md` and `5-english.md` there | last heads | `states.py` finds each named test; a search for "TO FILL" finds nothing; each listed fault is repaired or refused with a reason |
| WEB-12 | Pictures and film from the last image, both languages, light and dark, 3456 by 2160 | IMG-5; the owner's yes to download and upload | `make planned-images` counts 0 missing |
| WEB-13 | 29 statements in `data/launch-proof.toml`, none has a proof today | IMG-6 | each has a run number or a named trial |
| WEB-14 | Try the release-day scripts again on copies | WEB-1 to WEB-7 | both end without a fault, six gates green |
| WEB-15 | Read the README of beonux-core as a stranger | nothing | a list of what made the reader stop, or "none" |

##### 5.13 The Release: REL

Not before the owner says "ready" and names the day. The whole order with times and ways back: `~/.local/share/beonux-handover/beonux-github-io/release-day/RELEASE-DAY.md`. It was written for 0.2.583 and without the two new apps: bring it up to date first.

1. **REL-1.** Each repository gets one last commit with the date and the release words. Tools: `after_release.py`, `websites_day.py`, and `words.py` on the GEEKOM.
2. **REL-2.** The owner signs everything on this Mac: `sign-2026-12-31.sh`, then `release-commits.sh`, each first with `--check`. An AI makes the lists for them new: `night-31.py`, `release-list.py`. Both have to know the two new repositories.
3. **REL-3.** Pull requests from `release/0.0.1`. The owner merges, beonux-core last, websites not yet. Then the owner runs `more-checks.sh`.
4. **REL-4.** The owner tags core. GitHub builds and leaves a draft. The owner signs it on the GEEKOM with `scripts/sign-release.sh`.
5. **REL-5.** beonux-qr's judgement is repeated by an AI that built nothing of it: releases and supply chain reach 8 only now.
6. **REL-6.** The owner tries the signed draft on a PC and on the Mac, then publishes. Then the others, and handbook, press, website and profile last.
7. **REL-7.** Audit: titles `beonux-core 0.0.1 (Prodigy)`, notes, sums, no open alert, no open issue, every page answers.

#### Part 6. Only the Owner

| Step | What | Command or place |
| --- | --- | --- |
| 1 | Tell Codex in beonux-core to read this file | "Read ~/Downloads/beonux-plan-until-2027-01-05.md, then do IMG-0 first." |
| 2 | Answer the open question in both Codex windows | tmux `beonux-core-codex`, `beonux-text-editor-codex` |
| 3 | Let the stick start by itself, then start the Mac without typing | on the GEEKOM: `sudo bash ~/.local/share/beonux-handover/stick-start-alone.sh` |
| 4 | A photo for the sound | on the Mac: `cat /proc/asound/pcm`, `lsmod \| grep t2`, `wpctl status` |
| 5 | On Tuesday: release dotfiles 0.2.584, after DOT-2 | on the GEEKOM: `zsh /tmp/dotfiles/release-0.2.584.sh` |
| 6 | Merge beonux-qr #106 and release `qrc` 0.0.10, after QR-2 | the script of QR-3 |
| 7 | Done: the Calendar's pictures and words | approved on 1 January |
| 8 | Choose the store's drawing | beonux-a9 shows it |
| 9 | Yes or no to words: Calendar's page, two introductions of the handbook, Clock's French, the twelve French words, the store's privacy text | by form |
| 10 | Decide: dot-policy in the image (advice: yes); the start word for all computers or only Macs (advice: only Macs); the protection of `main` for the two new repositories | by form |
| 11 | Make sure that mail to contact@, press@ and security@beonux.com arrives | a test letter |
| 12 | Write the new stick and try it on the Mac and a PC | the script of MAC-3 |
| 13 | After the Mac test: Startup Security back to Full Security, no start from outside disks | the Mac's start tool |
| 14 | "Ready", and the day. Then sign, merge, tag, publish | part 5.13 |

#### Part 7. Commands and Traps

**This Mac.** First: `export PATH="/opt/homebrew/opt/coreutils/libexec/gnubin:/opt/homebrew/opt/gnu-sed/libexec/gnubin:/opt/homebrew/opt/findutils/libexec/gnubin:$PATH" LC_ALL=C.UTF-8`

| Repository | Gate |
| --- | --- |
| beonux-core | `make check`, then `bash ~/.local/share/beonux-handover/core/all.sh` (no output is good). Scripts changed: also `python3 scripts/coverage.py 100` |
| beonux-shell | `make check`, `node --test quickshell/tests/*.test.mjs`, `make verify-upstream`, `make check-docs`, `python3 scripts/go_complexity.py` |
| beonux-ai | `make check`, `make test`, `python3 scripts/coverage.py`, `reuse lint -q` |
| beonux-settings | `make check core-check`, the Python tests, and in Linux: clippy for the whole workspace, `cargo test --workspace` in a hidden screen |
| beonux-terminal | `make test coverage window bench work complexity verify-install licences`, one after the other |
| beonux-recovery, beonux-upgrade | `make test complexity coverage licences`; Recovery also `bench lean` |
| our small apps | `make check coverage window verify-install complexity lean bench` |
| beonux-qr | `make check coverage proofs readers examples markdown bench` |
| beonux-wiki | `make manuals && make build && make quality && make test` |
| beonux.github.io | `make quality && make check` |
| beonux-press | `make render-tex && make quality && make build && make check` |

- **State of a commit:** `gh api "repos/beonux/REPO/actions/runs?head_sha=FULL_SHA&per_page=50" --jq '[.workflow_runs[]|"\(.name):\(.conclusion // .status)"]|join(" | ")'`. Green means all checks and the trial release of the same commit.
- **Trial release:** `gh workflow run release.yml -R beonux/REPO --ref BRANCH`. It publishes nothing.
- On this Mac `tests/test_update_signing.py` and `tests/test_sign_release.py` can fail because macOS writes a `.DS_Store`. GitHub has the truth. Do not change the tests for it.
- `.app.sh`, `.vm2.sh` and `.cardout/` in beonux-core are helpers. Never commit them.
- A pipe hides the exit status of a gate. Read the numbers, not the last line.
- Window tests run in a hidden screen, never on the owner's screen. Two measurements never run at once.
- Files in `/tmp` go with a restart. Copies of the owner's scripts: `~/.local/share/beonux-handover/core/`.
- In beonux-recovery `git add bin/` is refused although the file is tracked: use `git commit -a`, and look that the commit exists.
- A push to dotfiles cancels the check that is running there, and one takes over an hour.
- Never delete `~/.local/share/beonux-night`, the virtual computer `beonux-builder`, or a branch named `night/…` or `feat/v0.0.1`. The image names commits that only they hold.

#### Part 8. When Is a Repository Done?

The owner's condition for 0.0.1: 8 of 10 or more in each category, judged by an AI that did not build it, with a commit and evidence for each number. **Nobody is named for this judgement yet; nor are REC-1 and TRM-1 to TRM-4 taken.** Who begins one writes their name into the notes of the package first. Releases (4) and supply chain (7) stand at 7 nearly everywhere and can rise only after the merge to `main` and the first release. Nobody writes an 8 there earlier. The owner accepted a 7 in packaging (5) for beonux-common and beonux-shell. beonux-mac is not a part of 0.0.1.

1. **README:** our template and order; install and uninstall; a true picture; limits; every command is run by a check.
2. **Documentation:** manual, `docs/ARCHITECTURE.md`, a record for each decision, links checked.
3. **Build:** `make check`, install, uninstall and verify-install leave other people's files alone; manual page.
4. **Releases:** the workflow refuses a commit outside `main`, a changelog without a date and an unsigned tag; sums, list of parts, provenance; a green trial.
5. **Packaging:** `docs/PACKAGING.md`, a recipe built without a network, a reason for what is missing.
6. **Checks:** 100 % of the lines tested, limits of complexity, oldest Rust 1.85 (apps with windows 1.92), window tests, fuzzing of every reader, proofs.
7. **Supply chain:** few locked dependencies with a list that only gets shorter, actions by full commit, licences, `SECURITY.md`, no open alert.
8. **Community:** the usual files, templates, `CITATION.cff`, `AGENTS.md`, no open issue.

Everything a person sees: 44 by 44 points to touch, contrast 7:1, light and dark, large letters, keyboard alone, English and French, only SVG symbols of beonux-icons, controls by `docs/CONTROLS.md` of beonux-common, and no manual needed to understand it.

**The plan is finished when** each task in part 5 marked for 0.0.1 has its proof in the notes, section 6 of this plan has no open line for 0.0.1 that the owner has not moved to a later version, one image has passed IMG-4 to IMG-6, and the owner has said "ready".

#### Part 9. Not in This Plan

- **Later versions of Beonux:** unlocking by the chip of the computer, smaller updates, M1 and M2, Beonux beside macOS, NVIDIA, HDR, six languages, the program for the browser. See the release map in beonux-core's plan.
- **The owner's other projects.** They decided that the npm updates run after Tuesday. One thing is urgent in its own right: `draft` pull request 217 is red because `internal/pdf` got slower (`wholeWords` in `internal/pdf/spacing.go`). agy is working in that folder; start no second AI there.

#### Every Repository on GitHub

Measured on 1 January 2027, about 21:45. No repository has an open issue, an open Dependabot alert or an open secret alert. "Ahead" counts the unsigned commits that wait for the owner's signature. The code alerts are rules of Scorecard; most of them need `main` and a release.

| Repository | Branch and commit | Ahead | Not green | Pull request | Code alerts |
| --- | --- | --- | --- | --- | --- |
| .github | `night/2026-12-31 c2a4a9f` | 30 | none | #6 feat/v0.0.1>main | 5 |
| beonux-ai | `night/2026-12-31 70cf860` | 37 | CI (AI-1) | #1 feat/v0.0.1>main | 0 |
| beonux-app-store | nothing pushed yet | | | | |
| beonux-calculator | `night/2026-12-31 93d6636` | 42 | none | none | 0 |
| beonux-calendar | `night/2026-12-31 0e4e04d` | 58 | none | none | 0 |
| beonux-clock | `night/2026-12-31 075a285` | 53 | none | none | 0 |
| beonux-common | `night/2026-12-31 70116ba` | 54 | none | none | 0 |
| beonux-core | `night/2026-12-31 faa0442` | 260 | image tests still running (IMG-1) | #8 feat/v0.0.1>main | 7 |
| beonux-decisions | `night/2026-12-31 96bed6d` | 25 | none | #1 feat/v0.0.1>main | 0 |
| beonux-fonts | `night/2026-12-31 beb95b0` | 24 | none | #1 feat/v0.0.1>main | 0 |
| beonux-i18n | `night/2026-12-31 19a6806` | 19 | none | none | 0 |
| beonux-icons | `night/2026-12-31 4a20d9c` | 30 | none | #20 feat/v0.0.1>main | 4 |
| beonux-inventory | `night/2026-12-31 14f179a` |  | none | none | 0 |
| beonux-mac | `night/2026-12-31 57f08b9` | 20 | none | none | 0 |
| beonux-makiniri | `night/2026-12-31 e73a994` | 97 | none | #5 feat/v0.0.1>main | 0 |
| beonux-music | `night/2026-12-31 7832ef7` | 28 | none | none | 0 |
| beonux-passkey | `night/2026-12-31 83d7bf5` | 24 | none | none | 0 |
| beonux-plymouth | `night/2026-12-31 0deff87` | 21 | none | #6 feat/v0.0.1>main | 5 |
| beonux-press | `night/2026-12-31 d8f7137` | 61 | none | #6 feat/v0.0.1>main | 5 |
| beonux-preview | `night/2026-12-31 845816e` | 43 | none | none | 0 |
| beonux-qr | `feat/v0.0.10 17304a6` |  | Package (macOS, Homebrew)=failure: GitHub had no Mac | #106 feat/v0.0.10>main | 3 |
| beonux-recovery | `night/2026-12-31 75f9f06` | 40 | none | #6 feat/v0.0.1>main | 5 |
| beonux-settings | `night/2026-12-31 1d3ec56` | 101 | none | #6 feat/v0.0.1>main | 5 |
| beonux-shell | `night/2026-12-31 99aaba1` | 134 | Shell (SHL-1) | #8 feat/v0.0.1>main | 6 |
| beonux-terminal | `feat/v0.0.1 6c435f0` | 0 | macOS job: GitHub had no Mac | none | 0 |
| beonux-text-editor | nothing pushed yet | | | | |
| beonux-typography | `night/2026-12-31 c67365c` | 28 | none | none | 0 |
| beonux-upgrade | `night/2026-12-31 5621eb8` | 54 | none | #7 feat/v0.0.1>main | 5 |
| beonux-video | `night/2026-12-31 af43cee` | 61 | none | none | 0 |
| beonux-wallpapers | `night/2026-12-31 a734cf7` | 23 | none | #1 feat/v0.0.1>main | 0 |
| beonux-wiki | `night/2026-12-31 d4a223b` | 85 | CI, waits for the newest manuals (WEB-1) | #7 feat/v0.0.1>main | 5 |
| beonux.github.io | `night/2026-12-31 8663525` | 95 | none | #7 feat/v0.0.1>main | 5 |

### P0: Critical Fixes and Live Obligations

| Item | Mark | State | Change | Done When |
| --- | --- | --- | --- | --- |
| P0.1 Canonical files, ADRs, `.compliance.yml` | Modified | Done | CITATION.cff, KEYS.asc, CHANGELOG, devcontainer; one ADR per decision | a file list check passes in `make check` |
| P0.2 Release machinery | Kept | Partial | a tag-triggered workflow around the two existing scripts | a dry run produces signed notes and checksums |
| P0.3 Frozen, reproducible inputs | Modified | Partial | dated package snapshot; every source by commit and hash | two builds give the same `/usr` root hash |
| P0.4 Partition layout | Kept | Done | two slots, verity, signatures | `check-image-layout.py` passes in CI |
| P0.5 Kernel command line and scheduler | Kept | Partial | benchmark for D5 | D5 recorded with numbers |
| P0.6 Disk encryption and recovery key | Modified | Partial | a real computer; the installer and its test are done (D34) | the installed disk opens with either and with nothing else |
| P0.7 Signing and Secure Boot | Modified | Partial | keys outside CI; enrolment | the released UKI verifies against the release certificate |
| P0.8 Updates | Modified | Partial | settle the host; the A to B update passes in CI | the new version boots from the idle slot |
| P0.9 Health check and blessing | Modified | Done | none; the rollback and sign-in tests prove it on every image | a crashed greeter leaves the slot unblessed |
| P0.10 Session defaults and keyboard | Modified | Partial | the person's own keyboard layout, everywhere; binds per the Workbook | a French layout works at the console, greeter and desktop |
| P0.11 Virtual machine tests | Modified | Partial | Secure Boot as the ninth job; all of them required on main | nine jobs required on main |
| P0.12 Hardening | Modified | Partial | drop package front ends; per-profile pacman.conf | the denied-package list is empty |
| P0.13 No default credentials | Modified | Done | none; the sign-in test proves it on every image | the public password opens nothing but the question for a new one |
| P0.14 No personal dotfiles | Kept | Done | none | asserted by `make check` |
| P0.15 Protected main | Modified | Partial | the ruleset | main refuses a PR with a red check |
| P0.16 Security contact | Modified | Next | turn on private reporting; one domain | every advertised channel accepts a report |
| P0.17 Plan on the template | Kept | Done | none | `check_plan.py` passes |
| P0.18 Retire beonux-builder | Kept | Blocked | archive (D14) | archived with a pointer here |
| P0.19 Organisation settings as code | Added | Partial | scanners, rulesets, reporting on in all 13; a script that checks them | the audit reports 0 differences |
| P0.20 One `beonux-ctl`, in Rust | Added | Done | the one in Rust is in the image since image 197; the bash one is gone | the image holds one, and every command acts or fails |
| P0.21 Search and assistant fail closed | Added | Partial | strict policy, loopback enforced, private storage | a broken policy stops the program |
| P0.22 Publish only what CI boots | Added | Done | the default is x86-64-v3 (D29), the profile that CI builds and starts | the default profile equals a built and booted one |
| P0.24 Rust core | Added | Partial | one crate with every decision the preview makes, written for Anneal (D37) | the installer and updater call it and decide nothing themselves |
| P0.23 Unlock with the TPM | Added | Open | TPM2 as a third way to open the disk, once Secure Boot is enrolled | unlock survives a UKI update; an unsigned boot gets the passphrase prompt |

### P1: One Codebase, Smaller Image, Finished Product

| Item | Mark | State | Change | Done When |
| --- | --- | --- | --- | --- |
| P1.1 Shell restyle | Kept | Next | guide's glass, tokens, motion, Porcelain | 60 of 68 rules pass |
| P1.2 Token pipeline | Kept | Next | one source for every colour and radius | no literal outside it |
| P1.3 Icon conformance | Kept | Partial | F57 to F63 in beonux-icons | the audit has no Fail |
| P1.4 Accessible control centre | Kept | Next | focus, names, contrast | keyboard reaches every tile |
| P1.5 Installer | Modified | Partial | the Rust selector and writer, tested end to end | a virtual disk installed from USB boots |
| P1.6 First run and Settings | Kept | Next | graphical first run | screen tests pass in both appearances |
| P1.7 Boot continuity, sound, wallpapers | Kept | Partial | use beonux-plymouth as a package | no flash from logo to greeter |
| P1.8 Licences and notices | Modified | Partial | REUSE for all files | `reuse lint` passes |
| P1.9 Extensions | Modified | Next | NVIDIA, developer and AI sets as signed sysexts | each loads on the base image |
| P1.10 Budget gate | Modified | Partial | size, boot, memory, processes, sockets, UKI | a regression fails the build |
| P1.11 Certified hardware | Modified | Next | first machine | install, boot, update and health pass |
| P1.12 Icons as a package | Modified | Partial | delete the 900-line generator | one source of icons |
| P1.13 Repository layout | Modified | Partial | the split exists; restore beonux-shell's upstream history | upstream changes can be merged |
| P1.14 One product name | Modified | Partial | "Beonux" in text, as on the website (D28), with a lint | the lint finds no other spelling |
| P1.15 beonux-shell CI and protected main | Modified | Partial | CI exists; add the ruleset and fix the failures on main | main green and protected |
| P1.16 beonux-icons to 9 | Kept | Partial | package, coverage, REUSE | Scorecard at its ceiling |
| P1.17 Rust workspace for all first-party tools | Added | Next | port the 10 programs, delete them one by one | no first-party shell or Python program in the image |
| P1.18 Lean tied to shipped code | Added | Partial | the threat model names theorems that exist; the other models have no link to code (F75) | every theorem cited exists and names its function |
| P1.19 ClusterFuzzLite on shipped code | Added | Partial | new targets, corpus, prune, coverage, replay | every shipped parser has a target |
| P1.20 Remove copies | Added | Partial | vendored shell, duplicated settings | every first-party file has one owner |
| P1.21 Family lock file | Added | Next | one file pins all members | image and ISO build from the same commits |
| P1.22 One installer path | Added | Partial | apply D23 | one documented way to install |
| P1.23 Useful SBOM and size report | Added | Partial | sizes, licences, package URLs | each megabyte has an owner |
| P1.24 Package diet | Added | Next | apply D27 and D31 | the base is under its budget |
| P1.25 Working tools and tidy CI | Added | Partial | targets, formatting, permissions, complexity | every `make` target runs |
| P1.27 Defaults that updates can change | Added | Next | include system files instead of copying them; report drift in `/etc` | a new default reaches an existing account |
| P1.28 petitcarnets for every terminal screen | Added | Next | one look for first run, installer, updates and recovery (D33) | each screen has a golden test |
| P1.29 Our own niri | Cut | Dropped | replaced by P1.35 (D70) | none |
| P1.30 Offline manual in six languages | Added | Next | ship the user manual in the image | `beonux-ctl help` opens it with no network |
| P1.31 Lean and Anneal on every decision | Added | Partial | put all decisions in one crate Anneal can check (D35) | the whole crate verifies with a clean receipt |
| P1.32 One design, one language | Added | Partial | one glossary, one token file, Rust for our programs (D36) | one check fails on any other colour, term or language |
| P1.33 Screenshots and video | Added | Open | one scripted capture of the installed system for every repository and the website | every published picture names the image it shows |
| P1.34 System Settings | Added | Partial | one Settings app in the order macOS users know, in our own design | a new account reaches every setting without a raw error or command |
| P1.35 Our own window manager | Added | Partial | the layout core of beonux-makiniri, with what it needs to run a Linux desktop | the sign-in test passes on it, with the bar, the dock and the lock screen |
| P1.36 Rings, pills and clusters | Added | Partial | the state of the work in a window on its border, actions that fit it, and windows that belong together as one | each status is seen on a real screen output, and every action works by mouse, keys and gesture |
| P1.37 Preview, Video Player and Audio Player | Added | Partial | three apps of our own over one shared library, beonux-common | each opens its files from the Files app in the image, and passes the checks of its repository |
| P1.38 Drivers for every computer we name | Added | Partial | drivers for T2 Macs, sound of Intel laptops, radio rules | the sign-in image test names each driver and firmware file and finds all of them |
| P1.39 Proof on real computers | Added | Next | the tests that a virtual machine cannot do | one report for each computer and test, with model, date and version of the image |
| P1.40 Ten everyday problems | Added | Next | the parts that are missing in the ten answers (D110) | each of the ten has passed its test on the image, and on a real computer where the table says so |
| P1.41 Keys, corners and the X | Added | Partial | the owner's keys, corners and sign (D115, D116) | the sign-in image test shows the desktop and the sign, and the owner's keyboard proves the keys |
| P1.42 Touch everywhere | Added | Partial | every control 44 by 44, and nothing only by hovering, a right click or a key (D121) | a person does the ten problems of P1.40 with fingers alone on a real touch screen |
| P1.43 beonux-qr | Added | Partial | the owner's QR library as a member of the family (D119, D120) | it meets the standards, and the shell draws its codes with it |
| P1.44 Ready for quantum computers | Added | Partial | an inventory of every use of cryptography, kyberlib in our own programs, a second signature on updates (D136) | every line of the inventory says protected, not yet possible or not needed, each with a test or a source |
| P1.45 One rule for names | Added | Partial | tests and functions of every repository follow the rule of the standards, checked by `scripts/check_names.py` (D153) | the checker is green in the CI of every repository |
| P1.46 About, licences and source | Added | Partial | the page About with attributions and licence texts; the source beside each release | every part of the image is named with its licence, and its source can be downloaded where the licence asks |
| P1.47 Under 1 GB, and a window in 0.1 s | Added | Partial | one measured cut after the other (D164) | the limit of 1 GB holds on a computer with 16 GB, and our own apps show their window 0.1 s after the click |
| P1.48 Agents that ask first | Added | Partial | agents see the screen, then click and type, through the window manager (D164) | an agent does a task on the desktop, and a person can refuse, pause and stop it at every moment |
| P1.49 What a first day still lacks | Added | Open | the gaps that the comparison with Cutefish showed | each row of the list is there, or the page that promises it is gone |
| P1.50 Dux Shell, both ways | Added | Partial | their fixes here, ours there (D160) | each open issue and pull request of Dux Shell has an answer in our list, and each fix of ours that helps them has been offered |
| P1.51 Beonux beside macOS | Added | Partial | a Mac app in place of the USB key (D180) | on the MacBook Air of the owner Beonux moves in, starts and moves out, and macOS is as before |
| P1.52 Beonux on M1 and M2 | Added | Partial | a second image, for ARM (D184) | a MacBook Air with M1 starts Beonux beside macOS, with graphics, sound, Wi-Fi and sleep |
| P1.53 Clock, Calculator and Calendar | Added | Partial | three apps of our own that work like those of macOS, each also in the top bar (D220, D225) | an alarm rings while the screen is locked, a calendar file opens and is saved, and all three open from the bar |
| P1.54 Sign in with a key or a finger | Added | Partial | a security key in place of the password; the fingerprint, hidden (D221, D222) | the owner's YubiKey signs in and unlocks, and the password works without it |
| P1.55 The Wiser One | Added | Next | a thought of the day, and a timer for breaks (D283, D284) | the card and a whole break were seen on an image, in both languages and looks |
| P1.56 Audio Player on the Mac | Added | Next | the same player on macOS, with the same promise about damaged songs (D293) | a song plays on a real Mac, and the hostile files reach neither a file nor the network |
| P1.57 A guard for the tools of agents | Added | Partial | Beonux asks before an agent uses a tool, locks the tool in and keeps a signed log (D301) | the five attacks fail on an image, and a real agent does a task with two tools |
| P1.26 Tune and measure | Added | Next | compression, initrd, services, Rust build profile | each change kept has a measured gain |

### P2: Differentiators

| Item | Mark | State | Change | Done When |
| --- | --- | --- | --- | --- |
| P2.1 Delta updates | Kept | Open | chunked transfer | a point release moves under 300 MB |
| P2.2 shim path | Kept | Open | signed shim | boots on firmware without Setup Mode |
| P2.3 systemd-homed | Kept | Open | portable encrypted homes; switched off in the image until then (D167) | a homed account signs in |
| P2.4 ARM64 | Modified | Open | an image of its own; required by D75 | boots on one board |
| P2.9 Every platform of D75 | Added | Open | the state of each one, and what it needs | each one named in D75 passes its own test |
| P2.5 HDR | Kept | Open | when niri supports it | HDR content shows |
| P2.6 Third-party replacements by benchmark | Added | Open | the table below | each swap has numbers and approval |
| P2.8 Terminal suggestions | Added | Open | a key that suggests a command and never runs it | works with no network and no model |
| P2.10 Passkeys kept on this computer | Added | Partial | a store sealed by the TPM, behind the system's own window (D118) | a website signs a person in with a passkey of this computer |
| P2.7 Lean from Rust source | Cut | Dropped | replaced by P1.31 | none |

### Rust Programme

What Rust buys here is one tested code path, typed errors and no interpreter start-up for these tools. Whether anything gets faster is unmeasured; P1.26 measures before and after. Python stays in the image after the port, because kitty, AppArmor, criu (through podman) and systemd-ukify need it.

**First-party code: replace.** Order is by risk removed per line.

| Program today | Lines | Becomes | Why this order | Dependencies needed |
| --- | --- | --- | --- | --- |
| `beonux-ctl` (bash) | 61 | `beonux-ctl` | the tested version exists | none |
| `beonux-search`, `beonux-assist` (Python) | 476 | `beonux-ctl search`, `beonux-ctl assist` | fail open today | none if D25 and D26 are accepted; policy needs a small JSON reader |
| `beonux-update` (bash and inline Python) | 242 | `beonux-upgrade` | the crate exists; one shared parser | none |
| `beonux-create-account` (bash) | 45 | `beonux-firstrun account` | runs as root, takes no input; calls `useradd`, `chpasswd` and `chage` | none |
| `beonux-install` (bash, awk, Python) | 455 | `beonux-install` | erases disks; needs P0.11 first. Keeps calling `gpgv`, `zstd`, `systemd-repart` | none |
| `beonux-first-login`, `beonux-check-failed-units` | 70 | `beonux-firstrun login`, `beonux-upgrade health` | small | none |
| `dot`, `hostname` shims | 10 | deleted, or a symlink | not worth a binary | none |
| beonux-recovery (bash) | 313 | `beonux-recovery` | used when all else fails; last, after real use | none |
| beonux-iso `beonux-hwcheck` (bash) | 167 | `beonux-install check` | shares hardware detection | none |

**Stay as they are.** `mkosi.postinst` and the build scripts: they run on the build host, not on users' machines. systemd units, QML and the font and wallpaper generators: a rewrite changes nothing for users. The shell's Go core (dms) and dux-greeter: 818 Go files inherited from upstream; rewriting them would end the ability to merge upstream fixes. Cryptography stays with systemd, cryptsetup, OpenSSL and GnuPG.

**Third-party: already Rust.** niri, sudo-rs, ntpd-rs, xwayland-satellite, uutils, ripgrep, fd, eza, bat, zoxide, starship, yazi, fish, mise, netavark, aardvark-dns, zram-generator.

**Third-party: candidates (P2.6).** Every swap needs approval by name.

| Today | Candidate | Verdict |
| --- | --- | --- |
| jq (C) | jaq | test: output must match on every filter the image uses |
| fzf (Go) | skim | test: key bindings differ |
| grim and slurp (C) | niri's own screenshot action | remove rather than replace; check that the shell does not call them |
| swaybg (C) | the shell's wallpaper surface | remove if the shell already draws it |
| GNU coreutils beside unused uutils | uutils first in the person's PATH, GNU kept for the system | decide one way: 0.13.0 is installed and unused. Run the image's own scripts and uutils' comparison tests against it, then make it the interactive default or remove it |
| kitty (C, Python, Go; 86 MB) | a Rust terminal | keep: D9 chose it; reopen only if the memory budget fails |
| chezmoi (Go) | none proposed | keep, or move with D27 |
| ananicy-cpp (C++) | none | remove unless P1.26 shows a gain |

**Workspace rules.** Zero third-party crates except petitcarnets (D33), and none at all in `core`, because Anneal refuses a crate that has dependencies. One multi-call binary with a link per command, as uutils builds its own, so shared code is stored once. Tools that run as root open paths relative to a directory handle and refuse symbolic links; a trace test proves it, modelled on uutils' `check-toctou.sh`. `#![forbid(unsafe_code)]` in our crates. Every system call behind the `SystemOps` trait, so tests can make each one fail. No function above cyclomatic 10 or 60 lines, no file above 500. Exit statuses: 0 done, 1 failed, 2 usage, 3 could not check.

### What "100% Lean and Anneal" Means Here

Anneal was read at `67c96c4` on 2026-12-26, not run. It takes a Rust function, a Lean specification and a Lean proof, and checks them against the compiler's intermediate form. Its README says it is alpha and "not yet a trustworthy oracle for program correctness". The guarantee it can support is narrower than "the system is proven", and the plan states it in full.

| Part | How It Is Checked | Target |
| --- | --- | --- |
| Decisions: version order, slot choice, blessing, policy, manifest match, account names, disk choice | Lean specification and proof, checked by Anneal over the whole crate | 100% of functions in `core`, no exclusions, receipt not tainted |
| Reading files, running `systemd` and `cryptsetup`, writing disks | kept free of decisions; unit tests, fuzzing, virtual machine jobs | 100% of these functions listed as assumptions |
| Terminal screens on petitcarnets | golden screen tests | every screen |
| Shell in QML, its Go core, niri, systemd, cryptsetup, the kernel | upstream tests and our virtual machine jobs; Anneal reads only Rust, and these are not our Rust | named on the assurance page as not proven |

**What it asks of the code.** `core` has no dependencies, no `String` or maps, and works on bytes, numbers, enums and fixed arrays. Borrowed slices need Anneal's experimental second profile, which its receipt records as an assumption. Its Cargo shortcut also refuses a workspace that sets release profiles or lints, so each check uses a written request file.

### External Projects

Read from source on 2026-12-26. Ideas are taken, not code, unless a row says otherwise.

| Project | What It Is | Take | Leave |
| --- | --- | --- | --- |
| [Herizon Linux](https://github.com/jarvist0254/herizon-linux) at `63fe8ae`, MIT | Debian 13 desktop with an offline assistant; about 81,000 lines in the Python runtime's top folder | never store the contents of files that look like credentials, though their names stay findable (P0.21); open every path without following links (P0.21, P1.17); an assistant worker with networking denied by systemd (P0.21); suggestions that are inserted and never run (P2.8); manuals installed on the machine in many languages (P1.30) | the Python stack; a search service that can read every file; diskless roles; bundled marketing and old build trees |
| [PureDarwin](https://github.com/PureDarwin/PureDarwin) at `bc192982`, mixed licences | a Darwin system from Apple's open source, built with Nix | remember a version that failed to start and say so (P0.9); check signature, size and availability before erasing anything (P1.5); keep a person's `/etc` file and put the new one beside it (P1.27); signing by a key on hardware, with a private draft before publishing (P0.7); a check that only the maintainer changes signing files (P0.15) | the kernel, drivers and macOS frameworks: a different operating system. Its updater cannot detect a system that starts but offers no login; P0.9 must |
| [uutils/coreutils](https://github.com/uutils/coreutils) at `662e479`, 0.13.0 released, MIT | Rust version of GNU coreutils; already in the image | the multi-call layout and the path-race tests (P1.17); its build guided by recorded profiles as an experiment (P1.26); its method of comparing with GNU (P2.6) | replacing GNU coreutils for the system today; its 464 locked packages are why nothing of it is linked into our tools |
| [niri](https://github.com/niri-wm/niri) at `d6754e6`, GPL-3.0 | the compositor; 26.04 is in the image | layout from the system, includes, built-in Xwayland start, the filtered socket for sandboxed programs in its next release (P0.10, P1.27) | a fork or rewrite now (D32) |
| [petitcarnets](https://github.com/sebastienrousseau/petitcarnets) at `229b97e`, 0.0.12, MIT or Apache-2.0 | your terminal interface library: no dependencies, plain-line mode for screen readers, tests on a virtual clock | the interface of every Beonux terminal screen (P1.28) | its own release may break the API at 0.0.x, so pin an exact version |

**Our own, not a fork (D70).** A fork of niri would take on about 77,000 lines outside tests, 461 locked packages and every upstream fix, and none of it could be proven. The layout core of beonux-makiniri has 305 functions and no dependencies. It is written from niri's behaviour, not from its code. What it lacks is everything that draws, reads input and speaks to programs. Anneal 0.2.0-alpha.19 refuses the core as it is (597 items outside what it supports: text, closures, generic functions, lists and decimal numbers), so what is to be proven is written with whole numbers, fixed arrays and plain loops. The parts that touch the graphics card and input devices cannot be proven with it; they are tested.

**What justifies a patch:** a written need that settings, the IPC socket, a layer-shell client and an upstream request have each failed to meet. Then it holds `upstream.lock`, a `patches/` folder and a package, at most ten patches and 1,000 changed lines, and rebases on each niri release. They live in beonux-core until they need a repository.

### Size and Package Plan

Installed sizes come from the Arch package databases on 2026-12-26, joined to the CI manifest. They are uncompressed, exclude 10 packages without a known size (the kernel among them), and are not download savings. Rows overlap, so they do not add up.

| Change | Packages removed | Installed MB | Decision |
| --- | --- | --- | --- |
| GNOME portal and Nautilus out, gtk portal kept | 141 | 516 | D31 |
| Developer and AI tools to extensions | 23 | 462 | D27 |
| Package front ends | 4 | not known | D27 |
| `systemd-ukify` and its Python modules | 5 | 10 | none; confirm nothing builds a UKI on the machine |
| All of the above | 176 | 989 | |
| Vendored shell copy (files, not packages) | none | 52 | none |

Screen sharing needs a replacement portal, whose size is not subtracted. Intel graphics, firmware and microcode are 229 MB; keep them in x86-64-v3 and test leaving them out of znver4, which only runs on AMD.

### Item Detail

#### P0.1. Canonical Files and Decision Records

- **Problem:** F98; C2 and C8 lack files the standard asks for.
- **Change:** Add CITATION.cff, KEYS.asc, CHANGELOG.md, `.editorconfig`, a devcontainer and `.compliance.yml`; split `docs/adr/README.md` into one file per decision, using the existing text.
- **State:** Done. CITATION.cff, KEYS.asc, `.editorconfig`, CHANGELOG and `.compliance.yml` (tier L3, core) are there, and 47 records, one for each decision or a few that belong together; `check_plan.py` passes at `core`. The devcontainer moves to P1.25: its base image needs the owner's yes to a name.
- **Files:** repository root, `docs/adr/`.
- **Interface:** none.
- **Test first:** A file list check in `scripts/check.sh` fails today on six names.
- **Done when:** The check passes and `check_plan.py` passes at `core`.
- **Gate:** `make check`, required.
- **Breaking:** none.
- **Rollback:** revert the commit.
- **Effort:** S · **Depends on:** D17 · **Owner:** Sebastien Rousseau

#### P0.2. Release Machinery

- **Problem:** C4: the scripts exist but only a person runs them.
- **Change:** A workflow on signed tags that runs preflight, builds, waits for the signing step, writes notes and attests provenance. The title is `beonux-core <version>`.
- **State:** Partial. `release.yml` starts from a signed tag, builds, keeps the draft and records with `attest-build-provenance` (D193) which run made each file. The owner signs on their own computer with `scripts/sign-release.sh`, and the signing is rehearsed in CI with throwaway keys. A whole rehearsal of a release has not run.
- **Files:** `.github/workflows/release.yml`, `scripts/release.py`, `CHANGELOG.md`.
- **Interface:** tag `v0.0.N`.
- **Test first:** Preflight on an unsigned tag must fail.
- **Done when:** A dry run attaches the image, SBOM, checksums and signature.
- **Gate:** release preflight.
- **Breaking:** none.
- **Rollback:** delete the draft release; published tags are never rewritten.
- **Effort:** M · **Depends on:** P0.7, P0.15 · **Owner:** Sebastien Rousseau

#### P0.3. Frozen, Reproducible Inputs

- **Problem:** F28 and F69 are fixed; F36 remains, and F110 until an image is seen to hold our greeter. Packages come from rolling mirrors, so two builds a day apart differ.
- **Change:** Set mkosi's `Snapshot=` for Arch, which its manual documents. CachyOS repositories need their own dated copy or must be dropped for that build: whether they publish snapshots is Unverified. claude-squad is gone (D38). Set `SourceDateEpoch=` from the commit and a fixed `Seed=`.
- **State:** Partial. Each program of ours comes from a commit, and each build keeps the package files of Arch and CachyOS that went into it, with their sums and signatures (D315). The list `packages.lock` of the build that is released comes into this repository, and the next build takes those files and no others. The date and the numbers of the disk come from the commit. Left: two builds held against each other with `scripts/compare-builds.py`, a place that keeps the packages longer than 90 days, and a list for ARM.
- **Files:** `mkosi.conf`, `mkosi.profiles/*/sandbox/etc/pacman.conf`, `packages/*/PKGBUILD`, `scripts/build-local.sh`.
- **Interface:**

```text
[Distribution]
Snapshot=<YYYY/MM/DD>

[Output]
Seed=<uuid>
```

- **Test first:** `check-sources.py` rejects any git source without a 40-character commit; done on 2026-12-26 as `tests/test_package_sources.py`, which failed on claude-squad.
- **Done when:** Two clean builds of one commit give the same usr root hash.
- **Gate:** weekly rebuild comparison; `check-sources.py` in `make check`.
- **Breaking:** none.
- **Rollback:** return to the previous snapshot date.
- **Effort:** L · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P0.5. Kernel Command Line and Scheduler

- **Problem:** F5, F15; D5 has no evidence.
- **Change:** Keep the present hardening arguments; compare BORE and EEVDF on one machine with the same image.
- **Files:** `mkosi.conf`, `docs/BENCHMARKS.md`.
- **Interface:** kernel command line.
- **Test first:** A check that reads the command line out of the built UKI and compares it with the declared list.
- **Done when:** D5 is recorded with medians and spread from at least 10 runs.
- **Gate:** `make check`, required.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** D5, P1.11 · **Owner:** Sebastien Rousseau

#### P0.6. Disk Encryption and Recovery

- **Problem:** F1, F2, F21: a stolen disk is readable. `beonux-install` writes the image as it is, and nothing in this repository encrypts.
- **Change:** The installer copies the verified ESP, `/usr`, verity and signature partitions, then creates the root partition as LUKS2 with Btrfs inside and fills it from the image. It never writes personal data to an unencrypted partition. It asks for a passphrase twice, creates a recovery key, shows it once and asks for it back. The TPM is not used yet: with Secure Boot off, a TPM would open the disk for someone who starts the machine from another system (P0.23). `beonux-recovery` learns to open the disk with the recovery key. The key must never reach a log.
- **State:** Partial. `cli/beonux-install` does all of this, and the image test `install` proves it on every image: a virtual USB key is installed, the disk opens with the passphrase and with the recovery key, and a wrong one does not open it. There is no option to leave the encryption out. Left: a real computer.
- **Files:** `cli/beonux-install`, `mkosi.repart/40-root-rw.conf`, `usr/lib/repart.d/40-var-luks.conf`, `mkosi.conf` (initrd), beonux-recovery.
- **Interface:**

```text
# installer, root partition
[Partition]
Type=root
Format=btrfs
Encrypt=key-file
CopyFiles=/
systemd-cryptenroll --recovery-key <partition>
```

- **Test first:** Install in QEMU, then run `cryptsetup isLuks` on the root partition: it fails today.
- **Done when:** The system starts with the passphrase; the recovery key opens the disk from recovery media; a wrong one does not; a marker file written after install is absent from the raw disk; no `--unencrypted` option exists.
- **Gate:** the virtual machine job, required.
- **Breaking:** none: nothing is released.
- **Rollback:** none for an encrypted disk; the recovery key is the way back.
- **Effort:** L · **Depends on:** P0.11 · **Owner:** Sebastien Rousseau

#### P0.7. Signing and Secure Boot

- **Problem:** F20: pull request builds use throwaway keys, which is right for tests; releases are signed by hand.
- **State:** Partial. The owner made the three keys on 2026-12-30. Their secret halves are only in KeePassXC, and every image from core `e626e72` on holds the public ones. The image of CI run 52824704711 was signed afterwards with throwaway keys and started with Secure Boot on, once the certificate had been added by hand in a virtual computer (D242). Left: the same on a real computer, and with the owner's key.
- **Change:** Keep the release key on hardware the owner holds. CI builds unsigned parts, the owner signs, CI verifies, uploads a private draft and publishes only after that. The installer offers Secure Boot enrolment.
- **Files:** `scripts/build-release-image.sh`, `scripts/sign-release.sh`, `mkosi.conf`.
- **Interface:** `KEYS.asc` and the Secure Boot certificate, both in the repository.
- **Test first:** Verify a CI image against the release certificate: it must fail.
- **Done when:** `sbverify` passes on the released UKI, and a tampered `/usr` does not boot.
- **Gate:** release preflight; tamper test in P0.11.
- **Breaking:** none.
- **Rollback:** publish a new key and revoke the old one.
- **Effort:** L · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P0.8. Updates

- **Problem:** F7, F22, F51: the transfers now match, but no update has been run.
- **Change:** Serve version B over HTTP inside the test network and update from A. Publish from GitHub Releases until D12 names a host. Remove `updates.beonux.org` from shipped files until it resolves.
- **Files:** `usr/lib/sysupdate.d/*.transfer`, beonux-upgrade.
- **Interface:** `beonux-ctl update [--check]`.
- **Test first:** The A to B job fails today because it does not exist; it must also fail with a wrong signature.
- **Done when:** B boots from the idle slot and A stays bootable.
- **Gate:** the virtual machine job, required.
- **Breaking:** none.
- **Rollback:** boot the previous entry.
- **Effort:** M · **Depends on:** P0.11 · **Owner:** Sebastien Rousseau

#### P0.9. Health Check and Blessing

- **Problem:** F4, F34: greetd being active does not mean a person can sign in. Also F380, F381.
- **Change:** Before a start is approved, `beonux-upgrade health` checks that greetd, which exits when its greeter does, has run for 10 seconds without a restart and that no unit failed. A desktop that stops again and again says so in a window with two buttons.
- **State:** Done. The way back to the old version passes on every image, and the failed version is named and not offered again. On image 200 the window appeared after the fifth stop, and its button brought the desktop back.
- **Files:** `beonux-health.service`, beonux-upgrade `src/trial.rs`.
- **Interface:** `beonux-upgrade health`, with no options: exit status 0 keeps the system.
- **Test first:** Replace the greeter with `/bin/false`: the old service approved it in a container; the same test on a Beonux image is P0.11's.
- **Done when:** That slot is not blessed, the machine returns to the old one, and `beonux-ctl update` names the failed version and does not offer it again.
- **Gate:** the virtual machine job, required.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** P0.11 · **Owner:** Sebastien Rousseau

#### P0.10. Session Defaults and Keyboard

- **Problem:** F103, F105; F41, not rechecked.
- **Change:** Delete the fixed layout from niri's configuration, so niri takes the system's. Ask for the layout on the first screen, before any password, and set it for console and desktop with systemd-localed. Remove the hand-started `xwayland-satellite`. Compare the binds with the Workbook table.
- **State:** Partial. The installer asks for the keyboard before the passphrase and writes it to `/etc/vconsole.conf` of the new system. The window manager and System Settings read it there, and no layout is fixed in `config.kdl` any more. A person with a layout without Latin letters gets `us` for the question and both on the desktop, changed with Alt and Shift. Open: variants such as Dvorak and bépo; an image with all of it.
- **Files:** `niri/config.kdl`, `beonux-create-account`, greeter configuration.
- **Interface:** `localectl set-x11-keymap <layout>`, which also sets the console.
- **Test first:** In a virtual machine choose French and press the key marked A on that layout: `q` appears today.
- **Done when:** The same password works at the console, greeter and lock screen with a French and a German layout; the binds test and `niri validate` pass.
- **Gate:** sign-in job; `make check`.
- **Breaking:** shortcuts may change.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P0.11. Virtual Machine Tests

- **Problem:** F35, F73, F91. Also F379. Also F383.
- **State:** Partial. Eight jobs run for every image: sign-in, screens, starts, update, trial, rollback, tamper and install. Secure Boot is the ninth, first in image 200. Left: main requires none of them.
- **Change:** One QEMU harness with OVMF and swtpm, driven over a serial console and QMP instead of OCR. Five independent jobs: sign-in and shell; install; update; rollback; tamper. The sign-in job also locks the screen, quits niri and expects the greeter (F106). Remove `|| true` from `mkosi.postinst`. The container script and the OCR check are deleted.
- **Files:** `scripts/test-vm.py`, `.github/workflows/build-release.yml`, `mkosi.postinst`.
- **Interface:** `make test-vm CASE=<signin|screens|starts|update|trial|rollback|tamper|install|secureboot|store|disc>`.
- **Test first:** Each case is first run against an image broken on purpose and must fail.
- **Done when:** All nine pass on x86-64-v3 for every PR, run in parallel.
- **Gate:** the nine jobs, required.
- **Breaking:** none.
- **Rollback:** a case can be reverted alone.
- **Effort:** L · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P0.12. Hardening

- **Problem:** F31, F99.
- **Change:** Remove `cachy-update`, `pacman-contrib`, `fakeroot`, the CachyOS keyring and mirrorlists; write `pacman.conf` per profile or not at all. Set a ceiling on `systemd-analyze security` per enabled service.
- **Files:** `mkosi.conf`, `mkosi.postinst`, `mkosi.extra/etc/pacman.conf`.
- **Interface:** none.
- **Test first:** A denied-package check on the manifest fails today on `cachy-update`.
- **Done when:** The denied list is empty and every service is under its ceiling.
- **Gate:** manifest check in the image job; P0.11.
- **Breaking:** no package front end on the machine.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** D27 · **Owner:** Sebastien Rousseau

#### P0.13. No Default Credentials

- **Problem:** F16, F17 and F18.
- **State:** Done. The sign-in test proves it on every image.
- **Change:** Make the account of D51 at the first start, with a password that has already expired. The login screen selects it and asks for a new password.
- **Files:** `beonux-create-account`, `etc/pam.d/greetd`, `packages/dux-greeter/sign-in.patch`, `packages/beonux-greetd`, `scripts/test-vm.py`.
- **Interface:** none.
- **Test first:** Sign in with a wrong password, with the public one, with two different new ones and with the public one again: no desktop opens.
- **Done when:** Only a new password, typed twice, opens the desktop.
- **Gate:** sign-in job, required.
- **Breaking:** none.
- **Rollback:** none wanted.
- **Effort:** S · **Depends on:** P0.11 · **Owner:** Sebastien Rousseau

#### P0.15. Protected Main

- **Problem:** F27 is fixed; F30 remains.
- **Change:** A ruleset on main: pull request, signed commits, required checks, no force push, and a check that signing keys, workflows and `family.lock` change only with the owner's approval. The owner applies it after the launch merge or with a bypass for it.
- **State:** Partial. The rules are written as one script, `protect-main.sh`, which the owner runs (D190).
- **Files:** ruleset JSON in `.github/rulesets/`.
- **Interface:** none.
- **Test first:** `gh api repos/beonux/beonux-core/rulesets` lists none today.
- **Done when:** A PR with a failing check cannot be merged.
- **Gate:** the ruleset, watched by P0.19.
- **Breaking:** none.
- **Rollback:** disable the ruleset.
- **Effort:** S · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P0.16. Security Contact

- **Problem:** F29 is fixed; F71 remains.
- **Change:** Turn on private vulnerability reporting in every repository. Use one domain: SECURITY.md here now names the form and no mailbox; other members still need the same edit.
- **Files:** `SECURITY.md`; repository settings.
- **Interface:** none.
- **Test first:** The API returned `false` for beonux-core and beonux-iso until 2026-12-26. It now returns `true` for all 15; a SECURITY.md that names a mailbox still fails.
- **Done when:** It returns `true` for all 15 and no SECURITY.md names a mailbox.
- **Gate:** P0.19's audit.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** D16, D12 · **Owner:** Sebastien Rousseau

#### P0.18. Retire beonux-builder

- **Problem:** F52, F53, F54, not rechecked.
- **Change:** A README that points here, close the issue, archive.
- **Files:** beonux-builder `README.md`.
- **Interface:** none.
- **Test first:** The repository is not archived.
- **Done when:** It is archived.
- **Gate:** none; an archive cannot change.
- **Breaking:** none.
- **Rollback:** unarchive.
- **Effort:** S · **Depends on:** D14 · **Owner:** Sebastien Rousseau

#### P0.19. Organisation Settings as Code

- **Problem:** F70. On 2026-12-26 the scanners were enabled everywhere except beonux-iso, by hand. Nothing would notice if one were switched off.
- **Change:** One file states the wanted settings; one script compares and, when the owner runs it with `--apply`, corrects them.
- **State:** Partial. All 25 repositories have their entry for the OpenSSF badge, 94 to 99 % answered; what is missing needs a release, a second person or a filled `main`. `cargo-deny` runs where it was missing (D194). Left: rulesets, and the script that compares.
- **Files:** `beonux/.github`: `settings.json`, `scripts/audit-org.sh`.
- **Interface:** `audit-org.sh [--apply]`.
- **Test first:** The audit lists the differences today.
- **Done when:** It reports none across all repositories.
- **Gate:** weekly workflow in `beonux/.github`.
- **Breaking:** none.
- **Rollback:** apply the previous file.
- **Effort:** S · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P0.20. One beonux-ctl, in Rust

- **Problem:** F37, F64, F65, F92.
- **Change:** Make each command act or return an error; report an unavailable probe as unknown, never as 0; split `lib.rs` by command; package the binary; delete the bash version in the same commit.
- **State:** Done. The one in Rust is in the image since image 197.
- **Files:** `cli/beonux-ctl/src/`, a new `packages/beonux-tools/PKGBUILD`, `mkosi.extra/usr/bin/beonux-ctl`.
- **Interface:**

```text
enum Probe<T> { Known(T), Unavailable(String) }
// doctor exits 3 when any required probe is Unavailable
```

- **Test first:** `PATH=/nonexistent beonux-ctl doctor` must exit 3; today it exits 0 with 0 sockets. `power-mode performance` must change the system's profile.
- **Done when:** The bash and Rust versions give the same answers on a recorded set of inputs, then the bash one is gone.
- **Gate:** unit tests, sign-in job, and a check that the image has one `beonux-ctl`.
- **Breaking:** output text may change; JSON gains `unknown`.
- **Rollback:** restore the bash file.
- **Effort:** M · **Depends on:** P0.24 · **Owner:** Sebastien Rousseau

#### P0.21. Search and Assistant Fail Closed

- **Problem:** F66, F67, F68, F97.
- **Change:** A policy file that cannot be read in full closes all files; search and the assistant go on without them, so that a typing error does not take the launcher away. No address is read from the policy. Storage is 0600. The text of files that look like passwords, and of links, is never kept. The model listens on a private Unix socket (D26), and systemd refuses it every other address family (`IPAddressDeny=` has no effect for a service of a person).
- **State:** Partial. Written and tested in beonux-core and beonux-ai on 2026-12-28; no image has it, and no model has answered through the socket.
- **Files:** `usr/bin/beonux-search` here and in beonux-settings; `usr/bin/beonux-assist` and `beonux-ai.service` in beonux-ai.
- **Interface:** the socket `$XDG_RUNTIME_DIR/beonux-ai/model.sock`.
- **Test first:** The malformed policy from F66: today the private file is returned.
- **Done when:** That run reads nothing; the model answers in an image, and `ss -tuln` stays empty meanwhile.
- **Gate:** `make check`, required.
- **Breaking:** programs that used the port 11434 find nothing there.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** D25, D26 · **Owner:** Sebastien Rousseau

#### P0.22. Publish Only What CI Boots

- **Problem:** F72.
- **Change:** Make x86-64-v3 the default in the build scripts, README and installer. Keep znver4 buildable and marked experimental. A scheduled 24-hour wait for a missing runner becomes an immediate skip that says so.
- **State:** Done on 2026-12-29: `mkosi.conf`, the Makefile and three scripts take x86-64-v3, and a test compares the default with what CI builds.
- **Files:** `mkosi.conf`, `scripts/build-local.sh`, `README.md`, `build-release.yml`.
- **Interface:** `PROFILE=x86-64-v3` by default.
- **Test first:** A check that the default profile is in the CI matrix fails today.
- **Done when:** It passes.
- **Gate:** `make check`, required.
- **Breaking:** the default download changes; nothing is released yet.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** D29 · **Owner:** Sebastien Rousseau

#### P0.24. Rust Core

- **Problem:** F93, F107; D37. The decisions are spread over bash, Python and two Rust crates.
- **Change:** Create `core` with no dependencies, no unsafe code, no `String`, no maps and no input or output. It takes numbers, flags and byte slices and returns a number or yes or no: Anneal's strictest profile cannot check code that builds an enum. It holds what the preview needs: version order, choice of slot, whether to bless or fall back, match of one image to the signed manifest, whether a disk may be erased, and whether the search policy allows a file. beonux-upgrade calls it directly. The bash installer calls it through `beonux-upgrade` subcommands until its own port (P1.5). Delete each old decision in the commit that replaces it.
- **Files:** beonux-decisions: `src/lib.rs`, `tests/`, `proofs/anneal/`; beonux-upgrade, `beonux-install`, `beonux-search`.
- **Interface:**

```text
pub fn version_rank(major: u32, minor: u32, patch: u32, build: u32) -> u128
pub fn is_fallback(running: u128, candidate: u128, candidate_good: bool, other: u128, other_good: bool) -> bool
pub fn has_passed_trial(failures_known: bool, failed_services: u32, login_running: bool, login_seconds: u32) -> bool
// to come: may_erase, image match, search policy; each returns bool
```

- **Test first:** Two images that match one manifest entry must be refused; the Rust selector takes the first today (F101).
- **Done when:** Every function gives the recorded answer of the code it replaces, except where a finding says that answer was wrong; no caller compares versions, slots or disks itself.
- **Gate:** unit tests, the comparison run and P1.31's job, required.
- **Breaking:** none: nothing is released.
- **Rollback:** each decision is one commit.
- **Effort:** M · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P0.23. Unlock With the TPM

- **Problem:** F1; D3 is only half met by P0.6.
- **Change:** After Secure Boot is enrolled (P0.7), offer TPM2 unlock bound to PCR 7 and a signed PCR 11 policy, with an optional PIN. Keep the passphrase and recovery key.
- **Files:** beonux-upgrade, `mkosi.conf`.
- **Interface:** `systemd-cryptenroll --tpm2-device=auto --tpm2-pcrs=7 --tpm2-public-key=<key> --tpm2-public-key-pcrs=11 <partition>`.
- **Test first:** With swtpm, start an unsigned image: the disk must stay shut.
- **Done when:** Unlock works across a UKI update with no prompt; a changed key set or a cleared TPM brings back the passphrase prompt.
- **Gate:** the virtual machine job, required.
- **Breaking:** none.
- **Rollback:** remove the TPM slot; the passphrase still works.
- **Effort:** M · **Depends on:** P0.6, P0.7 · **Owner:** Sebastien Rousseau

#### P1.1. Shell Restyle

- **Problem:** F43, F44, F48, F50.
- **Change:** per WB screen cards: a theme file with light and dark keys, glass component, token singleton, motion singleton with the guide's springs, type scale, radii per surface.
- **Files:** beonux-shell `dms/settings.json`, `theme/`, `shell/Common/`.
- **Interface:** the shell's theme file format.
- **Test first:** a QML test that loads light mode and expects Porcelain's surface colour fails today.
- **Done when:** the shell conformance audit passes 60 of 68 rules or more.
- **Gate:** beonux-shell CI (P1.15) with screen tests.
- **Breaking:** none for users; settings keys change.
- **Rollback:** revert per card.
- **Effort:** L · **Depends on:** P1.13, P1.15 · **Owner:** Sebastien Rousseau

#### P1.2. Token Pipeline

- **Problem:** F42; shell `tokens.json` is a hand-written partial copy.
- **Change:** beonux-design-tokens generates niri, shell, GTK, Qt, kitty, helix, fontconfig and Plymouth values from one tokens.json (WB p13).
- **Files:** new repository beonux-design-tokens.
- **Interface:** generated config files.
- **Test first:** a scan for literal colours in other repositories finds them today.
- **Done when:** the scan finds none.
- **Gate:** the scan in each repository's CI.
- **Breaking:** none.
- **Rollback:** revert to literals.
- **Effort:** L · **Depends on:** D13 · **Owner:** Sebastien Rousseau

#### P1.3. Icon Conformance

- **Problem:** F57 to F63 (F9, F10, F14 fixed in v0.0.1).
- **Change:** beonux-icons v0.0.3: status colour classes, device drawings, folder and category glyphs and hues, emblem fills, aliases for duplicate drawings, `beonux-` prefixes, tests that pin the appendix's meanings and hash the output; the demo's type, scale and gate text.
- **Files:** beonux-icons `beonux_icons/catalog/*.py`, `beonux_icons/glyphs/places.py`, `tests/`, `tools/panels.py`, `tools/apps.py`.
- **Interface:** icon names: added `beonux-*` names; old invented names kept as aliases for one release.
- **Test first:** a test reading the guide's appendix classes fails on battery 10% and security-low.
- **Done when:** the conformance audit reports no Fail.
- **Gate:** beonux-icons `make check`.
- **Breaking:** none while aliases stay.
- **Rollback:** revert the release.
- **Effort:** M · **Depends on:** D22 · **Owner:** Sebastien Rousseau

#### P1.4. Control Centre and Status Colours

- **Problem:** F12, F13, F49.
- **Change:** focusable tiles with accessible names, a three-state Power Mode, status colours per appearance from the token reference.
- **Files:** beonux-shell control centre modules, theme file.
- **Interface:** none.
- **Test first:** a contrast test of the Porcelain status colours fails today (1.74:1).
- **Done when:** every status colour reaches 3:1 on both cards and tiles take keyboard focus.
- **Gate:** beonux-shell CI.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** P1.1 · **Owner:** Sebastien Rousseau

#### P1.5. Installer

- **Problem:** F23, F101; no installation has been tested.
- **Change:** The USB key holds the normal image of a release, and nothing else (D104). `beonux-install` copies the system that is running. It first reads all of `/usr`, so that the kernel compares every block with its hash. `systemd-repart` then divides the disk and copies the system, its hashes and the signature. `veritysetup` compares the copy with the signed hash. The start partition is copied too, and keeps only the version that runs. The settings of a new system come from an archive in the signed `/usr`, never from what somebody did on the key. The last partition is encrypted before a file goes in (P0.6). A disk in use is not offered.
- **State:** Partial. The image test `install` starts from a virtual USB key and passes on every image. A copy that was cut short leaves a disk that says so, and the USB key's own settings stay behind. Left: a real computer, and a first USB key written with balenaEtcher (D168).
- **Files:** `cli/beonux-install`, `usr/share/beonux/install/`, `mkosi.finalize`, `scripts/vm_install.py`.
- **Interface:** `beonux-install [--disk DEVICE] [--keyboard NAME] [--dry-run]`.
- **Test first:** `scripts/test-vm.py install` with the image as a USB key: the installer finds no image there today.
- **Done when:** USB image to installed disk to desktop in QEMU; a damaged key is refused before the disk is touched, and nothing from the key's own settings is on the disk.
- **Gate:** install job, required.
- **Breaking:** none before a release.
- **Rollback:** ship the shell version.
- **Effort:** L · **Depends on:** P0.11, D23 · **Owner:** Sebastien Rousseau

#### P1.6. First Run and Settings

- **Problem:** no account flow exists (the gap F17 filled).
- **Change:** the nine first-run screens of WB p28 to p31 in beonux-firstrun; Settings in beonux-settings.
- **Files:** new repositories per D13.
- **Interface:** first-run and Settings screens.
- **Test first:** a screen test for the account screen fails today.
- **Done when:** screen tests pass in Dusk and Porcelain.
- **Gate:** screen-test job.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** L · **Depends on:** P0.13, D13 · **Owner:** Sebastien Rousseau

#### P1.7. Boot Continuity, Sound and Wallpapers

- **Problem:** F40, not rechecked in full; the theme here still uses the script module.
- **Change:** Done in the source: `packages/beonux-plymouth` brings the theme, and Beonux Sans alone for the initrd; the local theme is gone. Open: a recording that shows no flash.
- **Files:** `packages/beonux-plymouth`, `mkosi.conf`.
- **Interface:** none.
- **Test first:** The origin check (P1.20) reports the theme as unowned.
- **Done when:** One theme, from the package; a recording shows no flash.
- **Gate:** P1.20's check; screen tests.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** P1.21 · **Owner:** Sebastien Rousseau

#### P1.8. Licences and Notices

- **Problem:** F11, F24, F46, F94.
- **Change:** Annotate every path in `REUSE.toml` with its real owner and licence. Third-party files are never marked as the owner's.
- **Files:** `REUSE.toml` in each repository.
- **Interface:** none.
- **Test first:** `reuse lint` fails today.
- **Done when:** It passes in every repository.
- **Gate:** `make check`, required.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** P1.20 removes 2,064 of the files first · **Owner:** Sebastien Rousseau

#### P1.9. Extensions

- **Problem:** F33.
- **Change:** Three signed system extensions: NVIDIA, developer tools, local AI. Built from the same snapshot as the base and versioned with it.
- **Files:** `sysext/`, `mkosi.profiles/nvidia/`.
- **Interface:** `beonux-ctl extension enable <nvidia|developer|ai>`.
- **Test first:** Enable an extension of another version: it must be refused.
- **Done when:** Each loads, and an update moves base and extensions together.
- **Gate:** the virtual machine job, required.
- **Breaking:** tools move out of the base.
- **Rollback:** keep them in the base.
- **Effort:** L · **Depends on:** P0.7, D27 · **Owner:** Sebastien Rousseau

#### P1.10. Budget Gate

- **Problem:** F89; nothing stops growth.
- **Change:** Record size, UKI, packages, boot time, memory, processes and sockets per build; compare with `budgets.toml`. Timing uses the median of 5 boots and a tolerance taken from the measured spread.
- **State:** Partial. `budgets.toml` holds the size, the start file, packages, memory, processes and five response times; CI stops above them. Left: the CPU and network of a quiet desktop, and a run on a real computer.
- **Files:** `budgets.toml`, `scripts/check-budgets.py`, workflow.
- **Interface:**

```text
[uki]
max_mib = 210
```

- **Test first:** Set the UKI limit to 180: the job must fail.
- **Done when:** Every budget in section 10 is measured and enforced.
- **Gate:** the budget job, required.
- **Breaking:** none.
- **Rollback:** raise a budget in a commit that says why.
- **Effort:** M · **Depends on:** P0.11, P1.23 · **Owner:** Sebastien Rousseau

#### P1.11. Certified Hardware

- **Problem:** no hardware run; F117.
- **Change:** a test rack starting with the GEEKOM A9 Max (Ryzen AI 9 HX 370, Radeon 890M). It starts from a USB key first, which leaves the PC's own disk alone. The wiki calls this machine Zen 4; it is Zen 5.
- **Files:** `docs/`, hardware runner.
- **Interface:** none.
- **Test first:** The first start from the key: graphics, Wi-Fi, Bluetooth, sound, sleep.
- **Done when:** install, boot and health pass on each certified machine per release.
- **Gate:** release preflight.
- **Breaking:** none.
- **Rollback:** decertify a machine.
- **Effort:** L · **Depends on:** P1.5 · **Owner:** Sebastien Rousseau

#### P1.12. Icons as a Package

- **Problem:** F25: the themes are gone from the tree, the generator is not.
- **Change:** Delete `scripts/generate-icons.py`, its tests and its benchmark.
- **Files:** `scripts/generate-icons.py`, `tests/test_generators.py`, `docs/BENCHMARKS.md`.
- **Interface:** none.
- **Test first:** A check that no icon generator exists here.
- **Done when:** Image icons match the pinned beonux-icons commit byte for byte.
- **Gate:** `make check`, required.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P1.13. Repository Layout

- **Problem:** F26, F45.
- **Change:** Record the split as D13. Reconnect beonux-shell to upstream's history through `upstream.lock` or a merge base, so fixes can be taken.
- **Files:** beonux-shell.
- **Interface:** none.
- **Test first:** Merge one upstream fix today and count the conflicts.
- **Done when:** An upstream release merges with conflicts only in files Beonux changed.
- **Gate:** a monthly upstream merge check.
- **Breaking:** none.
- **Rollback:** keep the present history.
- **Effort:** L · **Depends on:** D13 · **Owner:** Sebastien Rousseau

#### P1.14. One Product Name

- **Problem:** F39.
- **Change:** Write "Beonux" in text and keep the lower case for the drawn name, commands, packages and repositories (D28).
- **State:** Partial. `scripts/check-name.py` or a copy of it runs in thirteen repositories and the three of the websites. Missing: the `AGENTS.md` files, which only the owner changes.
- **Files:** `mkosi.postinst` and all members.
- **Interface:** none.
- **Test first:** the lint failed on the texts it was written for.
- **Done when:** It finds none in any repository.
- **Gate:** `make check`, required.
- **Breaking:** the visible name changes.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P1.15. beonux-shell CI and Protected Main

- **Problem:** F47: CI exists; 2 of the last 8 runs on main failed.
- **Change:** Fix the failures, then the ruleset.
- **Files:** beonux-shell `.github/workflows/`.
- **Interface:** none.
- **Test first:** `gh run list --branch main` shows the failures.
- **Done when:** 10 green runs in a row, and main is protected.
- **Gate:** the ruleset.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** P0.19 · **Owner:** Sebastien Rousseau

#### P1.16. beonux-icons to 9

- **Problem:** F55, F56.
- **Change:** an AUR package, a coverage floor with a stated reason, REUSE lint, a devcontainer, codespell, the CII badge.
- **Files:** beonux-icons `pkg/`, `Makefile`, `.devcontainer/`.
- **Interface:** `pacman -S beonux-icons` once in the AUR.
- **Test first:** `make check` has no coverage step today.
- **Done when:** the Repository average is 8 or more and Scorecard reaches the ceiling in section 5.
- **Gate:** `make check`.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P1.17. Rust Workspace for All First-Party Tools

- **Problem:** F81, F93.
- **Change:** The programme above. For each program: record what the old one does on a fixed input set, port it, compare, delete the old one in the same commit. Merge the parsers, versions and translations that beonux-ctl and beonux-upgrade both hold.
- **Files:** beonux-upgrade as a workspace: `ctl`, `upgrade`, `firstrun`, `install`; decisions come from beonux-decisions, pinned by commit.
- **Interface:**

```text
beonux-decisions   version, slot, health, disk and policy decisions; its own repository
crates/system  manifest reading, account, i18n, SystemOps
crates/ctl    beonux-ctl
crates/upgrade, crates/firstrun, crates/install
```

- **Test first:** Derived account names are valid or empty for every input: "3D Ana" fails today. An empty result asks the person to type one.
- **Done when:** No first-party file in the image starts with a shell or Python shebang, except those listed with a reason.
- **Gate:** a shebang check on the built image; coverage and mutation thresholds in the workspace.
- **Breaking:** commands keep their names; old paths become symlinks for one release.
- **Rollback:** each port is one commit.
- **Effort:** L · **Depends on:** P0.24, D25, P0.11 · **Owner:** Sebastien Rousseau

#### P1.18. Lean Tied to Shipped Code

- **Problem:** F74, F75, F76, F77.
- **Change:** Keep a model only when it guards behaviour. Version: prove a total order, including `-dev.N` and the parse limits. Updates: prove that no sequence of update, failure and reboot loses the last blessed slot. Policy: prove that unreadable means denied. For each, print cases from Lean and run them through the Rust function. Correct THREAT_MODEL.md. Remove template proofs from the siblings (D30).
- **Files:** `proofs/`, `docs/THREAT_MODEL.md`, `scripts/check-proofs.py`, the 10 siblings.
- **Interface:**

```text
-- models: beonux_decisions::version::compare
theorem cmp_trans (a b c : Version) :
    a ≤ b → b ≤ c → a ≤ c
```

- **Test first:** `check-proofs.py` looks up each theorem the documents cite: 5 are missing today. Change one comparison in Rust: the differential test must fail.
- **Done when:** Every cited theorem exists, names a function that exists, and has a differential test over at least 10,000 cases.
- **Gate:** the Lean job and `check-proofs.py`, required.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** P1.17, D30 · **Owner:** Sebastien Rousseau

#### P1.19. ClusterFuzzLite on Shipped Code

- **Problem:** F78, F79, F80.
- **Change:** Targets for the release manifest, policy file, account name, `/proc` and `lsblk` parsers, version strings and command line, all in the workspace. Assert properties, not only absence of crashes: a derived name is valid; a selected image is the only match; parse then print returns the input. Commit the lock file. Add a storage repository, a daily prune and a weekly coverage run; the ClusterFuzzLite guide requires pruning when batch fuzzing runs. Replace the copied harness in siblings with their own parsers, or remove it where they parse nothing.
- **State:** Partial. `make check` replays 62 inputs through the properties of every target. Left: storage, prune and coverage runs, and targets for the parsers in P1.17.
- **Files:** `fuzz/`, `.clusterfuzzlite/`, `.github/workflows/cflite-*.yml`, siblings.
- **Interface:** `make fuzz-replay`.
- **Test first:** The account target with "3D Ana" as a seed fails today once it asserts validity.
- **Done when:** Each shipped parser has a target, at least 80% line coverage from its corpus, and past crashes replay in `make check` in under 10 seconds.
- **Gate:** the PR fuzzing job and `make check`, required.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** P1.17; a repository and token from the owner · **Owner:** Sebastien Rousseau

#### P1.20. Remove Copies

- **Problem:** F82, F83.
- **Change:** The vendored shell is deleted, and beonux-iso takes the shell only from beonux-shell (2026-12-28). Make beonux-settings the owner of shared configuration and install it as a package. Reconcile `beonux-create-account` first: this repository's version is the newer and has the six languages.
- **Files:** `mkosi.extra/usr/share/beonux/shell/`, `mkosi.extra/etc/`, beonux-settings, beonux-iso `scripts/stage-desktop.sh`.
- **Interface:** none.
- **Test first:** `check-image-origin.py` lists files in the image owned by no package or by two sources; it lists 2,064 shell files today.
- **Done when:** The list holds only files named in a short allowlist with reasons.
- **Gate:** `check-image-origin.py` in the image job, required.
- **Breaking:** paths under `/usr/share/beonux/shell` go.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** P1.21 · **Owner:** Sebastien Rousseau

#### P1.21. Family Lock File

- **Problem:** F84.
- **Change:** One `family.lock` names a commit for each member. PKGBUILDs, the ISO build and CI read it. A pinned commit must be on the member's main once the launch merge is done.
- **Files:** `family.lock`, `packages/*/PKGBUILD`, beonux-iso scripts.
- **Interface:**

```text
beonux-shell   <40-character commit>
beonux-upgrade <40-character commit>
```

- **Test first:** A check that every pin is reachable from main fails today for beonux-upgrade.
- **Done when:** The image and the ISO report the same commits in os-release.
- **Gate:** `check-family.py` in `make check` of beonux-core and beonux-iso.
- **Breaking:** none.
- **Rollback:** previous lock file.
- **Effort:** M · **Depends on:** the launch merge · **Owner:** Sebastien Rousseau

#### P1.22. One Installer Path

- **Problem:** F85.
- **Change:** Apply D23. If Calamares stays, it calls `beonux-install` and its pacstrap modules go. If not, archive it with a pointer.
- **Files:** beonux-calamares.
- **Interface:** none.
- **Test first:** Install with Calamares and look for a verity partition: there is none in its configuration today.
- **Done when:** Every documented installation ends with the same partition table.
- **Gate:** install job.
- **Breaking:** none.
- **Rollback:** unarchive.
- **Effort:** M · **Depends on:** D23, P1.5 · **Owner:** Sebastien Rousseau

#### P1.23. Useful SBOM and Size Report

- **Problem:** F86.
- **Change:** Join the manifest with the package database inside the build root: installed size, licence, package URL, hash. Add first-party packages with their commits. Print the 20 largest and the change since the last release.
- **State:** Partial. Each package has its maker, licence, website, size and hash. Left: package URLs for the libraries inside our programs, and the comparison with the last release.
- **Files:** `scripts/generate-sbom.py`, workflow.
- **Interface:** `sizes.json`: package, bytes, required by.
- **Test first:** A test that rejects a component without licence or package URL; every one fails today.
- **Done when:** Sizes in the report add up to the `/usr` tree within 2%.
- **Gate:** SBOM check in the image job, required.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P1.24. Package Diet

- **Problem:** F87, F88.
- **Change:** Apply D27, then D31, one change per commit, measured by P1.23. Move the file chooser to the gtk portal. Try screen sharing in a browser and a meeting before the GNOME portal goes.
- **Files:** `mkosi.conf`, `niri-portals.conf`, `sysext/`.
- **Interface:** none.
- **Test first:** The denied-package check extended with `nautilus` and `mise`.
- **Done when:** The base has 420 packages or fewer, not counting the 65 of D42, and the sign-in, file chooser and screen sharing checks pass.
- **Gate:** P1.10's package budget; denied list.
- **Breaking:** moved tools need their extension; no file manager window unless one is chosen.
- **Rollback:** put a package back.
- **Effort:** M · **Depends on:** D27, D31, P1.9, P1.23 · **Owner:** Sebastien Rousseau

#### P1.25. Working Tools and Tidy CI

- **Problem:** F90, F95, F96, F100.
- **Change:** Commit `rustfmt.toml`. Set `persist-credentials: false`, hash-pinned pip and per-job permissions. Rename the container workflow. Bring the four build scripts under the complexity ceiling and check it.
- **State:** Partial. A test names every `make` target; `make install` and a man page are there. Left: the licence texts are checked before a push, the devcontainer, and the four long build scripts.
- **Files:** `Makefile`, `scripts/`, `.github/workflows/`, `rustfmt.toml`.
- **Interface:** none.
- **Test first:** A smoke test that runs each `make` target with `--dry-run` and checks the files it names. `make iso` is gone (D104).
- **Done when:** It passes, and Scorecard's Pinned-Dependencies and Token-Permissions alerts close.
- **Gate:** `make check`, required.
- **Breaking:** `make iso` is gone.
- **Rollback:** revert.
- **Effort:** S · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P1.27. Defaults That Updates Can Change

- **Problem:** F104.
- **Change:** Give each home a three-line file that includes the system's, where the program allows it: niri has had `include` since 25.11, and kitty and GTK's CSS have their own. Where it does not, record the hash of the copy, replace it on update if the person never changed it, and leave it alone if they did. For `/etc`, compare with the image's version and list the differences.
- **Files:** `beonux-first-login`, `usr/share/beonux/`, beonux-upgrade.
- **Interface:**

```text
// ~/.config/niri/config.kdl
include "/usr/share/beonux/niri/config.kdl"
// your changes below
beonux-ctl config diff
```

- **Test first:** Create an account on image A, change a default in image B, update: the account keeps the old default today.
- **Done when:** An untouched account gets the new default; a changed file is kept, and `config diff` shows both.
- **Gate:** update job, required.
- **Breaking:** existing test accounts need one migration.
- **Rollback:** copy as before.
- **Effort:** M · **Depends on:** P0.8 · **Owner:** Sebastien Rousseau

#### P1.28. petitcarnets for Every Terminal Screen

- **Problem:** First run, installer, update and recovery each draw their own prompts, and none is tested as a screen.
- **Change:** Build them on petitcarnets: list and text input for the account and keyboard, a progress bar for writing and updating, a table for `doctor`. `beonux-ctl` with no argument opens a small dashboard. `ACCESSIBLE=1` gives plain lines for screen readers. Every command keeps a non-interactive form. Ship the library's example programs in the developer extension, not the base.
- **Files:** workspace `Cargo.toml`, `crates/ctl`, `crates/firstrun`, `crates/install`, beonux-recovery.
- **Interface:**

```text
[dependencies]
petitcarnets = "=0.0.12"
```

- **Test first:** Run the `textinput`, `list-default` and `progress-animated` examples on the Linux console (`TERM=linux`), where first run happens. Its tests and documents do not mention that terminal. Fix what fails in petitcarnets first.
- **Done when:** Each screen has golden tests at 80x24 in six languages, and the first-run screen works on the console and in kitty.
- **Gate:** workspace tests; sign-in and install jobs.
- **Breaking:** prompts look different; options do not change.
- **Rollback:** plain prompts, kept as the fallback.
- **Effort:** M · **Depends on:** D33, P1.17 · **Owner:** Sebastien Rousseau

#### P1.30. Offline Manual in Six Languages

- **Problem:** The manual is a file in the repository; a person whose network or update fails cannot read it.
- **Change:** Convert `docs/USER-MANUAL.md` and its translations at build time to plain pages in the image, with a troubleshooting page for updates, rollback and the recovery key.
- **Files:** `docs/USER-MANUAL.md`, `usr/share/doc/beonux/`.
- **Interface:** `beonux-ctl help [topic]`.
- **Test first:** With networking off, open the rollback page: there is none today.
- **Done when:** Every topic opens in each language, and each command in it runs in the smoke test.
- **Gate:** `make check`, required.
- **Breaking:** none.
- **Rollback:** remove the pages.
- **Effort:** M · **Depends on:** P1.28 · **Owner:** Sebastien Rousseau

#### P1.31. Lean and Anneal on Every Decision

- **Problem:** F107, F74 to F77; D35.
- **Change:** Verify `core` (P0.24) one function at a time, and the whole crate each time. Version order, rollback choice and the trial decision are done. Split parsing into a thin reader that finds byte ranges and a decision that takes numbers and slices. For each function write the specification first, then the proof. Remaining programs may call `core` but may not decide anything themselves. Pin the Anneal version and the hash of its toolchain. Keep the comparison tests too, because Anneal is alpha.
- **Files:** beonux-decisions: `proofs/anneal/{request.json,*.lean}`, `Makefile`, `.github/workflows/ci.yml`, `docs/ASSURANCE.md`.
- **Interface:** `cargo anneal verify --request proofs/anneal/request.json --receipt-out target/anneal-receipt.json`.
- **Test first:** Change `<` to `<=` in the version order: the check must fail. Eleven such mistakes were tried and refused on 2026-12-26: three in version order, four in rollback choice, four in the trial decision.
- **Done when:** The receipt reads `crate_verified`, with no taint, no excluded item and no `sorry`; `docs/ASSURANCE.md` lists each assumption and everything that is not proven.
- **Gate:** the Lean and Anneal jobs, required from 0.0.1; the receipt is attached to each release.
- **Breaking:** none.
- **Rollback:** none for a release: the image waits (D37).
- **Effort:** L · **Depends on:** P0.24 · **Owner:** Sebastien Rousseau

#### P1.32. One Design, One Language

- **Problem:** F108, F39; D36. Also F375, F377.
- **Change:** Design: every colour, radius, duration and font in shell, installer, greeter, boot and icons is generated from `tokens.json` (P1.2). Words: one `docs/GLOSSARY.md` with British spelling and one name for each thing (slot, update, recovery key), the same terms in all six languages, and one message catalogue shared by the Rust tools and the shell. Code: Rust for every program we write, QML for desktop screens, POSIX or bash only in build files, Go only inside the upstream shell. One lint, format and commit setup, taken by siblings through P1.20.
- **Files:** `docs/GLOSSARY.md`, `scripts/check-cohesion.py`, `family.lock`, all members.
- **Interface:** `python3 scripts/check-cohesion.py [--repo PATH]`.
- **Test first:** A colour outside the tokens fails: `beonux-install` holds six typed by hand today.
- **Done when:** The check passes in every member; the same six screens (boot, greeter, first run, desktop, installer, recovery) are reviewed side by side against the Design Guidelines.
- **Gate:** `make check` in every member.
- **Breaking:** none.
- **Rollback:** revert.
- **Effort:** M · **Depends on:** P1.2, P1.14, P1.17 · **Owner:** Sebastien Rousseau

#### P1.33. Screenshots and Video

- **Problem:** F123.
- **Change:** One script drives an installed image through start-up, account, installer, desktop, launcher, controls, settings, update and recovery, in Dusk and Porcelain. Stills are 5120 by 2880. The tour is recorded on the GEEKOM A9 Max, because a virtual machine drops frames. Files go to cloudcdn.pro under new names, such as `desktop-0.0.1-2.webp`, since published files are never replaced.
- **Files:** a capture script in `scripts/`; READMEs, website, wiki and press kit; `clients/beonux*/` in cloudcdn.pro.
- **Interface:** `make capture`.
- **Test first:** The virtual screen at 5120 by 2880, which is untried.
- **Done when:** Every picture and video comes from one named image, loads from cloudcdn.pro, and holds no personal data; no repository serves its own.
- **Gate:** a check in each member that images come from cloudcdn.pro.
- **Breaking:** none.
- **Rollback:** the old names stay online.
- **Effort:** M · **Depends on:** P0.6, P1.11 · **Owner:** Sebastien Rousseau

#### P1.34. System Settings

- **Problem:** F134, F135, F136, F137, F138. Also F373, F374.
- **Change:** Build System Settings in beonux-settings (D44). The first pages are the ones only niri has: Windows, Displays, Keyboard, and Mouse and touchpad. The shell pages follow, and then the Settings in the shell go. Until then one entry shows. The program that writes a niri file is the only one that does. A display change goes back after 15 seconds unless it is kept, even if the window closes. Group its pages as in the [mock-up](https://claude.ai/artifact/J1Z3QbY4k55fi2mk7f9szq): connections; General and appearance; notifications, sound and focus; lock screen, privacy and users; keyboard, mouse and printers; plugins and windows. General holds About, Software update, Storage, Date and time, Language and region, Default apps and Login items. The icons, colours and font are ours. Every page works on a new account, with a lock after 10 minutes. Errors say what happened and what to do. Weather asks for a place, over an encrypted connection.
- **State:** Partial. The 25 pages work in `src/` of beonux-settings, with the eleven settings of D64 and a page for the assistant. The app has its own package in the image, and the shell opens it everywhere; its old window is no longer built in. The helper that adds people and VPNs was run as root in a virtual machine. The pages for Wi-Fi, Bluetooth and updates were tried with a stand-in for the service of the desktop. No USB printer, no real printer, no real battery and no second display was tried. Next: the sign-in test on an image, which now opens the app, checks each control, changes a shortcut, adds and removes people and connects a VPN; then answers in Settings from the assistant (D49).
- **Files:** `quickshell/Common/SettingsTabs.qml`, `quickshell/Modules/Settings/`, `quickshell/translations/`, `core/internal/server/network/` in beonux-shell; `src/` in beonux-settings.
- **Interface:** `dms ipc call settings openWith <page>`; old page names keep working.
- **Test first:** A test that lists the pages in order fails today; so does one that looks for `First Time Setup` on a new account.
- **Done when:** The maintainer has approved the mock-up; the sign-in test opens every page of a new account and finds no raw error; each page is checked in Dusk and Porcelain.
- **Gate:** `system-settings.test.mjs` in beonux-shell; the tests of beonux-settings; `scripts/vm_settings.py` in the sign-in image test here.
- **Breaking:** pages move; search finds them under their old names.
- **Rollback:** revert.
- **Effort:** L · **Depends on:** D45, D49, D50 · **Owner:** Sebastien Rousseau

#### P1.35. Our Own Window Manager

- **Problem:** F188 and F189. niri cannot put a window away, draws its own screens in a style and in words that are not ours, and uses 100 MB.
- **Change:** Five steps, each useful alone. (1) The core gets floating windows, full screen, put away, and positions in whole numbers of 1/256 pixel, with proofs from the first function. (2) A trial that is thrown away starts on a virtual graphics card and shows our bar and dock. It says what the real one needs. (3) The window manager answers the messages our shell already uses and reads the same configuration file, so that the shell, Settings and the tests stay as they are. (4) It passes every test that niri passes, side by side. (5) It replaces niri in the image. The switcher, the list of shortcuts, sign-out and messages are drawn by the shell.
- **State:** Partial. Since 2026-12-28 the image starts our own window manager, and every test of the image passes on it: sign-in with a new password, lock, start of apps, update, rollback and a changed `/usr` (CI run 52210025163, core `4e457a9e0`). It reads the same configuration file and answers the same messages as niri, and it adds what niri does not do: put away and back, with the Dock as the way back. It has floating windows and dialogs, full screen, an overview, more than one screen with every turn and scale, a night light, pictures of the screen, touchpad gestures, a touch screen (tested with a virtual one only) and the pointer of the chosen theme. Thirty-one test files run with real input events on a virtual screen, and the logic (`makiniri-desk`, `makiniri-ipc`) has every line and region tested. A real call from Chrome showed the screen on 0.0.1-dev.142 (F267), and since 2026-12-29 what lies behind a bar, the Dock, a menu or a window is soft where its program asks for it (`linux/tests/blur_test.py`, seen with the shell on the virtual screen; not measured on a real card). Missing: input methods, programs for X11 (left out by the owner) and a second graphics card. The screen tests run 98.56 % of the 4,808 lines of `linux/` in our virtual machine, and CI holds 97.5. Glass comes back to a window only when it has arrived from the corners. Memory is not proven: on a virtual screen with drawing in software it uses 180 MB in total and 90 MB written by itself, of which the heap is 54.7 MB, and 0.22 MB of that is ours. On a real AMD card a bare program with one context and one shader writes 16 to 17 MB and holds 68 to 71 MB, so about 8 and 9 to 12 MB are left of the limits (the A9 session, 2026-12-28); the window manager itself was not measured there (F200).
- **Files:** `crates/` in beonux-makiniri; `docs/benchmarks/niri-26.04.json` here for the comparison.
- **Interface:** the messages on `NIRI_SOCKET`, the configuration file, and the Wayland protocols that the shell uses. Step 3 begins with their list.
- **Test first:** For each rule of the core, a test that fails without it: a window that is put away is on no desktop, its dialogs go and return with it, and it returns to the desktop in use.
- **Done when:** The sign-in test passes with it; memory at the launch is at most 80 MB in total with Arch's Mesa and 25 MB written by itself (the owner, 2026-12-27, through the A9 session: "Ok launch with 80 MB limit and the standard driver"); 50 MB in total stays the goal after it, with D74; no time is above niri's in `docs/BENCHMARKS.md`; every function has a test and a benchmark; each decision of the core is proven or named as not proven.
- **Gate:** the checks of beonux-makiniri; the sign-in image test and `scripts/measure-niri.py` here.
- **Breaking:** none: same configuration file.
- **Rollback:** install the distribution's niri.
- **Effort:** L · **Depends on:** D70, D72, D73, D74 · **Owner:** Sebastien Rousseau

#### P1.36. Rings, Pills and Clusters

- **Problem:** Red, yellow and green buttons take space, say nothing about the work in a window, and leave a person to guess whether an agent works, waits for them or has failed.
- **Change:** D77, in three parts. (1) A ring around each window: a hairline at rest, a light that travels while a program works, amber corners when it waits for a person, a double red line for an error, which stays until the person acknowledges it. Each has a form of its own, so that nobody needs to tell colours apart. (2) A pill with two to four actions, at least 32 pixels high, shown on focus, near the top edge, or while Super is held. An agent offers Approve, Diff, Yield to Background and Terminate; a window to read or watch offers Pin to Strip, Pop Out and Dismiss; an editor offers Spawn Agent, Split Column and Archive Context. An action that does not work yet is not shown. (3) A window opened by the program of another one joins its cluster and stands beside it. A header offers Park, Promote, and Commit & Dismiss for all of them.
- **State:** Partial. All three parts exist, and the pill was seen in a real image (CI run 52205595880). The rings show each status with a form of its own. The pill comes when Super is held for 233 ms, when the pointer rests for 144 ms at the top edge, when a finger rests there for 377 ms, and while a window waits for a person. Its keys are Super, Alt and a letter, because a slow Super and A could approve by mistake. Pin to Strip, Pop Out and Put Back, Spawn Agent, moving with Super and the mouse, and a flick off the strip work. The header of a cluster is the second row of the pill, so no bar takes space while nobody needs it. Only a person approves: another program that sends Approve or Commit is refused, and a click on the pill or its keys pass, with a test (F199). Missing: a program that reports its status by itself, a choice of the program that Spawn Agent starts (D79), and a trial with a real touch screen.
- **Files:** `crates/makiniri-desk` and `linux/` in beonux-makiniri; `quickshell/` in beonux-shell for the pill and the header, which have text.
- **Interface:** each window in the answer to `Windows` has a member `beonux` with `status`, `role`, `cluster` and `actions`. Programs send `SetStatus`; the shell sends `WindowAction`, `ClusterAction` and `AcknowledgeStatus`; `WindowActionChosen` tells the program. Any program of the same person can send these, except Approve and Commit, which need a key or a click by a person.
- **Test first:** `linux/tests/ring_test.py` in beonux-makiniri, on a virtual screen; for the approval, a test in which another program sends it and is refused.
- **Done when:** Every action works by mouse, keys and gesture, and with touch; each ring keeps a contrast of 3 to 1 on any wallpaper, in light and dark; a moving ring uses less than a tenth of one processor.
- **Gate:** the checks of beonux-makiniri and beonux-shell.
- **Breaking:** the window buttons go.
- **Rollback:** the buttons of System Settings, which stay until this is done.
- **Effort:** L · **Depends on:** D77, P1.35 · **Owner:** Sebastien Rousseau

#### P1.37. Preview, Video Player and Audio Player

- **Problem:** The image has no app of ours for pictures, videos or music. F400.
- **Change:** D97 to D99. beonux-common has two crates. The first holds logic without a window: which file comes next, what a file says about itself, and settings. The second holds the shared GTK 4 parts, taken from beonux-settings, which then uses them too and must look the same. Preview shows pictures and PDFs, with a button for their information; the place of a photo is text, never a map or a request. Video and Music play through GStreamer. The apps talk to the desktop only through portals and MPRIS, so that they work on other distributions. What decodes a file runs apart from the window.
- **State:** Partial. Preview opens photos of phones (HEIC) and PDF files, says what they are and prints them, on image 199; the window and the locked process that reads the file take 65 MB there. A file from a stranger is read by a process that can reach nothing else. The whole test set, pages of three sizes, a turned page, a locked file and 1,000 pages, is shown right in image 206. Papers stays all the same, as it fills in forms and Preview does not. Video Player plays, keeps the computer awake and takes the shape of the film, and image 204 proves it with an MP4 and a WebM film; on image 206 the WebM stayed black once (F384). Audio Player has been a program since image 206: it opens songs, and the A9 session heard it play in a virtual machine; its image test runs first on 207. Media keys and playlists are missing. Installed, Preview has 1.4 MB and Papers 20.0. beonux-common holds the lock, the colours, the buttons and the French words for all three. The packages are approved by name (D139, D149, D162).
- **Files:** beonux-common, beonux-preview, beonux-video, beonux-music; `packages/` here.
- **Interface:** each app opens the files given on its command line; MPRIS for what plays.
- **Test first:** a picture, a PDF, a video and a song opened from Files start no app of ours today.
- **Done when:** each app opens its files from Files in the image; memory and start are measured against a written limit; every decision has a test, a benchmark and a proof; Papers leaves when Preview shows every PDF of the test set.
- **Gate:** the checks of each repository; the sign-in image test here.
- **Breaking:** Preview replaces Papers.
- **Rollback:** install Papers.
- **Effort:** L · **Depends on:** D45, D97, D98, D99 · **Owner:** Sebastien Rousseau

#### P1.38. Drivers for Every Computer We Name

- **Problem:** F220, F221, F222: parts of Macs and laptops cannot work, and nothing would notice if a driver went missing.
- **Change:** the drivers of every keyboard join the start system, so that a person can type the passphrase; `intel_iommu=on` and sleep one part after the other, as the T2 driver asks; `sof-firmware`; `wireless-regdb`. The package `beonux-t2bce` is not needed (F220). The Wi-Fi files of Macs belong to Apple and are not shipped, so a small tool copies them from the person's own macOS.
- **State:** Partial. All of it is written except the sound profiles of T2 Macs. `scripts/mac-wifi.sh` runs in macOS and puts Apple's Wi-Fi and Bluetooth files on the key, under the names that the two drivers ask for; `beonux-mac-files.service` takes them in once, and the installer copies the start partition with them ([guide](MAC.md)). Tried on 2026-12-29 with the files of a Mac with an Apple processor and in tests, not on a Mac with a T2 chip. About the sound: `alsa-ucm-conf` 1.2.16 has none, so their speakers may sound wrong. `scripts/vm_drivers.py` looks for the drivers in the sign-in image test, `scripts/check-start-drivers.py` for the keyboards in the start file of every image. No image has it yet.
- **Files:** `mkosi.conf`, `mkosi.profiles/x86-64-v3/mkosi.conf`, `scripts/vm_drivers.py`, `scripts/check-start-drivers.py`, `mkosi.extra/usr/lib/udev/rules.d/63-beonux-t2-mac.rules`.
- **Interface:** none.
- **Test first:** `check-start-drivers.py` fails on the start file of 0.0.1-dev.117.
- **Done when:** the check finds every part in the image, and P1.39 has seen them work.
- **Gate:** the sign-in image test.
- **Breaking:** none.
- **Rollback:** leave the package out; the website then names the computer as not supported.
- **Effort:** M · **Depends on:** D60, D102, D103 · **Owner:** Sebastien Rousseau

#### P1.39. Proof on Real Computers

- **Problem:** Everything so far ran in virtual machines. The website may state only what was seen.
- **Change:** at least four computers: a PC with Intel, a PC with AMD, a Mac with Intel without a T2 chip, and one with it. Each runs these tests, and each test has one line in a report:
  1. start from USB, install to the computer's own disk, start from that disk;
  2. keyboard, trackpad and the keys for brightness and sound;
  3. Wi-Fi and Bluetooth;
  4. sound, microphone and camera;
  5. sleep, and waking with the lid and with a key;
  6. one printed page;
  7. going back by itself after three failed starts, and choosing the older version in the start menu;
  8. starting from an encrypted disk, with the passphrase and with the recovery key (P0.6);
  9. a screen reader on the desktop;
  10. what a fresh system sends over the network, for one hour, by address;
  11. the least memory: starting with 2, 4 and 8 GB, with the browser open. In a virtual machine, 0.0.1-dev.114
      with 2 GB used 934 MB with Files, Document Viewer and a terminal open,
      without swap (2026-12-28); a browser was not tried;
  12. Secure Boot: signed files, or the exact words that tell people to turn it off (P0.7);
  13. an app from Bazaar, such as LibreOffice or Firefox, installed and opened without a command (F226).
- **State:** Next. Tests 7, 8, 10 and 11 can first pass in a virtual machine; that does not replace the computers.
- **Files:** `docs/HARDWARE.md`, `scripts/`.
- **Interface:** a report that people can read, one row for each computer and test.
- **Test first:** the report is empty today.
- **Done when:** every test has a result on every one of the four computers, also when the result is that it does not work.
- **Gate:** the release preflight reads the report. The website's session marks a statement as proven only with a line of it.
- **Breaking:** none.
- **Rollback:** a computer without a passing test is not named as supported.
- **Effort:** L · **Depends on:** P0.6, P1.38, D102 · **Owner:** Sebastien Rousseau

#### P1.40. Ten Everyday Problems

- **Problem:** The owner made these ten the minimum product (D110). Three are answered and wait for proof; the others lack a part.
- **Change:** what the table calls missing.

| Problem | There Today | Missing | Done When, on the Image |
| --- | --- | --- | --- |
| 1. Too many windows | a row that scrolls, an overview, groups | nothing known | a window on a second screen returns to it after the cable was out |
| 2. Files tied to an account | no account online, ordinary folders | nothing known | a new account signs in and saves a file without a network |
| 3. Ads and tracking | none in the desktop; names go to the router only | the record of the first hour, repeated | one hour of traffic holds only addresses that the privacy page names |
| 4. An assistant nobody asked for | off until asked, on this computer, files only with permission | a run with a real model on the private socket | before the first yes no model runs; after it, an answer comes with the network off |
| 5. Updates at a bad time | nothing installs by itself; a notice when one is ready; Keep it and Go back in System Settings | the four seen on an image: install (without a terminal since beonux-shell 13397a244), restart, Keep it, Go back | the three are done with the mouse alone, and files in the home folder are unchanged |
| 6. Constant alerts | Do Not Disturb, rules for each app | the menu of an alert silences its app ("Mute popups for"), to be seen on an image. Since 28 December the sign-in test fails when a new system shows any alert | one click on an alert silences its app; a new system shows no alert in its first ten minutes that needs nothing from the person |
| 7. Settings nobody finds | one app, its search, and its settings in the launcher, in English and in French | French seen on an image; its wording confirmed by the owner (the A9 session read all of it and changed 60 texts); more languages | a French word finds its setting, in the app and in the launcher |
| 8. A slow computer | 881 to 941 MB without a program open | start, battery and sleep on a laptop; less memory (P1.26) | numbers of one real laptop, against written limits |
| 9. Files nobody finds | the launcher finds them once "Read your files" is on | seen on an image: an empty search offers "Find my files too" since beonux-shell 1eadfda9b | the first search offers the switch, and the next one finds the file |
| 10. Phones and other devices | a screen or one window can be shared, chosen in the launcher | a real call in Chrome; a link to phones; Steam from Bazaar | a call shows a screen; a photo comes from a phone; a game starts |

- **State:** Next. The notice of updates is written. Screen sharing has passed the trial with `xdg-desktop-portal-wlr` (D31) as far as a virtual machine can show, and waits for a real call. A link to phones waits for the owner's choice.
- **Files:** beonux-shell, beonux-settings, beonux-upgrade, `scripts/vm_*.py`.
- **Interface:** Updates in System Settings: Try it once, Keep it, Go back.
- **Test first:** each line of the table fails on 0.0.1-dev.126 or has no test.
- **Done when:** each of the ten has passed its test on the image, and problems 8 and 10 on a real computer too.
- **Gate:** the sign-in image test; the report of P1.39. The website changes a verdict only after that.
- **Breaking:** none.
- **Rollback:** the website names the part that does not work.
- **Effort:** L · **Depends on:** D79, D107, D108, D110, D111 · **Owner:** Sebastien Rousseau

#### P1.41. Keys, Corners and the X

- **Problem:** The keys followed niri, so Super and C did not copy, and nothing in the system showed why the X in the name of Beonux has four arms (D115, D116).
- **Change:** Super with a letter is for apps. Super and Alt is for windows. Three corners show all windows, the windows of this app, and the desktop; for the desktop the picture of the windows parts in four and leaves along the arms of the X. The shell shows the shortcut that was used, for a second.
- **State:** Partial. Written and tested on a virtual screen: beonux-makiniri 84a1b97ca and ded600ba7, beonux-shell 652a8ef96, beonux-settings 89e7716cb. Missing: a run on an image, the keys on an English, a German and a French keyboard, the corners in the Mac app, and a proof in Lean of the four parts.
- **Files:** `mkosi.extra/usr/share/beonux/niri/config.kdl`, `docs/USER-MANUAL.md`, beonux-makiniri `part.rs`, `spring.rs`, `corners.rs`, beonux-shell `ShortcutOSD.qml`, beonux-settings `corners.rs`.
- **Interface:** `show-desktop`, `show-app-windows`, `gestures { hot-corners { ... } }`, the event `BeonuxShortcutUsed`, the setting `osdShortcutEnabled`.
- **Test first:** `parts_test.py` and the sign test in `hand_test.py` of beonux-makiniri; `expect_desktop` in `scripts/vm_settings.py`.
- **Done when:** the image test passes, and a person copies, moves a window and opens each corner on a real computer.
- **Gate:** the sign-in image test; the test that every shortcut has a name; the test that the manual lists them all.
- **Breaking:** the keys of the development builds before it.
- **Rollback:** the key table of 0.0.1-dev.154.
- **Effort:** M · **Depends on:** D57, D115, D116 · **Owner:** Sebastien Rousseau

#### P1.42. Touch Everywhere

- **Problem:** Many controls were made for a mouse: too small for a finger, or reached only by a right click or a key (F280 to F282).
- **Change:** Controls of 44 by 44 pixels, a long press where a right click works, and a keyboard on the screen in the person's own layout that opens in a field and nowhere else.
- **State:** Partial. Written and tried with touches on a virtual screen: menus, launcher, clock, System Settings, GTK apps, lock and sign-in screen. Measured on 2026-12-29: every part of the launcher, control centre, notifications, clipboard, clock, power menu, processes and notes is at least 44 by 44, the Dock too. Missing: the bar (34 high), the workspace dots and the window's pill, which wait for the study (D89), and a real touch screen.
- **Files:** beonux-shell, beonux-settings `style.css`, beonux-makiniri `linux/src/{touch,typing,asks}.rs`, `mkosi.extra/usr/share/beonux/theme/gtk-4.0/gtk.css`.
- **Interface:** none new.
- **Test first:** `touch_test.py`, `fingers_test.py` and `typing_test.py` of beonux-makiniri; `touch-room.test.mjs` of beonux-shell.
- **Done when:** a person does the ten problems of P1.40 with fingers alone on a real touch screen.
- **Gate:** those tests, and the report of P1.39.
- **Breaking:** none.
- **Rollback:** each control by itself.
- **Effort:** M · **Depends on:** D89, D121 · **Owner:** Sebastien Rousseau

#### P1.43. beonux-qr

- **Problem:** The shell draws QR codes with two Go modules of others, while the owner has a QR library in Rust. Its repository stood outside the family.
- **Change:** The library lives in beonux/beonux-qr and meets the standards (D119). When its 0.0.9 is ready, the shell calls it, with the text on standard input, in place of `yeqown/go-qrcode/v2` and its writer.
- **State:** Partial. The repository exists since 2026-12-28, and Anneal proves one function of it. Before a release crates.io has to trust the new repository, which is a step of the owner.
- **Files:** beonux-qr; beonux-shell `core/internal/qrcode`.
- **Interface:** a program that reads the text and writes a picture.
- **Test first:** the codes of both are read by the same reader and give the same text.
- **Done when:** it meets the standards, and the shell draws its codes with it.
- **Gate:** the checks of both repositories.
- **Breaking:** none.
- **Rollback:** the Go modules.
- **Effort:** M · **Depends on:** D119, D120, P1.31 · **Owner:** Sebastien Rousseau

#### P1.44. Ready for Quantum Computers

- **Problem:** What is recorded today can be read when a large quantum computer exists, if its keys were agreed on without ML-KEM. The owner wants this covered in the whole system, with kyberlib deep in it. Only SSH is named in our settings and tested nowhere.
- **Inventory, 2026-12-29, from the versions in image 177:**
  - SSH, OpenSSH 10.6: prefers `mlkem768x25519-sha256`. Set by us; an older server falls back.
  - The web through OpenSSL 4.1.1: offers X25519MLKEM768. Measured from the Mac with the same version: beonux.com, dl.flathub.org and the servers that GitHub sends downloads from agree to it; github.com and api.open-meteo.com refuse it.
  - The shell's own requests, Go 1.27: Go offers the same exchange. Not measured.
  - GnuTLS (Flatpak and GTK apps), ntpd-rs, CUPS: not looked at yet.
  - Updates: an OpenPGP signature, and since 2026-12-29 one with ML-DSA-65 next to it. A forged update needs a quantum computer that exists; nothing recorded today helps it.
  - Secure Boot and the TPM: RSA and P-256 are what the computers accept. Not possible for us.
  - The disk: LUKS2 with a symmetric key. The size of the key is to be read on an image.
  - Wi-Fi, Bluetooth and WireGuard: their standards have no quantum-safe exchange. A shared key can protect a WireGuard line.
  - Names (DNS): not encrypted at all, so there is nothing to make safe.
- **What kyberlib is, read on 2026-12-29:** 0.0.27, ML-KEM by FIPS 203, 240 of 240 vectors of NIST. Its README says that the outside audit is not started, keeps its hybrid part unpublished until then, and its C library has one function. It makes no signatures. None of our Rust programs exchanges keys today, so there is no place yet where it would do work.
- **Change:** first the tests in the image, with kyberlib 0.0.27 as a judge that only the tests use; then the second signature of updates and its check in the updater; kyberlib in our own programs after its audit (D136).
- **State:** Partial. Written on 2026-12-29: the sign-in test of the image talks to an SSH and a TLS server on the same computer and fails unless OpenSSL, curl and SSH agree on ML-KEM with X25519; kyberlib and the image's OpenSSL have to find the same secret both ways; the install test wants a key of 512 bits for the disk (AES-256 in XTS). The commands ran for real in the build machine with OpenSSL 4.0.3 and noticed servers without ML-KEM. In an image they run for the first time with the next one. The second signature, written on 2026-12-29: ML-DSA-65 with the OpenSSL of the image, on the same list of files as the OpenPGP one. The updater checks it before anything is installed, then compares the start file on the disk with the list; the start file names the hash of the whole system. `is_signed_image` of beonux-decisions, proved in Lean and checked by Anneal, decides. The release scripts sign and refuse a key that the images do not hold. The update test of the image wants an update refused that only a stranger signed the second time; it runs for the first time with the next image. A build without the key, as on GitHub, checks one signature. Open: the owner makes the key with `scripts/make-update-key.sh` (D143), and GnuTLS, ntpd-rs, CUPS and the requests of the shell.
- **Files:** `docs/`, `scripts/test-vm.py`, `scripts/vm_second.py`, `scripts/sign-release.sh`, `scripts/make-update-key.sh`, the updater in beonux-upgrade.
- **Interface:** none for a person. The page Privacy and security can say what is protected.
- **Test first:** in the image, SSH and OpenSSL talk to a server on the same computer, and the test fails unless both agree to ML-KEM with X25519. An update with a wrong second signature is refused.
- **Done when:** every line of the inventory says protected, not yet possible or not needed, each with a test or a source.
- **Gate:** the tests of the image.
- **Breaking:** none before the first signed release. After it, a second signature needs its key in the image first.
- **Rollback:** the settings of today.
- **Effort:** L · **Depends on:** D136, P0.7 · **Owner:** Sebastien Rousseau

#### P1.45. One Rule for Names

- **For the person:** nothing changes on the screen. Whoever reads the code or a failed test understands it without opening it.
- **Problem:** F336.
- **Change:** a function says what it does, and a test is a statement that is true or false, unique in its repository. Names that somebody else calls stay: D-Bus, JSON, the plugins of the shell, keys of settings files. In beonux-shell the old and the new names are kept in `docs/renamed.tsv`, so that a script translates a patch from Dux Shell before it is merged.
- **State:** Partial. The rule is section 18 of the standards 0.0.31. All our repositories follow it on `night/v0.0.1`, and their gates run the checker: 14 for the system and 5 for the websites. In beonux-shell the Go part is done (1,790 names, 1,537 tests before and after); the QML part, the scripts and the tests followed (530 more faults, 2,493 tests before and after); all 389 commands of `dms ipc` are the same, and a test holds that. `scripts/translate-upstream.py` gives a patch from Dux Shell our names; of ten commits tried, one went from three refused parts to none and one from seven to three. Left: 102 false reports of the checker in the shell, 97 for the prefix `test_` that Qt demands and 5 for handlers named by their property; the repair belongs into the standards, and until then the shell's gate does not run the checker.
- **Files:** every repository; `scripts/check_names.py` from the standards.
- **Interface:** none.
- **Test first:** the checker fails in every repository of the count today.
- **States tested:** again: a second run changes nothing. The others do not apply, as no behaviour changes.
- **Done when:** the checker is green in the CI of every repository, and each has as many tests as before.
- **Gate:** the checker in the single gate of each repository.
- **Breaking:** plugins of Dux Shell that call inner functions of the shell.
- **Rollback:** revert the commit that renames; each is its own.
- **Effort:** L · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P1.46. About, Licences and Source

- **For the person:** in System Settings, About names every program in Beonux, who made it and under which licence, and opens the full text without the internet.
- **Problem:** F347, F348, F349, F372.
- **Change:** the image carries one list of all its parts and one text for each licence; the build stops when a text is missing. `scripts/collect-sources.py` gathers the source of the exact versions. Terms and the Privacy Policy join the page once the owner has approved them.
- **State:** Partial. The list has 882 parts, and none lacks its text (image 194). Left: the source of 13 parts that no server gave, the owner's yes to the two texts, and the upload beside a release.
- **Files:** `scripts/licences.py`, `scripts/collect-sources.py`, beonux-settings `about`.
- **Interface:** `/usr/share/beonux/attributions.tsv`, `/usr/share/beonux/about/<name>.<language>.txt`.
- **Test first:** the build with a part whose licence text is missing stops.
- **States tested:** fresh: yes, on image 194. Offline: the texts are in the image. The others do not apply.
- **Done when:** a person finds each part in About, and the release page has one file with the source of each part that asks for it.
- **Gate:** the licence check in the image build.
- **Breaking:** none.
- **Rollback:** remove the page; the texts stay in the image.
- **Effort:** M · **Depends on:** P0.2 · **Owner:** Sebastien Rousseau

#### P1.47. Under 1 GB, and a Window in 0.1 s

- **For the person:** the computer has its memory for the person's own work, and an app is there as soon as it is clicked.
- **Problem:** F132, F141, F360, F361, F362, F371. Also F378. Also F382.
- **Change:** in this order: measure on a computer with 16 GB; the kernel setting that keeps memory free; the settings portal of GNOME; the shell's own 260 MB; `ananicy-cpp`. For speed: split the time of a start into its parts, then the way GTK draws (a waiting terminal is out: 150 MB on the GEEKOM A9, D165), chosen by measurement.
- **State:** Partial. 845 MB after sign-in on images 204 and 206 (853 on 203, 856 on 202, 861 on 200, 875 on 199) in a virtual computer with 4 GB. The portal of GNOME and the programs of F371 are gone. Five settings for the shell's memory were measured on image 200, three rounds each: only `QT_QPA_PLATFORMTHEME=xdgdesktopportal` saves something clear, about 5 MB, and it is not in the image, because the light look, windows for files and menus of the tray were not checked with it. Two pools of memory, one pool for jemalloc and the interpreter for QML changed nothing beyond chance. The launcher keeps its memory after closing (F382). Our own reserve of memory is gone: 746 MB on image 210 and 777 on 211 (F360). A start was split into its parts there, in ms after the click with the files in memory: Settings has loaded after 36, its toolkit is ready after 151, the window is drawn after 243 and seen after 246. Files: 49, 281, 366 and 384. Drawn by the processor instead of the graphics library, Settings is seen after 165 to 236. So the next cuts are the toolkit's own start and the way it draws, not the loading. Starts on image 203: a terminal 0.16 s, Preview 0.18, Settings 0.26, Files 0.52; from Return in the launcher 0.42, again 0.22. A waiting terminal would take 112 MB, so it is not built in (D165).
- **Files:** `scripts/vm_times.py`, `scripts/vm_memory.py`, `mkosi.extra/usr/lib/sysctl.d/99-beonux-hardening.conf`, beonux-shell.
- **Interface:** none.
- **Test first:** a limit of 0.1 s in `scripts/vm_times.py` fails today.
- **States tested:** fresh: each sign-in test. A real computer, a full memory and a second person: not tested.
- **Done when:** `free` says less than 1 GB on a laptop with 16 GB, and five starts of each of our apps have a median of 0.1 s or less.
- **Gate:** limits in the sign-in test, lowered with each cut.
- **Breaking:** none.
- **Rollback:** each cut is its own commit.
- **Effort:** L · **Depends on:** P1.24, P1.39 · **Owner:** Sebastien Rousseau

#### P1.48. Agents That Ask First

- **For the person:** Claude Code, Codex or another agent can look at the desktop when the person allows it. A Stop button stays in the bar, and a touch of the pointer or a key pauses it.
- **Problem:** F199, F350, F351, F443.
- **Change:** the window manager holds the permission, for one connection and never on disk. beonux-ai speaks MCP over standard input. The shell asks, shows Stop and Resume. Agents never see messages, password windows or the lock screen. Looking comes first; clicking and typing follow with their own question.
- **State:** Partial. Looking is proved on image 203: an agent is refused until the person turns this on, asks, sees the windows without bar and Dock after a yes, waits after a key and ends with Super+Alt+Escape. After a stop no agent may ask for a minute. Clicking and typing is proved on image 204: after a yes the agent opens the search of Files and types, with Stop in the bar. Terminals, System Settings and password windows stay closed to agents, and the lock screen ends the permission: four requests were refused there and the password field stayed empty (A9 session, image 203). Letters come at a pace that apps can follow since image 207: 900 in a row closed Files in 14 of 20 tries before, and in none of 20 after. All of it is off until the person turns it on in System Settings. Not yet: a real agent on the desktop. Since 2026-12-30 the window manager writes down what agents did, without texts, pictures or titles, and System Settings shows the last ten and erases them (beonux-makiniri `140074c`, beonux-settings `5086cfc`); the launcher keeps no question to Beonux AI. A terminal needs a yes of its own since beonux-makiniri `9600e47` (D196): until then it is on no picture and has no title in the list, and the question names the window. Beonux AI opens an installed app when a person asks and presses Return (D219, beonux-ai `2496d10`). The image tests both; no image with them has passed at the time of writing.
- **Files:** beonux-makiniri `linux/src/agent.rs`, `linux/src/named.rs`; beonux-ai `beonux-agent`; beonux-shell `Modules/Agent`; `scripts/vm_agent.py`.
- **Interface:** `agents "ask"` and `pictures-by` in `config.kdl`; `BeonuxAgent` on the socket; nine MCP tools.
- **Test first:** `linux/tests/agent_test.py` and `scripts/vm_agent.py`.
- **States tested:** refused, interrupted, locked and again: tested on a virtual screen. Two people signed in at once: not tested.
- **Done when:** a real agent opens an app, writes a text in it and stops at the first key that the person presses, on an image.
- **Gate:** the image test `screens`.
- **Breaking:** a program that takes pictures by itself needs a line in `pictures-by`.
- **Rollback:** leave out the line `agents`; the switch is off by default.
- **Effort:** L · **Depends on:** P1.35, P1.36 · **Owner:** Sebastien Rousseau

#### P1.49. What a First Day Still Lacks

- **For the person:** a text file opens in a window that anyone can use, and nothing on the screen promises what the computer cannot do.
- **Problem:** F356, F357. Also F376, F414.
- **Change:** before 0.0.1: a window for text files, the Notepad that is there already, and no page for fingerprint, hotspot and calendar events while the program behind it is missing. The general part of the dotfiles will be set up for everybody (D205); the dotfiles session prepares that profile, and it is in no image yet. After 0.0.1, in this order: recording the screen, switches for camera and microphone, a screen reader, input methods.
- **State:** Partial. Ten tools in Rust are in the image, and `grep`, `cat` or `ls` typed in a terminal run the ones in Rust (D202, D206). System Settings has a page Apps with ten programs that install by one press (D203, D204); none has been installed that way yet (F414). A text file opens in a window of the Notepad, and a text that could not be saved says so; the test for it runs first on image 204. Nothing on the screen offers a fingerprint, a hotspot or events of a calendar. The clock, the calculator and the calendar are P1.53, the fingerprint is P1.54. Light and dark can follow the sun, and the night light goes from a little warmer to deep red (D254); an image test asks for the look where it is noon and where it is midnight. After 0.0.1: own times, and several presets.
- **Files:** `mimeapps.list`, beonux-shell, beonux-settings.
- **Interface:** none.
- **Test first:** `scripts/vm_text.py` opens a text file as Files does, changes it and saves it.
- **States tested:** none yet.
- **Done when:** a person who has never used a terminal changes a text file, and no page leads to nothing.
- **Gate:** the image test `signin`.
- **Breaking:** none.
- **Rollback:** the entry in `mimeapps.list`.
- **Effort:** M · **Depends on:** P1.37 · **Owner:** Sebastien Rousseau

#### P1.50. Dux Shell, Both Ways

- **For the person:** a fault that somebody has repaired in Dux Shell is repaired in Beonux as well, and the other way round.
- **Problem:** F209.
- **Change:** a list of every issue and pull request there, with what it means here; one branch for each fix that goes back, with a test that fails without it. The owner writes the text of each pull request, because Dux Shell closes texts that an AI wrote.
- **State:** Partial. The list has 463 rows. Eleven fixes are ready: five signed, six to be signed. None was seen in a running Dux Shell. Four fixes of theirs are left to bring.
- **Files:** beonux-shell `scripts/translate-upstream.py`; the branches `fix/*` of the owner's fork.
- **Interface:** none.
- **Test first:** each branch carries one.
- **States tested:** does not apply.
- **Done when:** the list has no row without an answer.
- **Gate:** the tests of both repositories.
- **Breaking:** none.
- **Rollback:** each fix is its own commit.
- **Effort:** L · **Depends on:** P1.13 · **Owner:** Sebastien Rousseau

#### P1.51. Beonux Beside macOS

- **For the person:** you open an app on your Mac and press one button. Your Mac starts Beonux, and macOS and everything in it is still there.
- **Problem:** F395.
- **Change:** `beonux-mac`: it finds the space, makes the partitions with `diskutil`, fetches Beonux and checks its signatures, copies the Wi-Fi files, prepares the person for the one screen of Apple, and sets the next start. It removes Beonux again. The installer in the image learns to use free space beside macOS.
- **State:** Partial. Moving in and out works on a disk that is only a file, also when it is stopped behind each step. The screens are drawn in two languages and two themes. It fetches Beonux and refuses a file with a wrong signature. It does not yet unpack it, nothing starts yet, and no real Mac was tried (F402 to F404).
- **Files:** the repository beonux-mac; `cli/beonux-install`, `scripts/mac-wifi.sh`.
- **Interface:** an app; no command.
- **Test first:** `PlaceTests`: moved in and out, the letter of the person is still on the disk.
- **States tested:** fresh, again, interrupted, refused for want of space or power. Not tested: a real disk, FileVault, offline, unattended, a Mac with a second Linux.
- **Done when:** the MacBook Air (D150) does it three times in a row, and macOS updates itself afterwards.
- **Gate:** `make check` of beonux-mac on a Mac with an Intel processor.
- **Breaking:** none.
- **Rollback:** the app removes what it made.
- **Effort:** L · **Depends on:** P0.7, P1.38, P1.39 · **Owner:** Sebastien Rousseau

#### P1.52. Beonux on M1 and M2

- **For the person:** the same app and the same button, on a Mac with an M1 or M2 chip. macOS stays.
- **Problem:** F396 to F399.
- **Change:** in this order: our own packages built for ARM; an image for ARM that starts in a virtual machine on a Mac; the start chain of these Macs (`m1n1`, then U-Boot, then systemd-boot); the files of macOS for Wi-Fi; the protection of the speakers; `beonux-mac` learns the second kind of Mac.
- **State:** Partial. Our packages and an image for ARM are being built by `.github/workflows/build-arm.yml` since 2026-12-30. On 2026-12-30 the image reached the sign-in and the desktop in a virtual machine on a Mac, with the kernel of Ubuntu, because the one of Asahi Linux lacks a switch for it (F401). Our own kernel comes next, with that switch and lockdown on (D198). What works in Linux was read on the pages of Asahi Linux on 2026-12-30: graphics, sound, Wi-Fi and sleep on M1 and M2. A screen over USB-C and Touch ID do not work there. Secure Boot does not exist there yet, so the promise of a checked start holds only from our own start files on.
- **Files:** `mkosi.profiles/`, `packages/*/PKGBUILD`, `.github/workflows/build-release.yml`; beonux-mac.
- **Interface:** none.
- **Test first:** the image test for ARM: sign-in in a virtual machine.
- **States tested:** dev.103 kernel 7.3.9-1-3-ARCH and early userspace in a diskless VM on an Apple silicon Mac. The unmodified initramfs reached an explicitly requested shutdown target. The full desktop with this kernel and startup on physical Apple hardware are still outstanding.
- **Done when:** the Mac of D187 passes the tests of P1.39.
- **Gate:** the image tests, once more for ARM.
- **Breaking:** none for Intel and AMD.
- **Rollback:** the image for ARM is left out of the release.
- **Effort:** XL · **Depends on:** P1.51 · **Owner:** Sebastien Rousseau

#### P1.53. Clock, Calculator and Calendar

- **For the person:** you set an alarm, work something out or write down an appointment without installing anything or making an account.
- **Problem:** D220: a first day needs all three, and the image has none.
- **Change:** three apps in Rust with the "b" menu, with the functions that people know from macOS, in our own design and with our own icons (D225). Calculator: basic, scientific and programmer, units, and a list of earlier sums. Clock: world times, alarms, stopwatch, timers. Calendar: day, week, month and year, several calendars with colours, repeated events, `.ics` files; it sends nothing. Each has its place in the top bar too, as Dato does it: a click on the time shows the month, the events of the next seven days and the world times with a slider for another hour; a running timer counts down in the bar; a button opens a small calculator. Each of the three can be left out in System Settings. App and bar use the same Rust core, so both give the same answer. Currencies need the network and wait for a decision of their own. An alarm is a timer of the person's own systemd, so it rings while the app is closed. To be tried first: whether it wakes a sleeping computer. After a restart it stays silent until somebody signs in. Where it cannot ring, the app says so when the alarm is set. Each has a repository of its own, as the players do (D224). The owner named Clock, Calendar and Calculator of cosmic-ext-orbit as a start. They are GPL-3.0, use the toolkit of COSMIC with 683 to 828 packages each, and the alarms of that clock stop with its window. So we learn from what they do and copy no code. The A9 session builds Clock, as it knows the sound; this one Calculator and Calendar, and the bar.
- **State:** Partial. Calculator and Calendar have repositories, windows, French texts and packages, and are in the image recipe since 2026-12-30. The panel under the clock shows the days of Calendar and works out a sum. Lean proves that sums and products are exact, that events which overlap never share a column, and that weeks and months hold their days. Clock has its window after the layout of the owner's phone (D256), and its alarms ring through systemd. All three are in the image and were used there on 2026-12-30. The controls of all apps follow one standard, `docs/CONTROLS.md` of beonux-common (D255). Still open: a place of its own for each in the bar, and the next events and world times under the clock.
- **Files:** three new repositories, beonux-common, beonux-shell, `packages/`.
- **Interface:** three apps and three places in the bar.
- **Test first:** `1/0`, `0.1+0.2` and a sum of 40 digits; an alarm across the change to summer time; a hostile `.ics`.
- **States tested:** a damaged calendar file is kept and a new one begins; the rest of the states is not listed yet.
- **Done when:** an alarm rings on a locked screen after the app was closed, and a calendar from another program opens, is changed, is saved and opens there again.
- **Gate:** the checks of each repository, a fuzz target for `.ics`, and the image test `screens`.
- **Breaking:** none.
- **Rollback:** leave the package out of the image.
- **Effort:** L · **Depends on:** P1.37, P1.32 · **Owner:** Sebastien Rousseau

#### P1.54. Sign In With a Key or a Finger

- **For the person:** you touch your security key and the computer opens. Without the key, your password still does.
- **Problem:** F416, D221, D222.
- **Change:** `pam-u2f` as a way beside the password for the sign-in, the lock screen and the question for the password; System Settings adds and removes a key and tells what happens when it is lost. The first start of a computer still needs the passphrase of its disk. For the fingerprint `fprintd` is in the image, and the page shows only where a switch for tests is set.
- **State:** Partial. Built in all four places: the rule for signing in, the sign-in screen, the lock screen, and a group on the page Passkeys that adds and removes a key. The public halves are in `/etc/beonux/security-keys`. The key is asked for only after a press on its button, so a key that stays plugged in never holds the password back (F441). On image 245, in a virtual computer with a key made in software, a touch signed in four times of four, and the password with the key plugged in three times of three. Three small faults seen there are repaired and wait for the next image (F469). No real key has been used yet. The key does not open the store of saved passwords, and the page says so. `sudo` still asks for the password.
- **Files:** `mkosi.extra/etc/pam.d/greetd`, `packages/dux-greeter/security-key.patch`, beonux-settings `src/core/src/keys.rs`, beonux-shell `assets/pam/u2f`.
- **Interface:** a group in Settings, under Password.
- **Test first:** `scripts/vm_password.py`: with a key made in software, signed in by a touch; without it, by the password; a stranger's key is refused.
- **States tested:** without a key; a key that stays plugged in; a key that is taken out while it waits; a file with a stranger's line, a broken line and too many keys (unit tests). Not tested: a real key.
- **Done when:** the owner's YubiKey signs in and unlocks on the GEEKOM A9 or the MacBook Air, and taking it away locks nobody out.
- **Gate:** the image test `signin`.
- **Breaking:** none.
- **Rollback:** leave the package out of the image.
- **Effort:** M · **Depends on:** P1.39, P2.10 · **Owner:** Sebastien Rousseau

#### P1.55. The Wiser One

- **For the person:** you press the small tree in the bar and read one good sentence. If you like, it also tells you when to rest, and then your screen becomes a quiet morning in the fog.
- **Problem:** D283, D284, D285, D286, D287.
- **Change:** a file with the quotes, the choice for each day, a symbol in the bar, a card and the full screen of a break. The timer waits while the microphone is on, a window fills the screen or others see the screen.
- **State:** Next. The card, the timer and the full screen are built in beonux-shell 6475878, which is in image d8b9e65, and were seen in a virtual computer in both looks and languages. An image has not shown them yet. The owner still reads the French quotes.
- **Files:** beonux-shell `quickshell/Modules/Wiser/`, `quickshell/Services/DailyQuoteService.qml`, `quickshell/Services/BreakReminderService.qml`; `mkosi.extra/usr/share/beonux/dms/settings.json`.
- **Interface:** one symbol in the bar, one switch in its card, and the page Break timer in Settings.
- **Test first:** the quote of a day equals the one on wiserone.com; a round of four ends with the long break; a paused timer keeps its time.
- **States tested:** none on an image yet.
- **Done when:** the card and a whole break were seen on an image, in both languages, light and dark, on one screen and on two.
- **Gate:** the tests of beonux-shell and the image test `screens`.
- **Breaking:** none.
- **Rollback:** take the entry out of the bar.
- **Effort:** M · **Depends on:** none · **Owner:** Sebastien Rousseau

#### P1.56. Audio Player on the Mac

- **For the person:** the player you know from Beonux also opens your music on a Mac.
- **Problem:** D293.
- **Change:** the shared libraries and the player compile for macOS; the two readers of songs become helpers in Apple's App Sandbox; media keys; an app bundle that the owner signs.
- **State:** Next. beonux-common ran on GitHub's macos-15 on 2026-12-31: 42 unit tests and 15 of the handover of sound passed, a locked process among them, and 20 of 21 hostile tries worked when free and failed in the App Sandbox. The 21st was a fault of the test. The two readers and the app have not run on a Mac yet.
- **Files:** beonux-music, beonux-common.
- **Interface:** one app to download; the menus and Command keys of a Mac.
- **Test first:** the hostile songs of the Linux tests reach no file, no network and no new program.
- **States tested:** refused, for the library alone.
- **Done when:** a song plays on a real Mac with Apple chip and macOS 26, and every hostile test passes there (D297).
- **Gate:** a job on GitHub's Macs, and the trial release.
- **Breaking:** none.
- **Rollback:** the release carries only the Linux packages.
- **Effort:** L · **Depends on:** the owner's Developer ID on GitHub (they have the membership) · **Owner:** Sebastien Rousseau

#### P1.57. A Guard for the Tools of Agents

- **For the person:** you give your agent a new tool, and Beonux tells you on one card what it can read and what it can change. Deleting, sending or paying needs your yes each time. Later you can look up what was done.
- **Problem:** D301.
- **Change:** a command in Tunnelward that stands between an agent and one tool without a port; a card and the Stop button of the desktop; a page in System Settings; a lock around each tool; a package with its source.
- **State:** Next. Tunnelward 0.0.38 was tried on 2026-12-31 with our own agent server. The guard itself is not written.
- **Files:** a new command in `sebastienrousseau/tunnelward`; beonux-shell, beonux-makiniri, beonux-settings; `packages/`.
- **Interface:** one word in front of the command of a tool, one card, one page in Settings.
- **Test first:** a tool that changed since the yes, a hidden instruction, a tool that reads the SSH key, a program that answers the card, and a changed line in the log. All five are refused or found.
- **States tested:** none yet.
- **Done when:** the five attacks fail on an image, no port is open, and a person can refuse, pause and stop a real agent that works with two tools.
- **Gate:** the tests of Tunnelward and a test of the image.
- **Breaking:** none.
- **Rollback:** leave the package out. The tools for the screen keep their own questions.
- **Effort:** L · **Depends on:** a release of Tunnelward by the owner, and their sign-in for the real agent · **Owner:** Sebastien Rousseau

#### P1.26. Tune and Measure

- **Problem:** No tuning choice has a measurement.
- **Change:** Try one change at a time: EROFS compression and cluster size; UKI and initrd contents; firmware left out per profile; service start order; `ananicy-cpp` on and off; Rust release profile. Keep a change only when the gain is larger than the measured spread.
- **Files:** `mkosi.conf`, `mkosi.repart/`, workspace `Cargo.toml`, `docs/BENCHMARKS.md`.
- **Interface:**

```text
[profile.release]
lto = "fat"
codegen-units = 1
panic = "abort"
strip = true
```

- **Test first:** `make bench-image` prints the median and spread of 5 boots; no such target exists today.
- **Done when:** Each kept change has before, after and spread in BENCHMARKS.md.
- **Gate:** P1.10.
- **Breaking:** none.
- **Rollback:** revert the single change.
- **Effort:** M · **Depends on:** P1.10, P1.11 · **Owner:** Sebastien Rousseau

#### P2.1. Chunked Updates

- **Problem:** F8.
- **Change:** casync or desync chunk stores.
- **Files:** sysupdate transfers.
- **Interface:** none.
- **Test first:** measure a point-release update today (about 1.6 GB).
- **Done when:** under 300 MB.
- **Gate:** update job.
- **Breaking:** none.
- **Rollback:** full images.
- **Effort:** L · **Depends on:** P0.8 · **Owner:** Sebastien Rousseau

#### P2.2. shim Path

- **Problem:** some firmware cannot enter Setup Mode.
- **Change:** a signed shim.
- **Files:** boot chain.
- **Interface:** none.
- **Test first:** none until such a machine is certified.
- **Done when:** one such machine boots with Secure Boot on.
- **Gate:** hardware rack.
- **Breaking:** none.
- **Rollback:** drop shim.
- **Effort:** L · **Depends on:** P0.7 · **Owner:** Sebastien Rousseau

#### P2.3. systemd-homed Accounts

- **Problem:** homes are not portable.
- **Change:** first run creates homed accounts.
- **Files:** first run.
- **Interface:** account creation.
- **Test first:** none yet.
- **Done when:** a homed account logs in on QEMU.
- **Gate:** QEMU job.
- **Breaking:** account format changes.
- **Rollback:** classic accounts.
- **Effort:** M · **Depends on:** P1.6 · **Owner:** Sebastien Rousseau

#### P2.4. ARM64 Image

- **Problem:** x86 only, and D75 asks for ARM64.
- **Change:** an ARM64 profile. It needs its own package source, start sequence, drivers and test machine; none of the four has been looked at.
- **Files:** `mkosi.profiles/`.
- **Interface:** a fourth image.
- **Test first:** none yet.
- **Done when:** boots on one ARM64 board.
- **Gate:** build job.
- **Breaking:** none.
- **Rollback:** drop the profile.
- **Effort:** L · **Depends on:** P0.3 · **Owner:** Sebastien Rousseau

#### P2.5. HDR

- **Problem:** no HDR output.
- **Change:** enable once niri's colour management lands.
- **Files:** niri config.
- **Interface:** a Settings switch.
- **Test first:** none yet.
- **Done when:** HDR content shows on an HDR display.
- **Gate:** hardware rack.
- **Breaking:** none.
- **Rollback:** switch off.
- **Effort:** M · **Depends on:** upstream niri · **Owner:** Sebastien Rousseau

#### P2.6. Third-Party Replacements by Benchmark

- **Problem:** C and Go tools with Rust alternatives.
- **Change:** Work through the candidate table; prefer removal to replacement.
- **Files:** `mkosi.conf`.
- **Interface:** none.
- **Test first:** Record the old tool's output on the image's real uses.
- **Done when:** Same output, a measured gain or a smaller closure, and the owner's approval by name.
- **Gate:** P1.10.
- **Breaking:** tool names may change.
- **Rollback:** put the old package back.
- **Effort:** M · **Depends on:** P1.10 · **Owner:** Sebastien Rousseau

#### P2.8. Terminal Suggestions

- **Problem:** People new to the shell need help at the prompt, and the assistant is a separate program.
- **Change:** A fish and zsh key that sends the typed line to `beonux-ctl suggest` and inserts the answer. It never adds a line end or a control character, marks destructive commands, and works from a built-in table when no model is installed.
- **Files:** `crates/ctl`, shell configuration.
- **Interface:** `beonux-ctl suggest --line <text>`.
- **Test first:** An answer containing a newline or an escape character must be refused.
- **Done when:** 10,000 fuzzed answers insert only printable text, and nothing runs without Enter.
- **Gate:** fuzz target; unit tests.
- **Breaking:** none.
- **Rollback:** remove the key.
- **Effort:** M · **Depends on:** P0.21, P1.17 · **Owner:** Sebastien Rousseau

#### P2.9. Every Platform of D75

- **Problem:** D75 names Apple computers with Intel processors, Windows, Linux on x86-64 and ARM64, and browsers. Beonux has one kind of image, for x86-64.
- **Change:** One line for each platform, kept true as work goes on:

| Platform | State on 2026-12-27 | What Is Left |
| --- | --- | --- |
| PCs with Intel or AMD, x86-64 | images for x86-64-v3 and znver4; tested in virtual machines | a start on real computers |
| Macs with Intel | in the same image, with the firmware we may ship; Wi-Fi files are not shipped | a start on the MacBook Air 2020 of the owner (MacBookAir9,1) |
| ARM64 | no image; the window manager builds and runs in an ARM64 virtual machine | P2.4, after the launch (D78) |
| PCs that came with Windows | the first line of this table: they start Beonux instead of Windows (D78) | the same start on real computers |
| Browsers | no version. The shared core of our window manager compiles for WebAssembly unchanged (`cargo check --target wasm32-unknown-unknown -p makiniri-desk` in beonux-makiniri); nothing draws there, with WebGPU or without | a version to try on the website (D78): a program that draws the desktop there with the shared core. After the launch (D76) |

- **Files:** `mkosi.profiles/`; `crates/` in beonux-makiniri.
- **Interface:** the same core on every platform; what draws and reads input is separate for each.
- **Test first:** a CI step that compiles the shared core for WebAssembly, which fails as soon as it calls a system.
- **Done when:** each platform has a test that runs in CI or on a named computer.
- **Gate:** the checks of beonux-makiniri; one image test for each kind of processor.
- **Breaking:** none.
- **Rollback:** a platform without a passing test is not announced.
- **Effort:** L · **Depends on:** D75, D76, P2.4 · **Owner:** Sebastien Rousseau

#### P2.10. Passkeys Kept on This Computer

- **Problem:** A website can ask for a passkey. In 0.0.1 a security key or a phone should answer in Chrome (by reading; not tested, so not promised). Beonux itself keeps none.
- **Change:** We write our own store completely, sealed by the TPM, as a program of its own that speaks D-Bus, and our shell draws the window (D125). It is offered to the credentialsd project (Rust, LGPL-3.0-only) only when it is finished and tested; no comment goes there before. `zbus` is the library to look at for D-Bus. Each new package needs the owner's approval by name, with the number of packages it brings.
- **State:** Partial. The program is written, signed and in the image (D152), with its page in System Settings: it shows Linux a security key made in software, and polkit asks for the password. On image 185 (2026-12-29) Chrome made a passkey and signed in with it, in English and French, with a TPM in software, and the signatures were checked outside of it: this meets the condition of D152. On 2026-12-30 it signed in at webauthn.io in Chrome, again with a TPM in software. Not tried: a real security chip. The portal for credentials was merged into xdg-desktop-portal on 2026-11-06 as an experiment and is not in the version of our image. Chrome does not use credentialsd.
- **Files:** beonux-passkey, a repository of its own (D134).
- **Interface:** the portal for credentials; until Chrome uses it, a virtual USB key, which the first version has.
- **Test first:** a test website in a virtual machine with a software TPM.
- **Done when:** a website signs a person in with a passkey of this computer.
- **Gate:** no program of the person opens the TPM or `/dev/uhid`, and a click alone never counts as proof of who it is.
- **Breaking:** none.
- **Rollback:** leave the program out; security keys and phones go on working.
- **Effort:** L · **Depends on:** D117, D118, P1.40 · **Owner:** Sebastien Rousseau

### Release Map

The owner decided on 2026-12-28 that nothing goes out before the image is ready (D84), so 0.0.1 has no date (D137). The targets after 0.0.1 are proposals that move with it. Versions step by 0.0.1.

| Release | Phase | Items | Breaking | Categories Lifted | Target |
| --- | --- | --- | --- | --- | --- |
| 0.0.1, the preview | P0 | P0.24, P1.31, P0.11, P0.6, P0.7, P0.8, P0.9, P0.10, P0.13, P0.15, P0.16, P0.18, P0.19, P0.21, P0.20, P0.22, P1.5, P1.9, P1.14, P1.24, P1.25, P1.32, P1.33, P1.34, P1.35, P1.36, P1.37, P1.38, P1.39, P1.55, P1.56, P1.57, P1.40, P1.41, P1.42, P1.43, P1.44, P1.45, P1.46, P1.47, P1.48, P1.49, P1.50, P1.53, P1.54 | No | Security and Supply Chain; Verification and Reliability | when everything below is ready (D84); no date |
| 0.0.1 done | P0 | P0.1 | No | C2; C8 | done |
| 0.0.2 | P0 | P0.12, P0.23, P1.15, P1.51, P1.52 | No | Verification and Reliability; C6; C8 | 2027-01 |
| 0.0.3 | P0 | P0.3, P1.12, P1.20, P1.21, P1.23 | No | Architecture and Features; C5 | 2027-02 |
| 0.0.4 | P0 | P0.2 | No | Security and Supply Chain; C4 | 2027-03 |
| 0.0.5 | P1 | P1.17, P1.18, P1.19, P1.27, P1.28, P1.2, P1.8 | No | Architecture and Features; Verification and Reliability; C7 | 2027-04 to 2027-05 |
| 0.0.6 | P1 | P1.22 | No | Security and Supply Chain; Product, DX and Observability | 2027-06 |
| 0.0.7 | P1 | P1.10, P1.26, P0.5 | Yes (tools move) | Performance and Resources | 2027-07 to 2027-08 |
| 0.0.8 | P1 | P1.30, P1.1, P1.3, P1.4, P1.6, P1.7, P1.13, P1.16 | No | Product, DX and Observability; C1 | 2027-09 to 2027-10 |
| 0.0.9 | P1 | P1.11 | No | Performance and Resources | 2027-11 to 2027-12 |
| 2028 | P2 | P2.1, P2.2, P2.3, P2.4, P2.5, P2.6, P2.8, P2.9, P2.10 | No | all | 2028 |

**Preview gates (D34, D37).** An image is published only when all six are green, the first five on the exact file being published:

1. Install: the disk has a LUKS2 header, and opens with the passphrase and with the recovery key.
2. Update: A to B, and an update with a wrong signature is refused.
3. Rollback: a broken B returns to A without help, and files in the home folder are unchanged.
4. Sign-in: the first account reaches the desktop, and the lock screen holds.
5. Tamper: a changed byte in `/usr` stops the start or is refused on reading.
6. Core: Anneal verifies the whole `core` crate, with no taint and nothing excluded, at the commit the image was built from.

**If a gate is red,** nothing goes out: source, website and image wait for each other (D84). Do not weaken a gate to meet a date. In a virtual machine gates 1 to 5 have passed, and Anneal has verified the decisions; none has passed on a real computer yet, and no image has been signed with a release key.

**On the launch day,** run the link checks of every repository again. Until then every address under beonux.com answers with the founder's homepage, so a link to a page that does not exist looks fine (the website's session, 2026-12-27).

**This week:** the MacBook Air and the GEEKOM A9 (P1.39), a rehearsal of a release (P0.2), our own kernel for ARM (P1.52), the first small app (P1.53), the legal texts (P1.46).

## 8. Risks and Trade-offs

| Risk or Trade-off | Likelihood | Impact | Mitigation | Trigger to Act |
| --- | --- | --- | --- | --- |
| The preview gates stay open for long, and nothing is released meanwhile (D84) | High | High | the encrypted install and the core first; each week the open gates are named in section 1 | a gate without progress for a week |
| Anneal refuses our code, or a fault in the alpha blocks the preview | Medium | High | one function end to end first; pin one version; simplify the code to what it accepts; if it still refuses, the owner decides again on D37 | a decision cannot be proved within three days of being specified |
| A person loses both passphrase and recovery key | Medium | High | the installer asks for the recovery key back before it finishes; the files cannot be recovered otherwise | a support report |
| A port changes behaviour nobody wrote down | High | Medium | record the old program's output first (P1.17) | a comparison fails |
| The installer port erases the wrong disk | Low | High | install job, mounted-disk refusal, shell version kept until proven | any change to disk selection |
| TPM policy locks people out | Medium | High | recovery key typed back at install; swtpm tests | any PCR change |
| Removing the GNOME portal breaks screen sharing | Medium | Medium | trial before removal (D31) | a failed meeting test |
| Upstream shell fixes become hard to take | High | High | P1.13; no rewrite of the Go core | an upstream release |
| CachyOS packages cannot be frozen | Medium | High | own dated copy, or Arch only | P0.3's first rebuild |
| One maintainer holds every key and review | High | High | written recovery steps; a second key holder | before signed updates (0.0.4) |
| Thirteen repositories cost more than they give | Medium | Medium | P1.20, P1.21; fold a member back if it has one consumer and no release of its own | a second drift finding |

**Trade-offs taken on purpose:** whole images over deltas until P2.1; zero crates, at the price of small in-house parsers that must be fuzzed; hand-written Lean models with differential tests over a full extraction toolchain.

## 9. Not to Build

- **Cut** the bash `beonux-ctl` (P0.20) and every other first-party shell program in the image (P1.17).
- **Cut** the icon generator (P1.12) and the vendored shell (P1.20) in this repository.
- **Cut** Lean and fuzzing templates in repositories that parse nothing (P1.18, P1.19).
- **Not a Rust rewrite of** the shell's Go core, the QML, mkosi scripts, systemd, cryptography or the kernel.
- **Not a new** search engine, JSON library or TLS client: scan on demand, read one small policy format, let systemd-sysupdate download.

**Unchanged and still out of scope:** CPUs below x86-64-v3; host changes with `pacman -Syu`; a bundled browser, office suite or IDE; Xorg, GNOME or KDE sessions; dual boot in the installer; gaming-specific tuning; telemetry beyond opt-in update counts.

## 10. Definition of Done

The plan is complete when:

- every category in both scorecards meets its 10/10 bar on main, or its ceiling in section 5 is still recorded with the reason;
- every gate named in section 7 is a required check;
- the last two releases kept every category without a waiver;
- every claim in README, THREAT_MODEL.md and the manual points at a test, proof or benchmark that exists;
- installation, update and rollback pass on a certified machine as well as in QEMU.

Budgets. "Today" is images 199 and 200 in a virtual computer with 4 processors and 4 GB. P1.10 makes each limit fail the build.

| Metric | Today | Target | Fails the Build At |
| --- | --- | --- | --- |
| Download, x86-64-v3 (`raw.zst`) | 1.7 GB | 1.2 GB or less | 1.75 GB |
| UKI | 181.1 MiB | 150 MiB or less | 210 MiB |
| Packages in the base | 654 | 420 or fewer | 660, then lowered with each cut |
| Kernel, initrd and userspace | 5.7 to 7.0 s, images 199 and 200 | 3.0 s or less | 6.5 s |
| Idle memory after sign-in | 452 MB for programs and the desktop on image 234, 753 with the kernel; each sign-in test keeps a list of what every program takes (PSS) | less than 500 MB, counted as D47 says | 1,000 MB, then lowered with each cut |
| First window of our own apps | Preview 0.18 s, Settings 0.26 s (image 203) | 0.1 s | 0.5 s |
| Processes after sign-in | not measured | 90 or fewer | 120 |
| Listening TCP and UDP sockets | 0; the sign-in test looks (`expect_closed_network`) | 0 | 1 |
| Rollback after a broken update | automatic after three failed starts | automatic | more than 3 boots |
| Shell and Python of beonux-core in the image | 862 lines | 0 | any growth |
| OpenSSF Scorecard | 6.8 | 9, or the recorded ceiling | below the last release |
| Open alerts and issues | 7 Scorecard alerts, 0 issues | 0 | 1 |

## 11. Method and Evidence

- **Version 4 (2026-12-29 and 30):** every finding of version 3 was compared with the code of that day by hand and with `git`, the results of images 194 to 199 were read, and their pictures looked at. The points below describe version 3.
- **Read:** beonux-core at `498263d`: configuration, shipped programs, Rust, Lean, fuzz targets, workflows, scripts, tests and documents. The other 12 repositories: packaging, proofs, fuzzing, duplicated files and settings, from local checkouts; 10 of the 11 member folders checked had uncommitted changes, which were left alone, so some comparisons may include unpublished edits.
- **Image evidence:** manifest, SBOM, partition table and checksums of CI run 51947762946 (`beonux-v3_0.0.1-dev.51`). No image was built or booted for this audit.
- **Package sizes:** dependency closure over that manifest with the Arch `core` and `extra` databases of 2026-12-26. Dependencies of five local packages were entered by hand. Five packages were explained by no root.
- **External projects:** shallow clones of the five repositories in section 7 and of google/anneal, read, not built or run. petitcarnets was not tried on the Linux console.
- **Changed during the audit:** Dependabot alerts, secret scanning and push protection were enabled on beonux-core. `tests/test_check_plan.py` was changed to take its dates and average from the plan; it had fixed ones that any newer plan would fail. `beonux-decisions` was created on the owner's decision (D24). Nothing was merged or released, and no other repository was committed to.
- **Not done:** `lake build` locally (no `lake`; CI's Lean job is green), coverage, mutation testing, `make bench`, sibling test suites, any measurement on hardware, a new design conformance audit, member scores.

| Command | Result | Date |
| --- | --- | --- |
| `bash scripts/check.sh` | pass | 2026-12-26 |
| `python3 -m unittest discover -s tests` | pass, 40 tests | 2026-12-26 |
| `cargo test --all-targets` | pass in a fresh target directory, 12 tests; 2 failed first in a stale one with an old path compiled in | 2026-12-26 |
| `cargo clippy --all-targets -- -D warnings`, rustdoc | pass | 2026-12-26 |
| `cargo fmt --check` | passes with default settings, fails with the developer's own (F95) | 2026-12-26 |
| `cargo audit` | no advisory; the crate has no dependency | 2026-12-26 |
| `reuse lint` | fails (F94) | 2026-12-26 |
| `beonux-search` with a malformed policy | returned a file the policy meant to deny (F66) | 2026-12-26 |
| `beonux-ctl doctor --json` with no `ss` | reported 0 sockets (F65) | 2026-12-26 |
| `gh pr checks 8` | all successful | 2026-12-26 |
| `make anneal` in beonux-decisions at `de3f13a` | crate verified, 1 of 1 bodies, no `sorry`; 2 min 22 s for the whole job ([CI run](https://github.com/beonux/beonux-decisions/actions/runs/51959967160)) | 2026-12-26 |
| the same proof after three deliberate mistakes in the code | refused each time, by Lean on a transcription of the compiler's output | 2026-12-26 |
| Anneal on Apple silicon | refuses to run under Rosetta; use CI | 2026-12-26 |

## 12. Family Members

25 repositories. None but `beonux-qr`, which came with its older releases, has a release. Only the lead is scored here; `beonux-makiniri` has a plan of its own.

| Repository | Role | How beonux-core Uses It | What Is Left | Action |
| --- | --- | --- | --- | --- |
| `beonux-core` | lead: the image | itself | sections 5 and 6 | this plan |
| `beonux-shell` | desktop shell, fork of Dux Shell | package, by commit | no gate for the coverage of QML and Go | P1.1, P1.15, P1.50 |
| `beonux-makiniri` | window manager | package, by commit | memory on a real graphics card; agents that click and type | P1.35, P1.48 |
| `beonux-settings` | System Settings, in Rust | package, by commit | the approved legal texts | P1.34, P1.46 |
| `beonux-ai` | offline assistant, and the door for agents | package, by commit | clicking and typing | P0.21, P1.48 |
| `beonux-common` | code that the apps share | inside the apps | proofs and measured coverage | P1.37 |
| `beonux-preview` | pictures and PDFs | package, by commit | forms in PDFs | P1.37 |
| `beonux-video` | Video Player | package, by commit, since image 200 | a film on a real graphics card | P1.37 |
| `beonux-music` | Audio Player | package, by commit | a real sound card | P1.37 |
| `beonux-i18n` | translations | not used yet | use it in our apps | P1.32 |
| `beonux-icons` | icon themes | inside the shell's package, by commit | the last rules of the guide | P1.3, P1.12, P1.16 |
| `beonux-fonts` | all fonts | package, by commit | the whole family (D65) | P1.21 |
| `beonux-typography` | website of the fonts | none | its pictures on cloudcdn.pro | P1.21 |
| `beonux-wallpapers` | six wallpapers | package, by commit | none known | P1.7 |
| `beonux-decisions` | decisions in Rust, checked by Anneal | beonux-upgrade and the installer, by commit | the decision of search in use | P0.24, P1.31 |
| `beonux-upgrade` | updates, trial, rollback | package, by commit | the place that people download from | P0.8 |
| `beonux-recovery` | recovery tool, bash | package, by commit | a port to Rust | P1.17 |
| `beonux-passkey` | security keys made in software | package, by commit | the portal for credentials | P1.40 |
| `beonux-qr` | QR codes, with releases | not used yet | the shell draws its codes with it | P1.43 |
| `beonux-plymouth` | start screen | package, by commit | the report to upstream, which the owner sends (D156) | P1.7 |
| `beonux-terminal` | our own terminal | package, by commit | a run on a Raspberry Pi; it is only compiled for one | P1.47 |
| `beonux-calculator` | Calculator, in Rust | package, by commit | a day of use by a person | P1.53 |
| `beonux-calendar` | Calendar, in Rust | package, by commit | a day of use by a person | P1.53 |
| `beonux-clock` | alarms, timers, stopwatch and world times, in Rust | package, by commit | a day of use by a person | P1.53 |
| `beonux-mac` | the app that puts Beonux beside macOS | none | unpacking and starting | P1.51 |
| `beonux-wiki` | documentation | none | template proofs | P1.18, P1.19 |
| `beonux-press` | press kit | none | template proofs | P1.18, P1.19 |
| `beonux.github.io` | website | none | download page, once there is a release | P1.33 |
| `.github` | organisation defaults | none | no settings file | P0.19 |

**Order of dependency:** beonux-decisions feeds beonux-upgrade; beonux-common feeds the apps. All packages feed beonux-core; the wiki, press kit and website describe the result. Release in that order.

## 13. Sources

Opened on 2026-12-26:

- Read mkosi manual (`Snapshot=`, `Verity=`), https://man.archlinux.org/man/mkosi.1.en
- Read ClusterFuzzLite on GitHub Actions (storage, pruning, coverage), https://google.github.io/clusterfuzzlite/running-clusterfuzzlite/github-actions/
- Read niri, Important Software (portals, Nautilus), https://niri-wm.github.io/niri/Important-Software.html
- Read KDE Linux, https://linux.kde.org/
- Read niri, Integrating niri, Packaging niri, Security Model and contribution rules, https://github.com/niri-wm/niri
- Read Herizon Linux, https://github.com/jarvist0254/herizon-linux
- Read PureDarwin, https://github.com/PureDarwin/PureDarwin
- Read uutils coreutils, https://github.com/uutils/coreutils
- Read Anneal: README, alpha guide and skill, https://github.com/google/anneal
- Read petitcarnets, https://github.com/sebastienrousseau/petitcarnets
- Verified Arch package databases, https://geo.mirror.pkgbuild.com/

Found by search and not opened, so Unverified:

- Ubuntu's Rust coreutils, https://discourse.ubuntu.com/t/an-update-on-rust-coreutils/80773
- Aeneas, https://github.com/AeneasVerif/aeneas
- Rust-to-Lean experience report, https://arxiv.org/abs/2605.30106

Carried from version 2, not reopened:

- Beonux Design Guidelines 0.0.4, https://cloudcdn.pro/beonux-icons/v1/documents/beonux-design-guidelines-0.0.4.pdf
- Beonux Build Workbook 0.0.2, https://cloudcdn.pro/beonux-icons/v1/documents/beonux-build-workbook-0.0.2.pdf

## 14. Plan History

| Plan Version | Date | Change |
| --- | --- | --- |
| 5 | 2027-01-01 | the work until 5 January in section 7, for every AI; D346 to D350, the Text Editor and the store |
| 4 | 2026-12-30 | every finding checked again; F155 to F598, P0.24, P1.35 to P1.57 and D58 to D345; both scorecards scored twice, morning and day; 25 repositories; measured memory, starts and sizes |
| 3 | 2026-12-26 | lead moves to `beonux/beonux-core`; 16 repositories, 13 of them audited; Rust, Lean, ClusterFuzzLite, image contents, family pins and five outside projects reviewed; F64 to F154, P0.19 to P0.24, P1.17 to P1.34, P2.6 to P2.8, D23 to D57; the owner made D23, D24, D28, D29 and D33 to D37, which put encryption, rollback, the Rust core and Anneal into 0.0.1 |
| 2 | 2026-12-19 | first audit of code across four repositories; F16 to F63, P0.13 to P0.18, P1.12 to P1.16, D12 to D22 |
| 1 | 2026-12-18 | first plan, from designs; no repository |

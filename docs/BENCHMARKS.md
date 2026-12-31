# beonux-core · verification notes

| Scenario | Result | Environment |
| :--- | ---: | :--- |
| USB boot to a usable launcher | Not measured yet (target: 60 seconds) | None yet |

Use `make bench` to measure the developer tools. For startup, record firmware, CPU, image hash and USB model. Time three cold boots from selecting the entry to typing in the launcher. Publish all runs with the median. Keep build times separate from startup and application latency.

Record the commit with `git rev-parse HEAD`, the environment and the complete output. A successful source check cannot establish desktop speed, hardware compatibility or recovery after a power loss.

## Initial v3 image baseline

The GitHub x86-64 runner built `beonux-v3_0.0.1-dev.17` on 20 December 2026. systemd-repart reported a minimum 3.1 GiB EROFS filesystem, 25 MiB verity hash partition and 3.9 GiB disk image. The compressed image occupied 1.2 GiB and the generated UKI occupied 174.2 MiB. These are rounded build-log measurements. The source revision was `7db0143`. [Build log and artefact](https://github.com/beonux/beonux-core/actions/runs/50675353247/job/156368595153).

## The desktop with our own window manager

Measured on 31 December 2026 by the image tests on commit `0b0cc9f` ([CI run 52989156901](https://github.com/beonux/beonux-core/actions/runs/52989156901)), in a virtual machine of GitHub with KVM, 4 processors, 4 GB and no graphics card. Each number is the median of five starts; `budgets.toml` holds the limits, and every image is measured again.

| What | Median | Lowest to highest |
| :--- | ---: | ---: |
| Kernel | 1.23 s | 1.22 to 1.28 s |
| First system, before the disk opens | 1.31 s | 1.29 to 1.32 s |
| Services, until the sign-in screen | 4.15 s | 3.98 to 5.30 s |
| From the password to the desktop | 2.63 s | 2.59 to 3.30 s |
| Launcher: from Return to the window of a terminal, first time | 0.29 s | 0.27 to 0.32 s |
| The same, second time | 0.22 s | 0.19 to 0.24 s |
| System Settings, opened | 0.13 s | 0.13 to 0.14 s |
| Preview, opened | 0.12 s | 0.12 to 0.13 s |
| Memory of the window manager, makiniri (PSS) | 43.2 MB | one start |
| Memory of the shell (PSS) | 265.4 MB | one start |

These numbers cannot be compared with those of niri below: the machine, the graphics card and what is measured differ. What is known of the window manager on a real screen stands in [beonux-makiniri](https://github.com/beonux/beonux-makiniri/blob/main/docs/BENCHMARKS.md).

## Window manager baseline: niri 26.04

Measured on 27 December 2026 on image `0.0.1-dev.82` (CI run 52156502500), in a QEMU virtual machine on a GEEKOM A9 Max, with nothing else running. Every later window manager is compared with these values, on the same machine. All runs are in [`benchmarks/niri-26.04.json`](benchmarks/niri-26.04.json).

| What | Runs | Median | Lowest to highest |
| :--- | ---: | ---: | ---: |
| Super + Tab to the first picture | 12 | 4.6 ms | 2.2 to 8.9 ms |
| Open the overview | 10 | 6.4 ms | 3.4 to 10.8 ms |
| Move the focus | 10 | 6.3 ms | 5.3 to 8.4 ms |
| Resize, 3 windows | 10 | 10.6 ms | 9.1 to 19.1 ms |
| Resize, 10 windows | 10 | 10.1 ms | 8.9 to 12.7 ms |
| Resize, 50 windows | 10 | 11.0 ms | 6.1 to 69.1 ms |
| Open a window | 10 | 25.1 ms | 16.7 to 51.9 ms |
| Start to the first picture | 3 | 88.9 ms | 86.9 to 96.4 ms |
| Memory at rest, everything (RSS) | 3 | 100.1 MB | the same each time |
| Memory at rest, written by niri itself | 3 | 23.8 MB | the same each time |

- `scripts/measure-niri.py` measures all but Super + Tab and the start, which were timed by hand from the kernel's trace. The script was tidied after these runs and has not been compared with them yet.
- "Open a window" includes the start of a small kitty process, and ends when niri lists the window.
- The first resize is the slowest of its series with 3 and with 50 windows. The cause is not known.
- The graphics card is a virtual one, so these times compare one window manager with another. They do not describe a real computer.

niri also kept running, with its windows, after a faulty configuration, a program that was killed with its menu open, and a screen that was removed and added again; one run each. It answered resize commands while a program was frozen, but nobody checked that they reached the frozen window. A reset of the graphics driver and a full memory were not tested.

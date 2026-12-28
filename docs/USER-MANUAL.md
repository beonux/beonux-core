# Beonux Core user manual

## Choose a build

Start with x86-64-v3 on a compatible Intel or AMD PC. Choose znver4 for the AMD Zen 4 and Zen 5 reference tier. An Intel Mac also needs model-specific keyboard, graphics, storage and wireless testing. Apple silicon can emulate an x86 guest for development.

The Core artefact is a system disk image. Written to a USB key, the same image starts a desktop and installs itself on a disk. See [Start from a USB key](LIVE-ISO.md). Confirming installation erases the selected disk.

## Verify a development build

Open the image workflow for the revision you want to test. Download the profile artefact and extract it in an empty directory. Run

```sh
sha256sum -c SHA256SUMS
```

Keep the full disk image and its matching manifest together. The three files with a partition UUID in their names contain the system, its verity hash tree and its verity signature. The full disk ends in `.raw.zst` immediately after the version. The GPT report lists the two system slots and the CycloneDX inventory lists installed packages for this build. A release signature and a trusted public key establish publisher identity independently of archive checksums.

## Start a disposable session

From a Linux checkout, place the extracted files in `mkosi.output/` and run

```sh
make test-vm PROFILE=x86-64-v3
```

Install QEMU with an x86 system emulator, OVMF firmware, Zstandard and Python first. The harness selects the full disk through its manifest. It creates a temporary writable guest disk and firmware state. Work saved in this VM is discarded when the harness exits. Emulation on ARM has different performance from native hardware.

## Sign in for the first time

The computer starts at the login screen with one account, Beonux. Type the password `beonux`. The screen then asks for a new password, twice. The desktop opens once you have chosen one. It needs at least 8 characters, better 12 or more, and must not be a single common word: several words are easier to remember and harder to guess.

Everyone knows the first password, so it works only once and cannot be chosen again. If the two new passwords differ, sign in with `beonux` and try again. The account is the administrator of the computer.

## Keys, corners and the X

Super is the key with a logo beside Alt; on a Mac keyboard it is Command. Super with a letter does in an app what Control does elsewhere: Super and C copies. Super and Alt together are for windows and the desktop. The shortcut you used is shown for a moment at the lower right; System Settings, Keyboard, turns that off and changes the keys.

| Keys | What They Do |
| --- | --- |
| Super + Space | Launcher |
| Super + Enter, or Super + Alt + T | Terminal |
| Super + Tab, or Super + Alt + O | Overview |
| Super + Q | Close the window |
| Super + M, or Super + H | Put the window into the dock |
| Super + Alt + Left | Go to the window on the left |
| Super + Alt + Right | Go to the window on the right |
| Super + Alt + Up | Go to the window above |
| Super + Alt + Down | Go to the window below |
| Control + Super + Alt + Left | Move the window left |
| Control + Super + Alt + Right | Move the window right |
| Control + Super + Alt + Up | Move the window up |
| Control + Super + Alt + Down | Move the window down |
| Super + Alt + Home | Go to the first window |
| Super + Alt + End | Go to the last window |
| Control + Super + Alt + Home | Move the window to the start of the row |
| Control + Super + Alt + End | Move the window to the end of the row |
| Super + Alt + Shift + Left | Go to the screen on the left |
| Super + Alt + Shift + Right | Go to the screen on the right |
| Control + Super + Alt + Shift + Left | Move the window to the screen on the left |
| Control + Super + Alt + Shift + Right | Move the window to the screen on the right |
| Super + Alt + R | Change the width of the window |
| Super + Alt + Shift + R | Go back to the width before |
| Super + Alt + F | Make the window as wide as the screen |
| Control + Super + Alt + F | Widen the window into the free space |
| Super + Alt + - | Make the window narrower |
| Super + Alt + = | Make the window wider |
| Super + Alt + C | Put the window in the middle |
| Super + Alt + [ | Stack the window on the left, or take it out |
| Super + Alt + ] | Stack the window on the right, or take it out |
| Super + Alt + \\ | Show stacked windows as tabs |
| Super + Alt + Enter | Let the window float, or put it back |
| Super + Alt + A | Windows of this app |
| Super + Alt + D | Show the desktop |
| Control + Super + F | Fill the screen with the window |
| Super + Alt + Page Up | Go to the workspace above |
| Super + Alt + Page Down | Go to the workspace below |
| Control + Super + Alt + Page Up | Take the window to the workspace above |
| Control + Super + Alt + Page Down | Take the window to the workspace below |
| Super + Alt + 0 | Go back to the workspace before |
| Super + Alt + 1 to 9 | Go to workspace, by its number |
| Control + Super + Alt + 1 to 9 | Take the window to workspace, by its number |
| Super + Alt + E | Files |
| Super + Alt + V | Clipboard |
| Super + Alt + I | Notifications |
| Super + Alt + Space | Control centre |
| Super + Shift + 4 | Take a picture of a part of the screen |
| Control + Print Screen, or Super + Shift + 3 | Take a picture of the screen |
| Alt + Print Screen, or Super + Shift + 5 | Take a picture of the window |
| Control + Alt + Delete, or Super + Shift + Q | Power menu |
| Super + Escape, or Control + Super + Q | Lock the screen |

Let the pointer rest in a corner of the screen: the lower left one shows all windows, the lower right one the windows of the app in use, and the upper right one the desktop. For the desktop the windows leave along the four arms of the Beonux X, and a small piece stays in each corner. Do it again, press Escape or click such a piece, and they come back. System Settings, Windows, changes each corner.

## Check what started

Run these commands in the guest and save the output with the image checksum.

```sh
beonux-ctl status
findmnt -T /usr -o TARGET,SOURCE,FSTYPE,OPTIONS
lsblk -o NAME,PARTLABEL,PARTTYPE,FSTYPE,MOUNTPOINTS
bootctl list
systemctl status beonux-health.service
ss -tulnp
```

The expected system filesystem is EROFS. The writable root uses Btrfs. Inspect the active device mapping and kernel command line to confirm verity on this boot. Record loopback listeners separately from sockets bound to a network interface. Enabling the optional local AI server can add a loopback listener.

## Evaluate updates

Use a disposable guest with persistent test data for recovery trials. Record the active boot entry, installed image version and a digest of a test file before and after the trial. Preserve the serial log if the system fails to boot. The preview still requires a verified signed payload set, available slots and a successful fallback trial before you can rely on automatic recovery.

## Get help

Include the commit, image ID, CPU model, firmware version, observed behaviour and reproduction steps in an [issue](https://github.com/beonux/beonux-core/issues). Keep credentials and private keys out of logs. Use the [private reporting guidance](https://github.com/beonux/beonux-core/blob/main/SECURITY.md) for a security concern.

# Beonux Core user manual

You do not have Beonux yet? [Start from a USB key](LIVE-ISO.md) takes you from the download to an installed computer.

## Sign in for the first time

On an installed computer, the first thing to type is the passphrase of the disk, which you chose when you installed Beonux. After that comes the login screen.

The computer starts at the login screen with one account, Beonux. Type the password `beonux`. The screen then asks for a new password, twice. The desktop opens once you have chosen one. It needs at least 8 characters, better 12 or more, and must not be a single common word: several words are easier to remember and harder to guess.

Everyone knows the first password, so it works only once and cannot be chosen again. If the two new passwords differ, sign in with `beonux` and try again. The account is the administrator of the computer.

## Keys, corners and the X

Super is the key with a logo beside Alt; on a Mac keyboard it is Command. Super with a letter does in an app what Control does elsewhere: Super and C copies. Q, M and H are for the window itself: they close it or put it into the dock. Super and Alt together are for windows and the desktop. The shortcut you used is shown for a moment at the lower right; System Settings, Keyboard, turns that off and changes the keys.

| Keys | What they do |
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
| Super + Alt + Shift + R | Go back to the width before |
| Super + Alt + F, or Super + Alt + R | Change the width of the window |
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
| Print Screen, or Super + Shift + 4 | Take a picture of a part of the screen |
| Control + Print Screen, or Super + Shift + 3 | Take a picture of the screen |
| Alt + Print Screen, or Super + Shift + 5 | Take a picture of the window |
| Control + Alt + Delete, or Super + Shift + Q | Power menu |
| Super + Escape, or Control + Super + Q | Lock the screen |

With two screens side by side, one row of windows runs through both. A window at the edge continues on the next screen. Go to it with Super + Alt + Right, and it comes whole onto one of the two. To give each screen its own row, open System Settings, Displays, and switch off **One row across both screens**.

Each press of Super + Alt + F gives a window its next width: a quarter of the screen, a half, about six tenths, all of it, and then a quarter again. A new window starts with six tenths.

Let the pointer rest in a corner of the screen: the lower left one shows all windows, the lower right one the windows of the app in use, and the upper right one the desktop. For the desktop the windows leave along the four arms of the Beonux X, and a small piece stays in each corner. Do it again, press Escape or click such a piece, and they come back. System Settings, Windows, changes each corner.

## Let an agent see or use the screen

An agent is a program that works for you, such as Claude Code or Codex. Once you allow it, it can look at your windows, or click and type in them too.

1. Open System Settings, Privacy & security, and switch on **Agents may ask to see and use the screen**. It is off at first.
2. Tell the agent once about `beonux-agent`, the program that shows it the screen:

   ```sh
   claude mcp add --scope user beonux-screen -- beonux-agent
   codex mcp add beonux-screen -- beonux-agent
   ```

3. Ask the agent to look at something. Beonux names the program and asks you each time it starts. If the agent wants to click and type, you can still choose **Only Look**. No answer is a no.

The pictures go to the agent. An agent that works with a service on the internet sends them there. Close what it should not see before you say yes.

While it may look, the bar shows its name and a Stop button. Touch the pointer or a key and it waits until you press Continue. Super + Alt + Escape stops it at any time. It never sees the window that asks for a password.

An agent cannot use a terminal, System Settings or a window that asks for a password. In every other window it can do what you can do: send a message, delete a file, or buy something where you are signed in. Watch it, and do not leave it alone with something that matters. A page or a mail that it reads may try to give it orders.

## Watch a film

Open a film from Files and Video Player starts. Its window takes the shape of the film. The screen stays awake while the film plays, and the bar shows that; after the film it goes dark again as you have set it.

## Use a USB stick

Put the stick in, and Files shows it. Beonux reads and writes sticks with FAT and exFAT, the two that Windows and macOS also read. To format one, open Disks, choose the stick, and then Format Partition in its menu. This erases everything on the stick. Press the eject symbol before you pull it out.

## Update, and go back

Beonux looks for updates by itself. System Settings, General, shows them under **Software update**. You can also type `beonux-update` in a terminal, which opens a small menu:

1. Choose **Look for an update and try it once**. Getting it can take some minutes.
2. Restart. The new version starts.
3. If you like it, open the menu again and choose **Keep the version I am trying**. If you do not, restart: the version from before comes back. That also happens by itself when the new one does not start well.

To go back later, choose **Go back to the version before** and restart. That version stays on the disk until the next update. Your files stay as they are, but an older app may not read a file that its newer version has changed. Keep a backup of what matters.

## If you forgot the passphrase of the disk

Type the recovery key in its place, at the same question. It is the one that you wrote on paper when you installed Beonux. If you have neither, nobody can open the disk: you can only install Beonux again, which erases it.

## When the desktop stops

Your windows and files stay as they are. The desktop starts again by itself. If it stops several times in a row, a window says so and offers to start it again, to go back to the version before, if there is one, or to restart the computer.

## What the launcher keeps

The launcher remembers the last 50 things you typed, also questions to Beonux AI, so that the arrow keys bring them back. They are in your home folder and stay on this computer. System Settings, Launcher, **Search history** switches that off and erases them.

## Get help

Say what you did, what you expected and what happened, in an [issue](https://github.com/beonux/beonux-core/issues). Add what these three commands print: the version of Beonux, the processor and the firmware.

```sh
beonux-ctl status
lscpu | grep 'Model name'
cat /sys/class/dmi/id/bios_version
```

Keep credentials and private keys out of logs. Use the [private reporting guidance](https://github.com/beonux/beonux-core/blob/main/SECURITY.md) for a security concern.

## For testers

You need this part only to test an image before a release.

### Choose a build

Start with x86-64-v3 on a compatible Intel or AMD PC, Zen 4 and Zen 5 among them. A release holds no other image. An Intel Mac also needs model-specific keyboard, graphics, storage and wireless testing. Apple silicon can emulate an x86 guest for development.

The file you download is a picture of a whole disk. Written to a USB key, it starts a desktop, and from there it can install Beonux on the disk of the computer. See [Start from a USB key](LIVE-ISO.md). Confirming installation erases the selected disk.

### Verify a development build

Open the image workflow for the revision you want to test. Download the profile artefact and extract it in an empty directory. Run

```sh
sha256sum -c SHA256SUMS
```

Keep the full disk image and its matching manifest together. The three files with a partition UUID in their names contain the system, its verity hash tree and its verity signature. The full disk ends in `.raw.zst` immediately after the version. The GPT report lists the two system slots and the CycloneDX inventory lists installed packages for this build. A release signature and a trusted public key establish publisher identity independently of archive checksums.

### Start a disposable session

From a Linux checkout, place the extracted files in `mkosi.output/` and run

```sh
make test-vm PROFILE=x86-64-v3
```

Install QEMU with an x86 system emulator, OVMF firmware, Zstandard and Python first. The harness selects the full disk through its manifest. It creates a temporary writable guest disk and firmware state. Work saved in this VM is discarded when the harness exits. Emulation on ARM has different performance from native hardware.

### Check what started

Run these commands in Beonux, in the virtual machine, and save the output with the image checksum.

```sh
beonux-ctl status
findmnt -T /usr -o TARGET,SOURCE,FSTYPE,OPTIONS
lsblk -o NAME,PARTLABEL,PARTTYPE,FSTYPE,MOUNTPOINTS
bootctl list
systemctl status beonux-health.service
ss -tulnp
```

The expected system filesystem is EROFS. The writable root uses Btrfs. Inspect the active device mapping and kernel command line to confirm verity on this boot. The last command should list no listener. The optional local AI answers on a private socket file, which is not on the network.

### Evaluate updates

Use a disposable guest with persistent test data for recovery trials. Record the active boot entry, installed image version and a digest of a test file before and after the trial. Preserve the serial log if the system fails to boot. CI does the same for each image: it installs an update, starts it, and lets a broken one return to the version before. No release has gone through this on a real computer yet, so keep a backup.

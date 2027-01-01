# Try, Install, Update and Go Back

What a person can do with Beonux from the first start, and which test holds it.

## 1. Try It from a USB Key

- The key holds the same image that is installed later. There is no separate live system.
- The disks inside the computer are not touched until somebody starts the installer.
- What is saved on the key is not encrypted. The [USB guide](LIVE-ISO.md) says so.

## 2. Install What You Just Tried (`beonux-install`)

- It copies the system of the key and needs no network. `--dry-run` checks the key, names the disk and changes nothing.
- It refuses a disk that is in use, one that cannot be written to, and one below 30 GB. A disk on a USB cable is never
  taken without a question.
- What was typed before a question came does not answer it. The word `ERASE` stands before the first write.
- The disk is encrypted. A passphrase opens it, and so does a recovery key that is shown once and typed back.

The image test `install` does all of it on an empty disk, then starts the computer from that disk alone.

## 3. Try an Update Once (`beonux-update --try-once`)

- The new version goes beside the running one and gets one start. System Settings, General, Software update, does the same with a button.
- If that start does not end well, the next one brings the version before back, without the desktop.
- `beonux-update --keep` keeps a version that works. `beonux-update --return-previous` goes back by hand, and
  `beonux-recovery rollback` does when the desktop is gone.
- The files in `/home` stay as they are. An app may have changed the form of its own files: that is not undone.

`beonux-upgrade apply` is for people who work in a terminal. It gives a new version three starts. The image tests
`update`, `trial` and `rollback` hold both ways, and `tamper` a system that somebody changed.

## 4. See What Runs

- `beonux-update --about` names the version, the state of `/usr` and the version to go back to.
- After the first sign-in an installed Beonux gets the store's list of apps from Flathub once, about 54 MB. Apart from
  that, the app store asks Flathub only when it is opened. No app is installed at the first sign-in unless the person asked
  for it with `BEONUX_INSTALL_DEFAULT_FLATPAKS=1` or the file `~/.config/beonux/enable-flathub-apps`.
- SSH prefers `mlkem768x25519-sha256` and takes an older method with a computer that does not know it yet.

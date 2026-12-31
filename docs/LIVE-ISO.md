# Start from a USB key

The key holds the normal image of Beonux. There is no separate live system: what you try is what you install.

1. Verify the image as the [user manual](USER-MANUAL.md) says, and unpack it. A key of 16 GB or more has room for it.
2. Write the unpacked image to the key. This erases the key.
3. Start the computer from the key and sign in.
4. Open a terminal and run `sudo beonux-install --dry-run`. It checks the key, names the disk and changes nothing.
5. Press **Install Beonux** in the welcome window, or run `sudo beonux-install`. It asks for the keyboard and a passphrase, shows the disk with its size, its name and what is on it, and waits for `ERASE`. Two disks of the same kind are told apart by their number. A disk on a USB cable is never taken without a question. It then shows a recovery key once. Write it down.

The disk gets the system of the key, checked against its signed hash, and the settings of a new computer. Nothing that you did on the key goes along. The part for your files is always encrypted.

**What you save on the key is not encrypted.** Use the key to try and to install, not to work.

Do not copy a key onto a disk by hand. The computer could not tell the two apart (F239 in the [plan](IMPLEMENTATION-PLAN.md)).

No real computer has been installed this way yet. The [release checks](RELEASE-CHECKS.md) say what must pass first.

# Start from a USB stick

The stick holds the normal image of Beonux. There is no separate live system: what you try is what you install.

You need a computer with UEFI and a processor for `x86-64-v3`. Most from Intel since 2013 (Haswell) and from AMD since 2015 have it, but some cheap ones do not. On Linux, `/lib64/ld-linux-x86-64.so.2 --help` lists `x86-64-v3 (supported)` if yours does. A computer that needs its NVIDIA card cannot use Beonux yet. You also need a USB stick of 16 GB or more. To install, you need a disk of 30 GB or more.

**No real computer has been installed this way yet.** Please use one that you can do without.

## Write the stick

These steps are for Linux. On Windows or a Mac, follow the [guide on beonux.com](https://beonux.com/live-usb/#usb), which also shows [how to check the file](https://beonux.com/release/#verify) there.

1. Get the image `beonux-v0.0.1.raw.xz` from the [releases page](https://github.com/beonux/beonux-core/releases) and check it as [Check who signed it](VERIFYING.md) says. Those commands are for Linux.
2. On Linux, find the name of your USB stick by its size and model:

   ```sh
   lsblk -d -o NAME,SIZE,MODEL,TRAN
   ```

3. Write the image to it, with that name in the place of `sdX`. **This erases everything on the disk or stick that you name, and nothing asks you again.**

   ```sh
   xz -dc beonux-v0.0.1.raw.xz | sudo dd of=/dev/sdX bs=4M iflag=fullblock conv=fsync status=progress
   ```

## Start it from a disc drive

`beonux-v0.0.1.iso.xz` is the same file under another name. Use it when a virtual machine asks for an `.iso`. Unpack it first:

```sh
xz -dk beonux-v0.0.1.iso.xz
```

It needs about 11 GB. Give `beonux-v0.0.1.iso` to the virtual machine as its disc, and choose UEFI as its firmware. Nobody can write to a disc, so what you change is kept in memory and is gone when the computer goes off. The installer works as from a stick.

## Add the Beonux certificate once

Secure Boot lets a computer start only what it knows, and it does not know Beonux yet. You add our certificate to its list once. Secure Boot stays on. Please do not switch it off to get around this part.

Is Secure Boot off already, or does your computer have none? Then leave out this part.

**On a computer with Windows, find your BitLocker recovery key first**, and keep it somewhere else. Windows can ask for it after this change.

1. Put the USB stick in, start the computer and open the settings that many call BIOS. Press the key that the screen names at the start, often F2 or Delete.
2. Open Secure Boot, and there the list with the name **db** or **Authorized Signatures**. Some menus show it only after you choose **Custom**.
3. Choose to add a certificate from a file. On the USB stick, open the folder `beonux-key` and choose `beonux.cer`.
4. Save, and restart.

Add, and never replace: the certificates that are there already start Windows. Does the menu only offer to delete or replace them, or has it no such list? This computer cannot start Beonux 0.0.1 yet. Leave without saving; nothing has changed.

Each maker names this menu in its own way. We tried these steps in a virtual computer and on no real one. A Mac with a T2 chip has another way: see [Beonux on a Mac](MAC.md).

## Try it

1. Start the computer from the USB stick. Most computers show a menu for that when you press F12, F11, F9 or Escape at the start; which one depends on the maker.
2. The login screen shows the time and a field. Type the password `beonux`. The screen then asks for a new password, twice. This one is for the USB stick only.
3. Look around. Your disk stays as it is until you install.

The stick starts in English, with a US keyboard. On another keyboard some letters and signs are elsewhere, also in the new password that you choose. To change both, open System Settings: **Layout** is under Keyboard, and **Language** under General. The language changes when you sign in again. The installer takes the language along and asks for the keyboard.

**What you save on the stick is not encrypted.** Use the stick to try and to install, not to work.

To see whether Beonux can be installed here, open a terminal and run `sudo beonux-install --dry-run`. It checks the stick, asks which disk if there are several, names it and changes nothing.

## Install it

**The whole disk is erased, with every system and every file on it.** Make a backup first. Plug a laptop in, and have paper and a pen ready.

Press **Install Beonux** in the welcome window, or open it from the launcher. In a terminal it is `sudo beonux-install`. It goes through these steps:

1. **Your password.** The one that you chose on the stick.
2. **A check of the stick.** It takes a minute or two.
3. **The disk.** You are asked if there are several, or if the only one is on a USB cable. Each has a number, its size, its name and what is on it. Two disks of the same kind are told apart by their serial number.
4. **The keyboard.** Type its short name, such as `us`, `gb`, `fr` or `de`. It is mostly the code of the country, such as `ch` for Switzerland. Then type some letters. If they came out right, press Return at the next question; if not, type `no` and choose again.
5. **A passphrase, twice.** It opens the disk at every start. It needs at least 8 characters. Letters without accents, digits, spaces and signs all work, but not `^`, `` ` `` or `~`: some keyboards lack them, or need two keys for them.
6. **The last question.** It names the disk again. Nothing is written before you type `ERASE` in capital letters, or `EFFACER` in French. Any other answer stops the installation, and nothing has changed.
7. **The writing.** It takes some minutes and cannot be stopped. Keep the window open, because the recovery key comes at the end.
8. **The recovery key.** Write it on paper exactly as it stands there, with its dashes, then type it to show that you have it. Here capital letters, spaces and dashes do not matter, but when it opens the disk they do. You have five tries. After the fifth, Beonux is installed and your passphrase opens it, but nobody knows whether the recovery key on your paper is right. Installing again gives a new one.

When it says "Beonux is installed", take the USB stick out and start the computer again.

If you close the window too early, the writing goes on, but you never see the recovery key. Leave the computer on for an hour to be sure, then start the installer again: installing again gives a new one.

## The first start from the disk

1. Type the passphrase of the disk. The computer checks it for some seconds. If it was wrong, wait until the field is back before you type again.
2. Sign in with the password `beonux`, and choose a new one again. The one from the stick did not go along.

The disk has the system of the stick, checked against its signed hash, and the settings of a new computer. Your files and settings from the stick stay on the stick. Only the language, the keyboard and, on a Mac, the Wi-Fi files go along. The part for your files is always encrypted.

If you forget the passphrase, type the recovery key in its place, in small letters and with its dashes. If you lose both, nobody can open the disk.

## Do not copy the stick by hand

Two exact copies of a stick share a disk identifier. If both are connected, the firmware and the operating system can choose different copies. Disconnect the extra copy before starting Beonux. The installer refuses to erase a disk with the same identifier as a disk in use. A normal installation gives the new disk its own identifier.

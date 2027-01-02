# Beonux on a Mac with an Intel processor

**Tried on one Mac, and only from the USB stick.** This page is for Macs with an Intel processor and Apple's T2 chip. On 1 January 2027 a trial image started on a MacBook Air of 2020 (MacBookAir9,1), and its Wi-Fi worked. Nobody has installed Beonux on a Mac yet.

An app that puts Beonux beside macOS without a USB stick is in preparation: [Beonux beside macOS](BESIDE-MACOS.md).

## Which Mac do you have?

Hold Option, open the Apple menu and choose **System Information**. Select **Controller** or **iBridge** at the left. If it says "Apple T2 chip", this page is for your Mac. Apple has [a list of these Macs](https://support.apple.com/en-us/103265).

- **An Apple processor (M1 and later):** it cannot start Beonux 0.0.1.
- **An Intel processor without the T2 chip:** this page does not cover it, and nobody has tried Beonux on one.

## Before you begin

- **Keep macOS**, and try Beonux from the USB stick before you install anything. Installing erases the whole disk, with macOS.
- You need a computer with Linux to write the stick. We have not tried to write it on a Mac.
- Keep a USB keyboard and a mouse at hand. Many of these Macs have only USB-C sockets, so you may need an adapter for the stick, and a hub for all of them together.

## If the Mac has no system

Install macOS first, even if you want to use only Beonux later. Two steps need it: the Mac asks for the password of a macOS administrator before it lets a USB stick start ([Apple](https://support.apple.com/en-us/102522)), and the Wi-Fi files come from macOS.

1. Switch the Mac off. Press the power button and hold Option, Command and R at once. It fetches the installer over Wi-Fi ([Apple](https://support.apple.com/en-us/102655)).
2. Choose **Reinstall macOS** and create one account with a password.
3. Go on below. Beonux starts from the stick and leaves macOS on the disk until you choose to install.

## Wi-Fi and Bluetooth

The files that these parts need belong to Apple, so Beonux cannot bring them. A small script copies them from your own macOS to your Beonux USB stick. They go nowhere else.

It knows the Wi-Fi chips 4355, 4364 and 4377 of Broadcom. For Bluetooth it knows only the 4377. On a Mac with one of the other two it copies no Bluetooth files.

1. Write the stick on a computer with Linux, as [Start from a USB stick](LIVE-ISO.md#write-the-stick) says, and plug it into the Mac while macOS runs. If macOS says that it cannot read the disk, choose **Ignore**, never **Initialize**: that can erase the stick.
2. Open [`scripts/mac-wifi.sh`](../scripts/mac-wifi.sh) in a browser on the Mac, and choose **Download raw file**.
3. Open Terminal and run `bash ~/Downloads/mac-wifi.sh`. Do not put `sudo` before it. macOS asks for your password, because the start partition of a stick is hidden and the script has to open it. If macOS asks whether Terminal may use your Downloads folder or files on a removable volume, choose **Allow**.
4. The script says how many files it wrote, and when you can take the stick out. If it stops before that, run it again.

Beonux takes the files in at its next start from the stick, and only once. **Install Beonux** brings them to the disk. If you put newer files on the stick later, start Beonux from that stick and run `sudo /usr/libexec/beonux-mac-files --refresh` in Terminal. Restart after the command confirms that it took in the files. A failed refresh keeps the previous firmware.

Do this before you install Beonux: that erases macOS, and afterwards the files are gone from the Mac. Another Mac works as well, if it has the files for your Wi-Fi chip.

## Let the Mac start from the stick

As it comes, a Mac with a T2 chip refuses Beonux. You allow other systems once:

1. Switch the Mac off. Press the power button and hold Command and R at once.
2. Open **Startup Security Utility** from the Utilities menu. Click **Enter macOS Password**, choose an administrator and type the password.
3. Choose **No Security**, and allow booting from external or removable media.
4. Switch the Mac off and plug the stick in. Press the power button and hold Option at once. Choose the stick: the Mac may call it **EFI Boot**. For a moment you see a few lines of small text. They come from the Mac, not from Beonux.

**Back to macOS:** shut Beonux down, take the stick out and start the Mac. If macOS does not come, start with Option held and choose the disk of the Mac.

**What No Security means:** your Mac no longer checks what starts, and that includes macOS. Somebody with your Mac in hand could start another system on it. For these Macs there is no other way today, because they cannot take the key of Beonux.

**To undo it:** open the same window, choose **Full Security** and disallow external media. macOS starts as before, and Beonux no longer does. The window asks for a macOS administrator, so do not count on it after you have erased macOS.

Then go on with [Try it](LIVE-ISO.md#try-it). The part "Add the Beonux certificate once" is not for a Mac.

## What may not work

- On dev.307 the 2020 MacBook Air showed “None found” for both speakers and microphone in Settings. The [sound checks](#check-the-speakers-and-microphone) below record what the kernel and PipeWire see.
- Touch ID does not work.
- Bluetooth, on a Mac whose chip the script does not know.
- Sleep and the camera still need a test on the Mac.

## Check the speakers and microphone

In a signed-in Beonux session on the Mac, these commands show which sound devices the kernel exposes, which T2 modules are loaded and what PipeWire offers to the desktop.

```sh
cat /proc/asound/pcm
lsmod | grep t2
wpctl status
```

If the kernel lists no sound device, the boot log can show whether the T2 driver loaded.

```sh
journalctl -b -k -g t2bce
```

Record the image version with the output. A complete sound test also needs audible playback and a visible input level when you speak.

# Beonux on a Mac with an Intel processor

**Not tried on a real Mac yet.** This page is for Macs of 2018 to 2020 with Apple's T2 chip, such as the MacBook Air of those years. The first one it will be tried on is a MacBook Air of 2020 (MacBookAir9,1). Macs with an Apple processor (M1 and later) cannot start Beonux.

## Wi-Fi and Bluetooth

The files that these parts need belong to Apple, so Beonux cannot bring them. A small script copies them from your own macOS to your Beonux USB key. They go nowhere else.

1. Write the key as [Start from a USB key](LIVE-ISO.md) says, and plug it into the Mac while macOS runs.
2. Get [`scripts/mac-wifi.sh`](../scripts/mac-wifi.sh) from this repository.
3. Open Terminal and run `bash mac-wifi.sh`. macOS asks for your password, because the start partition of a key is hidden.
4. The script says how many files it wrote. Take the key out.

Beonux takes the files in at its next start from the key. **Install Beonux** brings them to the disk.

Do this before you erase macOS: afterwards the files are gone from the Mac. Another Mac works as well, if it has the files for your Wi-Fi chip.

## Let the Mac start from the key

A Mac with a T2 chip refuses other systems until you allow them. Hold Command and R while it starts, open **Startup Security Utility** from the Utilities menu, and choose **No Security** and **Allow booting from external media**. Then hold Option while it starts, and choose the key.

## What may not work

- Sound: a sound profile for these Macs is missing, so the speakers may sound wrong.
- Touch ID does not work.
- Nobody has tried sleep, the camera or the microphone.

# Computers

On 1 January 2027, Beonux 0.0.1-dev.307 reached the desktop from USB on a 2020 Intel MacBook Air with a T2 chip. The table records the results from that trial. A computer counts as supported once every test here has a result on it. [Intel Mac trial](MAC.md)

## What the image holds

These parts are in the image. Whether they work is for the tests to say.

| Part | In the image | Known gap |
| :--- | :--- | :--- |
| Processor | `x86-64-v3`: Intel from Haswell on, and compatible ones from AMD | Apple silicon and older processors cannot start it |
| Graphics | Drivers and firmware for AMD and Intel | NVIDIA cards are not supported yet: their driver is not in the image |
| Keyboard at the disk passphrase | Drivers for USB, Apple, Logitech wireless and I2C keyboards | |
| Sound | Firmware for Intel (`sof-firmware`), AMD and Cirrus | Playback and microphone capture still need an on-device test on a T2 Mac |
| Wi-Fi and Bluetooth | Firmware for Intel (in the image for `x86-64-v3`), Atheros, Broadcom, MediaTek and Realtek, and the radio rules of each country | No firmware for Marvell. Macs with a Broadcom card need files that belong to Apple. The image does not have them |
| Trackpad of a Mac with a T2 chip | A driver in the kernel | |
| Network cable | Drivers for Realtek and Intel | |
| Camera | A driver for USB cameras, which most laptops have inside | Cameras that are connected another way |
| Disks | NVMe, SATA, USB and Thunderbolt | |
| Printers | On USB and in the network, without a driver of the maker | Printers that need one |
| Finger readers and security keys | Programs for both | Which readers work is not tried |

## Tests

Four computers: a PC with Intel, a PC with AMD, a Mac with Intel without a T2 chip, and one with it. Write `works`, `fails` or what happened, and the version of the image.

| Test | Intel PC | AMD PC | Mac without T2 | Mac with T2 |
| :--- | :--- | :--- | :--- | :--- |
| 1. Start from USB, install, start from the disk | | | | dev.307 started from USB with edited boot options and reached the desktop after sign-in. Installation and disk boot await a trial. |
| 2. Keyboard, trackpad, keys for brightness and sound | | | | |
| 3. Wi-Fi and Bluetooth | | | | Wi-Fi worked with the Apple firmware on the USB stick. Bluetooth awaits a trial. |
| 4. Sound, microphone, camera | | | | On dev.307, Settings showed “None found” for both speakers and microphone. The camera still needs a trial. |
| 5. Sleep, and waking with the lid and a key | | | | |
| 6. One printed page | | | | |
| 7. Going back after three failed starts, and by hand | | | | |
| 8. Passphrase, and recovery key | | | | |
| 9. A screen reader | | | | |
| 10. What a fresh system sends in its first hour | | | | |
| 11. Starting with 2, 4 and 8 GB of memory | | | | |
| 12. Secure Boot | | | | |
| 13. An app from Bazaar | | | | |

| Computer | Model and year | Processor | Date | Image |
| :--- | :--- | :--- | :--- | :--- |
| Intel PC | | | | |
| AMD PC | | | | |
| Mac without T2 | | | | |
| Mac with T2 | MacBookAir9,1 (2020) | Intel | 2027-01-01 | 0.0.1-dev.307 |

The tester also reported that the printer worked and that they could change the wallpaper. The report does not specify a printed test page.

The full wording of each test is item P1.39 of the [plan](IMPLEMENTATION-PLAN.md).

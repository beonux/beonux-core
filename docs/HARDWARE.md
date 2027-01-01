# Computers

**No test on a real computer is recorded yet.** Everything so far ran in virtual machines, and a virtual machine has none of the parts below. A computer counts as supported once every test here has a result on it.

## What the image holds

These parts are in the image. Whether they work is for the tests to say.

| Part | In the image | Known gap |
| :--- | :--- | :--- |
| Processor | `x86-64-v3`: Intel from Haswell on, and compatible ones from AMD | Apple silicon and older processors cannot start it |
| Graphics | Drivers and firmware for AMD and Intel | NVIDIA cards are not supported yet: their driver is not in the image |
| Keyboard at the disk passphrase | Drivers for USB, Apple, Logitech wireless and I2C keyboards | |
| Sound | Firmware for Intel (`sof-firmware`), AMD and Cirrus | Macs with a T2 chip have no sound profile, so their speakers may sound wrong |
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
| 1. Start from USB, install, start from the disk | | | | |
| 2. Keyboard, trackpad, keys for brightness and sound | | | | |
| 3. Wi-Fi and Bluetooth | | | | |
| 4. Sound, microphone, camera | | | | |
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
| Mac with T2 | | | | |

The full wording of each test is item P1.39 of the [plan](IMPLEMENTATION-PLAN.md).

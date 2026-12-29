# How Beonux fits together

The [image recipe](../mkosi.conf) selects an Arch userspace and the CachyOS kernel. Separate [CPU profiles](../mkosi.profiles/) select repositories and hardware packages. The installed system image and the live USB have different package lists.

## Files and startup

[Partition recipes](../mkosi.repart/) describe an EFI system partition, EROFS for /usr, a matching dm-verity hash partition and a writable Btrfs root that includes /home and /var. Verification depends on a trustworthy root hash. The installer encrypts the writable root with LUKS2, under a passphrase and a recovery key. A test installs each image to a disk and opens it with both.

[Image finalisation](../mkosi.postinst) configures the graphical greeter when installed. A text sign-in is available as a fallback. [beonux-makiniri](https://github.com/beonux/beonux-makiniri/tree/feat/v0.0.1) arranges the windows. [Beonux Shell](https://github.com/beonux/beonux-shell/tree/feat/v0.0.1) supplies the bar, dock, launcher and controls. Kitty is the terminal, and Files opens folders.

## Updates

The program [beonux-ctl](../cli/beonux-ctl/src/main.rs) says how the computer stands and leaves updates to beonux-upgrade. The [health service](../mkosi.extra/usr/lib/systemd/system/beonux-health.service) keeps a new system only when its login screen has run for ten seconds and no service has failed. After three failed starts the computer returns to the system before it. See [release checks](RELEASE-CHECKS.md) for what each image is tested for.

The update rules select the usr data, hash and signature partition types. The writable root partition holds persistent state. The disk holds two sets of them. An update writes the set that is not in use, and changes nothing else. It needs two signatures: OpenPGP and ML-DSA-65. Tests on each image update it, return from a version that does not start, and refuse a changed file. No release is published yet.

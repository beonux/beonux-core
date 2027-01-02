# Test an image before a release

You need this page only to test an image that is not released yet. To use Beonux, read the [user manual](USER-MANUAL.md).

## Choose a build

Start with x86-64-v3 on a compatible Intel or AMD PC, Zen 4 and Zen 5 among them. A release holds no other image. An Intel Mac also needs model-specific keyboard, graphics, storage and wireless testing. Apple silicon can emulate an x86 guest for development.

The file you download is a picture of a whole disk. Written to a USB stick, it starts a desktop, and from there it can install Beonux on the disk of the computer. See [Start from a USB stick](LIVE-ISO.md). Confirming installation erases the selected disk.

## Verify a development build

Open the image workflow for the revision you want to test. Download the profile artefact and extract it in an empty directory. Run

```sh
sha256sum -c SHA256SUMS
```

Keep the full disk image and its matching manifest together. The three files with a partition UUID in their names contain the system, its verity hash tree and its verity signature. The full disk ends in `.raw.zst` immediately after the version. The GPT report lists the two system slots and the CycloneDX inventory lists installed packages for this build. A release signature and a trusted public key establish publisher identity independently of archive checksums.

## Check the ARM build

The ARM workflow mounts the finished disk read-only on an ARM Linux runner. It runs the installed control, upgrade, recovery, installer help and Settings commands with the disk’s own libraries. The artifact includes their output in `*.userspace.txt` and its checksum in `SHA256SUMS`. A boot trial on an M1 or M2 Mac also needs the Asahi kernel and the machine’s firmware.

The ARM artifact also contains the CycloneDX package inventory and the package descriptions used to build it. The EFI check reads the kernel’s initial filesystem and confirms that the early Apple storage and keyboard drivers are present as modules or built into the kernel.

The dev.103 Asahi kernel also ran in a diskless virtual machine on an Apple silicon Mac. With 2 GiB of memory, the kernel and its unmodified initramfs reached an explicitly requested systemd poweroff target. With a read-only virtual disk attached on dev.104, the guest saw the generic PCI host in its device tree but enumerated no PCI or virtio devices. The stock kernel lacks the generic PCI host driver. The physical boot chain, internal storage, graphics and sign-in require separate trials.

## Compare two PC builds

Extract each build’s `seen` artifact into its own directory. Run `python3 scripts/compare-builds.py FIRST SECOND` with those directories. It reports file and metadata differences in `/usr`. When both artifacts contain `install-files.json`, it can also identify which files inside the installer archive differ.

## Start a disposable session

From a Linux checkout, place the extracted files in `mkosi.output/` and run

```sh
make test-vm PROFILE=x86-64-v3
```

Install QEMU with an x86 system emulator, OVMF firmware, Zstandard and Python first. The harness selects the full disk through its manifest. It creates a temporary writable guest disk and firmware state. Work saved in this VM is discarded when the harness exits. Emulation on ARM has different performance from native hardware.

## Test installation with both sector sizes

From a Linux host with KVM, OVMF and a render node, run the following commands against an unpacked Beonux disk image. Set `IMAGE` to its path.

```sh
python3 scripts/test-vm.py install "$IMAGE" build/install-4096
python3 scripts/test-vm.py install-512 "$IMAGE" build/install-512
```

Both tests use a new temporary target file. The first uses 4096-byte logical sectors. The second uses 512-byte logical sectors and 4096-byte physical sectors. Each boots from the installed disk with the virtual USB stick removed, signs in and saves `installed-desktop.png`. The tests also try the recovery key and boot the repaired disk. Keep each results folder with the checksum of the image.

Both installation trials record the login manager’s sleep and lid-switch inhibitors in `install-inhibitors.jsonl`. The writer must hold both blocks after the installer window closes. Both must be gone after writing finishes.

The install and Secure Boot tests save `installed-recovery.log`. It records the mounted EFI partition, the Recovery status, the rollback selection, the read-only filesystem check, the closure of both repair shells and the checksums of the restored boot menus. A fresh disk has one installed version. The test checks that automatic rollback explains this, then selects that version by name. The Secure Boot test also checks the firmware state on the recovery stick and after the repaired disk starts on its own.

The hosted 4096-byte install test also takes the next build. To repeat it locally, pass `--next DIRECTORY` to the `install` command, with the extracted update artifact in that directory. The test starts and approves the updated encrypted disk. It then starts the USB stick, asks Recovery to select the previous version on the installed disk, removes the stick and opens the disk with the passphrase. `installed-rollback.log` records the two running versions, the chosen EFI entry and the final disk-only boot.

## Test window handles with a mouse and touchscreen

Run `python3 scripts/test-vm.py handles "$IMAGE" build/handles` on the Linux host. The guest opens two Terminal windows side by side. QEMU clicks each handle with the mouse, then connects a direct touchscreen and taps each handle. The four pictures and `handles.json` identify which window received each action.

## Test sleep and wake on the virtual PC

Run `python3 scripts/test-vm.py wake "$IMAGE" build/wake` on the Linux host. The test signs in and asks the guest to suspend to RAM. Once QEMU reports ACPI S3, the host wakes the guest and captures the screen after one, three and five seconds. The guest must keep the same boot ID and require the password to unlock. The pictures and `wake.log` are saved in the results directory. The real Mac still needs its lid, screen and Wi-Fi tested after sleep.

## Check what started

Run these commands in Beonux, in the virtual machine, and save the output with the image checksum.

```sh
beonux-ctl status
findmnt -T /usr -o TARGET,SOURCE,FSTYPE,OPTIONS
lsblk -o NAME,PARTLABEL,PARTTYPE,FSTYPE,MOUNTPOINTS
bootctl list
systemctl status beonux-health.service
ss -tulnp
```

The expected system filesystem is EROFS. The writable root uses Btrfs. Inspect the active device mapping and kernel command line to confirm verity on this boot. The last command should list only `127.0.0.53` and `127.0.0.54`: that is the service that looks up names, for this computer alone. The optional local AI answers on a private socket file, which is not on the network.

## Inspect the file chooser at scale two

The `signin` trial opens Preview's file chooser through the desktop portal. It saves `portal-files.png` at the desktop's usual scale and `portal-files-scale-2.png` at double scale. The matching JSON file records the compositor's display scale and focused window geometry. The trial checks that the focused process is the GTK 3 portal backend. Inspect the second picture at full size. The top and left edges should show the entire header and sidebar, and all four rounded corners should meet their neighbouring edges without a missing strip.

## Check the default app choices

The `signin` trial opens General in System Settings. It reads the selected name in each of the six GTK controls and compares it with the signed-in user's application registry. A browser or mail app can be installed later. The results include the registry in `settings-default-apps.json`, the displayed names in `settings-visible-apps.json` and a picture of the page in `settings-default-apps.png`.

The same signed-in account opens a plain text file and saves an edit. The trial also records the handler that GIO selects for real text, Markdown, C, Python, shell, JSON, TOML, YAML and CSS files in `text-handlers.json`.

## Check private DNS

The `signin` trial asks for a fresh address for `cloudflare-dns.com` three times. It saves `dns-before.json`, `dns-private.json` and `dns-after.json` with the sign-in results. Each file gives the destinations used by the resolver, their ports and the exit status of the lookup. With private DNS on, the lookup must succeed over TCP port 853 to a configured Cloudflare address. Before and after, the resolver must use a server advertised by the virtual network on port 53. A connection attempt that times out fails the trial and leaves its destinations in the report.

## Check where AI setup leaves the keyboard

The `screens` trial uses a guest without a network card. It runs the installed setup command once in its dedicated window and once from an open Terminal. A 20-byte local file exercises setup in a temporary data directory. The trial saves `ai-setup-window.png`, `ai-setup-terminal.png` and both setup transcripts. After each handoff, it selects and copies the launcher's input and checks for a question mark followed by a space. A trial with the real model is a separate hardware check.

## Evaluate updates

The 4096-byte installation trial uses Try once, unlocks the disk, keeps the new version, and restarts the disk alone before returning to the previous version from the recovery USB. The reports include the output of both update actions and the versions that booted.

Use a disposable guest with persistent test data for recovery trials. Record the active boot entry, installed image version and a digest of a test file before and after the trial. Preserve the serial log if the system fails to boot. CI does the same for each image: it installs an update, starts it, and lets a broken one return to the version before. Nobody has done this on a real computer yet, so keep a backup.

The `update` trial also fills the disposable guest’s EFI partition before applying a valid update. It checks the updater’s full-disk exit status, compares the existing boot files and starts the old version again. It then retries the update with space available. The refusal and the version that booted are in `update-full-esp.log`.

After the disconnected boot in `starts`, the guest creates two simulated Wi-Fi radios. One provides the access point. The signed-in user joins from the other, and the trial compares the station’s connected address with the access point and verifies that the access point authorised the station. The result is in `wifi-join.log`. The trial does not use a physical radio.

The wake job uses the same disk image twice, each time on a fresh writable copy. It checks the accelerated virtio card first and then standard VGA. Both must resume the same session, draw the locked screen and accept its password. If the resumed session is locked but its screen stays blank, the job records compositor and DRM output state, switches to an unused virtual terminal and returns to the original one. The additional picture and report help diagnose the original failure. The VGA pictures and serial log are under `vga/` in the wake artifact. The sign-in job saves the signed-in user’s system checks in `desktop-doctor.json`.


The `starts` job also boots a separate fresh disk to the login screen. After a normal boot it stops the greeter and waits for its user, the desktop user and both desktop processes to exit. It saves three `free -m` samples and the process PSS list in `base/base-memory.log`. It compares the library cache from the install archive with the one on first boot in `base/library-cache.log`.

In the disconnected `screens` job, the user leaves a stopped Distrobox and a running rootless container behind, then signs out. The trial waits for the user's processes to exit. After signing in again, the same two container IDs, the file inside the running container and the locally runnable image must survive. The two transcripts are `distrobox-create.log` and `distrobox-reopen.log`.

On ARM the native tool check also runs the installed mise and asks the installed model server for its idle-sleep and Unix socket options. Those commands need no model or network.

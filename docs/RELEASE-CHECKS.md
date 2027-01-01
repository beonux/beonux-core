# What to verify before recommending an install

These checks tell what can be read in the source from what was seen on a running image. Record the commit, profile, image digest, firmware, hardware and date with every result.

| User question | Evidence in this branch | Test still required |
| --- | --- | --- |
| Can I try it in a minute? | The [USB guide](LIVE-ISO.md) starts the same image from a USB stick. | Record three cold starts from menu selection to typing in the launcher. Report each time, median and USB model against the 60-second target. |
| Will it leave my drive alone? | The installer requests confirmation before flashing. | Start with an isolated VM. Compare the digest of a disposable secondary disk before and after a live session. Confirm there are no automounts or swap writes. |
| Can the base system change? | [EROFS data](../mkosi.repart/30-root.conf) and [verity metadata](../mkosi.repart/10-root-verity.conf) are paired for /usr. | Check the live mapping and authenticated root hash. Verify that a damaged test image is rejected. |
| Are my files encrypted? | The installer makes a LUKS2 disk with a passphrase and a recovery key. | CI installs each image to a disk, then opens it with the passphrase and with the recovery key. Do the same on each named model. |
| Will a bad boot recover? | The [UKI transfer](../mkosi.extra/usr/lib/sysupdate.d/90-uki.transfer) has three tries. The [health unit](../mkosi.extra/usr/lib/systemd/system/beonux-health.service) runs `beonux-upgrade health`: the login screen must run for ten seconds without a restart, with no failed unit. | CI checks the GPT labels, sizes and three UUID-named payloads. Install the signed payload set into the second slot and prove fallback in a VM. Test a failed greeter and a desktop that never starts. Verify the previous image and user data on return. |
| Is the network quiet? | [nftables](../mkosi.extra/etc/nftables.conf) filters incoming connections. | Record ss -tulnp before sign-in, after sign-in and after joining Wi-Fi. Audit outbound requests separately, including the conditional Flathub bootstrap. |
| Does SSH use post-quantum key exchange? | [The client policy](../mkosi.extra/etc/ssh/ssh_config.d/10-beonux-pqc.conf) prefers mlkem768x25519-sha256 with fallbacks. | Inspect the negotiated algorithm with a server you administer. Record the server and client versions. Do not publish personal connection logs. |
| Does this build suit my CPU? | The [profiles](../mkosi.profiles/) select CachyOS package sources. | Test input, storage, graphics, Wi-Fi, suspend and audio on each named model. Compare workloads against the same hardware and power settings. |

## How to read the results

A passing source test establishes only what it exercises. Keep the original results, including failures. Report build times separately from startup and interaction latency. Treat a missing tool or unavailable counter as an unknown result.

Read [the kernel’s dm-verity guide](https://docs.kernel.org/admin-guide/device-mapper/verity.html), [systemd boot assessment](https://systemd.io/AUTOMATIC_BOOT_ASSESSMENT/) and [OpenSSH’s post-quantum guidance](https://www.openssh.com/pq.html) for the limits of each mechanism.


## From a tag to a release

1. The owner runs `python3 scripts/release.py open`. It names every open issue and Dependabot alert, and a release waits until there is none.
2. The owner pushes a signed tag, such as `v0.0.1`, with the first line `beonux-core v0.0.1`. The tag has to be on `main`, and its checks have to be green there: merge, wait for them, then tag.
3. [release.yml](../.github/workflows/release.yml) looks at the tag, builds the image, runs every image test, records which commit and which run made each file, and leaves a draft. It has none of the owner's keys. GitHub's computers are not equally fast: when only the time of a start is over its limit, look at the line `systemd: kernel` in the table of `test-starts`. It is 1.4 seconds on most of them. Above 1.6, let the job `test-images (starts)` run again; the limit stays as it is.
4. The owner runs `scripts/sign-release.sh v0.0.1 DATABASE.kdbx` on a Linux computer with mtools, sbsigntool and xz. It names the key that signed the tag, and the owner compares it with their own. It refuses a tag that the owner did not sign or that is not on `main`, a commit whose checks are not green there, an open issue or alert, a checkout that is not that commit, a list that this workflow did not make there, and a draft whose files differ from the list. It asks for the password only after that. Then [sign_image.py](../scripts/sign_image.py) signs each program that a computer starts, inside the image and in the file for updates, and puts the certificate `beonux-key/beonux.cer` on the start partition. The new list gets both signatures for updates. The notes get the new sums, and the draft stays a draft. When only the upload breaks off, the same command sends the signed files again. At the end it compares every file of the draft with the signed ones. When the draft and the signed files no longer fit, for example because the signed files are gone after half an upload, delete the draft, let the job `draft` of release.yml run again for the tag, and sign anew.
5. The owner looks at the draft and publishes it.

Anybody can check where a file came from: `gh attestation verify FILE --repo beonux/beonux-core`. That holds for all files but three: the image, the start file and the list change when the owner signs them. `/usr` inside the image is byte for byte the one that GitHub built, and its hash is in the start file.

The image test `secureboot` first signs a small release with a key of its own and looks at every file of it. Then it does the same with the image: the signed image starts with Secure Boot on, so does the disk that it was installed on, and one changed bit ends that. `scripts/make-secure-boot-key.sh` makes the owner's key.

Not solved yet: the signature of `/usr` still carries a throwaway key. Nothing relies on it, because the signed start file holds the hash.

**No branch is deleted after a release.** The image and the lock files name commits by number, and some of those commits are only on `feat/v0.0.1` of their repository. GitHub offers "Delete branch" after each merge: leave it.

## Produce an authenticated candidate

This is the way by hand, on computers of your own, for more than one image. 0.0.1 does not come this way: GitHub builds it from the tag and the owner signs it, as above, and it holds the image for `x86-64-v3` alone.

Run `make release-image PROFILE=x86-64-v3 VERSION=0.0.1 OUTPUT=/path/to/new-v3` on a compatible x86-64 Linux builder. Repeat with `PROFILE=znver4` on a Zen 4 or later builder. Both builders use the same approved boot certificate and verity certificate. Supply absolute credential paths in `BEONUX_BOOT_KEY`, `BEONUX_BOOT_CERT`, `BEONUX_VERITY_KEY` and `BEONUX_VERITY_CERT`. Every image holds the public halves of the two keys for updates, from `mkosi.extra/usr/share/beonux/keys`. The OpenPGP one has the fingerprint `E6A8C8FDEBD4A081C22C58F96BA711AF81E156AE`. The manifest signer holds the private halves. Keep private material outside the source tree and build artifacts.

Each build emits a first-account boot capture, package SBOM and disk layout. Nothing signs these files for people: the one way to a signed release is `scripts/sign-release.sh`, above. Its list has `SHA256SUMS.gpg` for systemd-sysupdate, `SHA256SUMS.asc` for people who verify a download, and `SHA256SUMS.mldsa`, the second signature, made with ML-DSA-87 (FIPS 204). The updater installs nothing without the second one.

The owner of the releases made both keys on 2026-12-30 with `scripts/make-update-key.sh` and keeps them in a password database: an OpenPGP key (Ed25519) and one with ML-DSA-87, the highest level of FIPS 204. One password of at least 20 characters encrypts both; the script makes one on request. It needs gpg and OpenSSL 3.5 or newer. Before signing, `gpg --import release-key.private.asc` brings the first key to the signer. An image knows only the keys it was built with, so another key first has to arrive with an update that the old ones signed.

Qualify the exact bytes on supported hardware before public promotion. Preserve prior signed builds, publish the contents of the tested Core bundle as versioned release assets and verify that the installer's stable URL serves those bytes. Record release notes, runner identity, both build commits and the resulting digests. The hosted PR workflow produces expiring development artifacts with disposable signing keys.

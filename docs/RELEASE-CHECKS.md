# What to verify before recommending an install

Version 0.0.1 is a source preview. These checks distinguish settings visible in the source from observations on a running image. Record the commit, profile, image digest, firmware, hardware and date with every result.

| User question | Evidence in this branch | Test still required |
| --- | --- | --- |
| Can I try it in a minute? | The [live project](https://github.com/beonux/beonux-iso/tree/feat/v0.0.1) defines a desktop session. | Record three cold starts from menu selection to typing in the launcher. Report each time, median and USB model against the 60-second target. |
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


## Produce an authenticated candidate

Run `make release-image PROFILE=x86-64-v3 VERSION=0.0.1 OUTPUT=/path/to/new-v3` on a compatible x86-64 Linux builder. Repeat with `PROFILE=znver4` on a Zen 4 or later builder. Both builders use the same approved boot certificate, verity certificate and OpenPGP release fingerprint. Supply absolute credential paths in `BEONUX_BOOT_KEY`, `BEONUX_BOOT_CERT`, `BEONUX_VERITY_KEY` and `BEONUX_VERITY_CERT`. Set `BEONUX_RELEASE_FINGERPRINT` to the full primary fingerprint obtained from the release owner, and `BEONUX_UPDATE_PUBLIC_KEY` to the path of `update-key.pem`, the public key for the second signature. The build needs the public OpenPGP key. The manifest signer holds the signing key. Keep private material outside the source tree and build artifacts.

Each build emits a first-account boot capture, package SBOM and disk layout. On the signer, run `make release-bundle VERSION=0.0.1 V3_OUTPUT=/path/to/new-v3 ZEN_OUTPUT=/path/to/new-zen OUTPUT=/path/to/new-bundle`. The signer also sets `BEONUX_UPDATE_KEY` to the path of `update-key.private.pem`, and OpenSSL asks for its password. Publish SHA256SUMS.gpg for systemd-sysupdate and SHA256SUMS.asc for people who verify a download alongside the manifest. Publish SHA256SUMS.mldsa too: it is the second signature, made with ML-DSA-87 (FIPS 204), and the updater installs nothing without it. This creates one signed SHA256SUMS covering both tiers and their matching update payloads. The USB key holds the same image, so nothing else is built or signed for it.

The owner of the releases makes both keys once, with `bash scripts/make-update-key.sh /path/to/the/USB/stick`: an OpenPGP key (Ed25519) and one with ML-DSA-87, the highest level of FIPS 204. One password of at least 20 characters encrypts both; the script makes one on request. It needs gpg and OpenSSL 3.5 or newer. Before signing, `gpg --import release-key.private.asc` brings the first key to the signer. An image knows only the key it was built with, so another key first has to arrive with an update that the old one signed. Development builds from GitHub hold no such key and check one signature.

Qualify the exact bytes on supported hardware before public promotion. Preserve prior signed builds, publish the contents of the tested Core bundle as versioned release assets and verify that the installer's stable URL serves those bytes. Record release notes, runner identity, both build commits and the resulting digests. The hosted PR workflow produces expiring development artifacts with disposable signing keys.

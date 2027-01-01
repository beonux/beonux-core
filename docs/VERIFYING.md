# Check who signed it

The parts on an image and on its builder are for the files of a version on the [releases page](https://github.com/beonux/beonux-core/releases). The part on commits works for every signed commit.

The commands on this page are for Linux. We have not tried them on Windows or a Mac.

## An image

Download these files of the release into one empty folder, and open a terminal there:

| File | What it is |
| :--- | :--- |
| `beonux-v0.0.1.raw.xz` | The image for the USB stick |
| `beonux-v0.0.1.iso.xz` | The same file under another name, for a virtual machine or a program that asks for an `.iso`. You need only one of the two |
| `SHA256SUMS` | The list with the checksum of every file |
| `SHA256SUMS.asc` | The first signature over the list, made with Ed25519 as OpenPGP |
| `SHA256SUMS.mldsa` | The second one, made with ML-DSA-87, which is meant to hold against quantum computers as well |
| `beonux-release.pub` | The public key for the first signature |
| `update-key.pem` | The public key for the second signature |

**1. The first signature.**

```sh
gpg --import beonux-release.pub
gpg --verify SHA256SUMS.asc SHA256SUMS
```

It has to say `Good signature from "Beonux Release"`, with this fingerprint:

```text
E6A8 C8FD EBD4 A081 C22C  58F9 6BA7 11AF 81E1 56AE
```

It also warns that the key is not certified. That is normal: `gpg` has never seen this key, and so it is you who compares the fingerprint. Stop if it is another one.

**2. The second signature.** It needs OpenSSL 3.5 or newer.

```sh
openssl pkeyutl -verify -pubin -inkey update-key.pem -rawin -in SHA256SUMS -pkeyopt context-string:beonux-update -sigfile SHA256SUMS.mldsa
```

It has to say `Signature Verified Successfully`.

The key in the release is the same as [the one in this repository](../mkosi.extra/usr/share/beonux/keys/update-key.pem). Compare the two if you want to be sure.

**3. The image.**

```sh
sha256sum -c --ignore-missing SHA256SUMS
```

It has to name the image with `OK` behind it. If it says `FAILED`, download the image again. If it says that no file was verified, the image is not in this folder.

Beonux itself asks for both signatures before it installs an update. If one is missing or wrong, nothing is installed.

## Who built it

GitHub records which commit and which run made each file. Put the name of a file for `FILE`, such as one that ends in `.raw.zst` and has `.usr.` in its name:

```sh
gh attestation verify FILE --repo beonux/beonux-core
```

This holds for the files that the build made. The owner signs the image, the start file and the list after the build, and adds `beonux.cer` and the signatures, so these have no such record. [RELEASE-CHECKS.md](RELEASE-CHECKS.md) has each step from the tag to the release.

## A commit or a version

For this you need the repository itself:

```sh
git clone https://github.com/beonux/beonux-core.git
cd beonux-core
```

The owner signs with SSH keys. They are in [.github/allowed_signers](../.github/allowed_signers). Compare that file with the keys that GitHub gives for the owner:

```sh
curl -s https://api.github.com/users/sebastienrousseau/ssh_signing_keys
git -c gpg.ssh.allowedSignersFile=.github/allowed_signers verify-commit HEAD
git -c gpg.ssh.allowedSignersFile=.github/allowed_signers verify-tag v0.0.1
```

Work in progress, such as a branch `night/…`, is not signed.

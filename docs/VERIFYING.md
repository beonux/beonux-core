# Check who signed it

The parts on an image and on its builder are for the files of a version on the [releases page](https://github.com/beonux/beonux-core/releases). The part on commits works for every commit.

## An image

A release has a list, `SHA256SUMS`, with the checksum of every file. Two signatures stand over that list. One is made with Ed25519 as OpenPGP. The other is made with ML-DSA-87, which is meant to hold against quantum computers as well.

```sh
gpg --import KEYS.asc
gpg --verify SHA256SUMS.asc SHA256SUMS
sha256sum -c --ignore-missing SHA256SUMS
```

The key has the fingerprint `E6A8 C8FD EBD4 A081 C22C  58F9 6BA7 11AF 81E1 56AE`. Compare it with the one that `gpg` prints.

The second signature needs OpenSSL 3.5 or newer:

```sh
openssl pkeyutl -verify -pubin -inkey mkosi.extra/usr/share/beonux/keys/update-key.pem -rawin -in SHA256SUMS -pkeyopt context-string:beonux-update -sigfile SHA256SUMS.mldsa
```

Beonux itself asks for both before it installs an update. If one is missing or wrong, nothing is installed.

## Who built it

GitHub records which commit and which run made each file. Put the name of a file for `FILE`, such as one that ends in `.raw.zst` and has `.usr.` in its name:

```sh
gh attestation verify FILE --repo beonux/beonux-core
```

This holds for every file except the image, the start file and the list. The owner signs those three after the build. [RELEASE-CHECKS.md](RELEASE-CHECKS.md) has each step from the tag to the release.

## A commit or a version

The owner signs with SSH keys. They are in [.github/allowed_signers](../.github/allowed_signers). Compare that file with the keys that GitHub gives for the owner:

```sh
curl -s https://api.github.com/users/sebastienrousseau/ssh_signing_keys
git -c gpg.ssh.allowedSignersFile=.github/allowed_signers verify-commit HEAD
git -c gpg.ssh.allowedSignersFile=.github/allowed_signers verify-tag v0.0.1
```

A signed merge covers the commits below it. Work in progress, such as a branch `night/…`, is not signed.

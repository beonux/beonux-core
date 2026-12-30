"""A release is signed twice, and a mistake with the keys stops before anything is made."""

import os
import shutil
import socket
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KNOWN = subprocess.run(["openssl", "list", "-signature-algorithms"], capture_output=True, text=True, check=False).stdout
VERSION, PASSWORD = "0.0.1", "a long password for the test"
MADE = ["release-key.asc", "release-key.private.asc", "update-key.pem", "update-key.private.pem"]
PURPOSE = ("-pkeyopt", "context-string:beonux-update")


@unittest.skipUnless("ML-DSA-87" in KNOWN, "this OpenSSL is older than 3.5")
class Signing(unittest.TestCase):
    """Two small builds, a throwaway OpenPGP key and a throwaway second key."""

    def setUp(self):
        """Make the keys and what the two builds leave behind."""
        # A short path: the socket of the OpenPGP agent does not fit into a long one.
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory(dir="/tmp")))
        (self.folder / "password").write_text(PASSWORD + "\n", encoding="utf-8")
        home = self.folder / "gpg"
        home.mkdir(mode=0o700)
        self.env = {**os.environ, "GNUPGHOME": str(home), "BEONUX_UPDATE_PASSWORD_FILE": str(self.folder / "password"),
                    "BEONUX_UPDATE_KEY": str(self.folder / "stick/update-key.private.pem")}
        self.addCleanup(subprocess.run, ["gpgconf", "--kill", "gpg-agent"], env=self.env, check=False)
        self.work("gpg", "--batch", "--quiet", "--passphrase", "", "--quick-gen-key", "test", "ed25519", "sign")
        keys = self.work("gpg", "--batch", "--list-keys", "--with-colons").stdout
        self.env["BEONUX_RELEASE_FINGERPRINT"] = next(line for line in keys.splitlines() if line.startswith("fpr")).split(":")[9]
        self.make_key("stick")
        for build, name in (("v3", "beonux-v3"), ("zen", "beonux-znver4")):
            self.build(self.folder / build, f"{name}_{VERSION}")

    def work(self, *command):
        """Run a program that must work."""
        return subprocess.run(command, env=self.env, capture_output=True, text=True, check=True)

    def script(self, name, *words):
        """Run one of the scripts and return what it did."""
        return subprocess.run(["bash", ROOT / "scripts" / name, *words], env=self.env, stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, check=False)

    def make_key(self, name):
        """A key for the second signature in a folder of this name."""
        (self.folder / name).mkdir()
        done = self.script("make-update-key.sh", self.folder / name)
        self.assertEqual(done.returncode, 0, done.stderr)

    def build(self, folder, stem):
        """The files of one build. Their content does not matter here."""
        folder.mkdir()
        parts = [f"{part}.0a1b.raw.zst" for part in ("usr", "usr-verity", "usr-verity-sig")]
        for end in ("raw.zst", "efi", "manifest", "cdx.json", "gpt.json", *parts):
            (folder / f"{stem}.{end}").write_text(f"{stem} {end}", encoding="utf-8")
        shutil.copy(self.folder / "stick/update-key.pem", folder)

    def sign(self):
        """Sign both builds together."""
        return self.script("sign-release-bundle.sh", VERSION, self.folder / "v3", self.folder / "zen", self.folder / "bundle")

    def test_the_list_carries_both_signatures(self):
        """The second one fits the list and the public key in the images, and only for an update."""
        done = self.sign()
        self.assertEqual(done.returncode, 0, done.stderr)
        bundle = self.folder / "bundle"
        names = {path.name for path in bundle.iterdir()}
        self.assertEqual(len(names), 20)
        self.assertLessEqual({"SHA256SUMS", "SHA256SUMS.gpg", "SHA256SUMS.asc", "SHA256SUMS.mldsa"}, names)
        check = ["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(self.folder / "stick/update-key.pem"), "-rawin",
                 "-in", str(bundle / "SHA256SUMS"), "-sigfile", str(bundle / "SHA256SUMS.mldsa")]
        self.work(*check, *PURPOSE)
        self.assertNotEqual(subprocess.run(check, capture_output=True, check=False).returncode, 0)
        with (bundle / "SHA256SUMS").open("a", encoding="utf-8") as text:
            text.write("one more line\n")
        self.assertNotEqual(subprocess.run([*check, *PURPOSE], capture_output=True, check=False).returncode, 0)

    def test_a_key_that_the_images_do_not_know_makes_no_release(self):
        """Every computer would refuse such an update."""
        self.make_key("other")
        self.env["BEONUX_UPDATE_KEY"] = str(self.folder / "other/update-key.private.pem")
        self.assertNotEqual(self.sign().returncode, 0)
        self.assertEqual(sorted(path.name for path in self.folder.glob("bundle*")), [])
        shutil.copy(self.folder / "other/update-key.pem", self.folder / "zen")
        done = self.sign()
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("The two builds trust different keys", done.stderr)

    def test_a_release_without_the_second_key_is_not_made(self):
        """The script says what is missing."""
        del self.env["BEONUX_UPDATE_KEY"]
        done = self.sign()
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("private key for the second signature", done.stderr)

    def test_the_key_is_encrypted_and_never_replaced(self):
        """Only its owner can read the file, and only with the password."""
        private = self.folder / "stick/update-key.private.pem"
        self.assertEqual(private.stat().st_mode & 0o777, 0o600)
        self.assertTrue(private.read_text(encoding="utf-8").startswith("-----BEGIN ENCRYPTED PRIVATE KEY-----"))
        self.assertEqual(sorted(path.name for path in private.parent.iterdir()), MADE)
        before = private.read_bytes()
        done = self.script("make-update-key.sh", private.parent)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("is already there. Nothing was changed.", done.stderr)
        self.assertEqual(private.read_bytes(), before)
        self.assertIn("There is no folder", self.script("make-update-key.sh", self.folder / "none").stderr)

    def test_a_password_that_is_short_or_typed_wrong_makes_no_key(self):
        """A person types it twice. Return alone asks for a password that the script makes."""
        folder = self.folder / "typed"
        folder.mkdir()
        env = {name: value for name, value in self.env.items() if name != "BEONUX_UPDATE_PASSWORD_FILE"}
        for typed, words in (("short\nshort\n", "fewer than 20"), (PASSWORD + "\nanother\n", "are different"),
                             ("\nnot the one shown\n", "are different")):
            done = subprocess.run(["bash", ROOT / "scripts/make-update-key.sh", folder], env=env, input=typed,
                                  capture_output=True, text=True, check=False)
            self.assertNotEqual(done.returncode, 0)
            self.assertIn(words, done.stderr)
            self.assertEqual(list(folder.iterdir()), [])
        self.assertRegex(done.stdout, r"then type it: ([A-Z2-7]{4}-){5}[A-Z2-7]{4}\n")

    def test_a_key_is_made_when_a_program_starts_the_script(self):
        """OpenSSL stops when its standard input is a socket, so the script gives it an empty one."""
        folder = self.folder / "socket"
        folder.mkdir()
        ours, theirs = socket.socketpair()
        with ours, theirs:
            done = subprocess.run(["bash", ROOT / "scripts/make-update-key.sh", folder], env=self.env, stdin=theirs,
                                  capture_output=True, text=True, check=False, start_new_session=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(sorted(path.name for path in folder.iterdir()), MADE)

    def test_a_build_takes_only_a_public_key_of_this_kind(self):
        """The private one, or another kind, never gets into an image."""
        text = (ROOT / "scripts/build-release-image.sh").read_text(encoding="utf-8")
        start = text.index("kind=$(openssl")
        step = "set -euo pipefail\n" + text[start:text.index("fingerprint=", start)] + "echo taken"
        self.work("openssl", "genpkey", "-algorithm", "ED25519", "-out", str(self.folder / "ed"))
        self.work("openssl", "pkey", "-in", str(self.folder / "ed"), "-pubout", "-out", str(self.folder / "ed.pem"))
        for name, taken in (("stick/update-key.pem", True), ("stick/update-key.private.pem", False), ("ed.pem", False)):
            done = subprocess.run(["bash", "-c", step], capture_output=True, text=True, check=False,
                                  env={**self.env, "BEONUX_UPDATE_PUBLIC_KEY": str(self.folder / name)})
            self.assertEqual("taken" in done.stdout, taken, name)


if __name__ == "__main__":
    unittest.main()

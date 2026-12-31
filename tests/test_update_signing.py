"""A release is signed twice, and a mistake with the keys stops before anything is made."""

import hashlib
import os
import shutil
import socket
import ssl
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KNOWN = subprocess.run(["openssl", "list", "-signature-algorithms"], capture_output=True, text=True, check=False).stdout
VERSION, PASSWORD = "0.0.1", "a long password for the test"
MADE = ["release-key.asc", "release-key.private.asc", "update-key.pem", "update-key.private.pem"]
KEYS = ROOT / "mkosi.extra/usr/share/beonux/keys"
OWNER = "E6A8C8FDEBD4A081C22C58F96BA711AF81E156AE"
PURPOSE = ("-pkeyopt", "context-string:beonux-update")


@unittest.skipUnless("ML-DSA-87" in KNOWN, "this OpenSSL is older than 3.5")
class Signing(unittest.TestCase):
    """Two small builds, a throwaway OpenPGP key and a throwaway second key."""

    @classmethod
    def setUpClass(cls):
        """One set of keys for all tests: a key that is slow to guess is also slow to make."""
        # A short path: the socket of the OpenPGP agent does not fit into a long one.
        cls.keys = Path(cls.enterClassContext(tempfile.TemporaryDirectory(dir="/tmp")))
        home = cls.keys / "gpg"
        home.mkdir(mode=0o700)
        env = {**os.environ, "GNUPGHOME": str(home)}
        cls.addClassCleanup(subprocess.run, ["gpgconf", "--kill", "gpg-agent"], env=env, check=False)
        gpg = ("gpg", "--batch", "--quiet")
        subprocess.run([*gpg, "--passphrase", "", "--quick-gen-key", "test", "ed25519", "sign"], env=env, check=True)
        listed = subprocess.check_output([*gpg, "--list-keys", "--with-colons"], env=env, text=True)
        cls.fingerprint = next(line for line in listed.splitlines() if line.startswith("fpr")).split(":")[9]
        (cls.keys / "password").write_text(PASSWORD + "\n", encoding="utf-8")
        (cls.keys / "stick").mkdir()
        subprocess.run(["bash", ROOT / "scripts/make-update-key.sh", cls.keys / "stick"], stdin=subprocess.DEVNULL, check=True,
                       capture_output=True, env={**env, "BEONUX_UPDATE_PASSWORD_FILE": str(cls.keys / "password")})

    def setUp(self):
        """A copy of the keys, and what the two builds leave behind."""
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory(dir="/tmp")))
        shutil.copytree(self.keys / "stick", self.folder / "stick")
        shutil.copy(self.keys / "password", self.folder)
        self.env = {**os.environ, "GNUPGHOME": str(self.keys / "gpg"), "BEONUX_UPDATE_PASSWORD_FILE": str(self.folder / "password"),
                    "BEONUX_UPDATE_KEY": str(self.folder / "stick/update-key.private.pem"),
                    "BEONUX_RELEASE_FINGERPRINT": self.fingerprint}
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
        for end in ("raw.zst", "efi", "manifest", "cdx.json", "gpt.json", "inventory.json", *parts):
            (folder / f"{stem}.{end}").write_text(f"{stem} {end}", encoding="utf-8")
        shutil.copy(self.folder / "stick/update-key.pem", folder)

    def sign(self):
        """Sign both builds together."""
        return self.script("sign-release-bundle.sh", VERSION, self.folder / "v3", self.folder / "zen", self.folder / "bundle")

    def test_the_command_on_the_page_accepts_a_good_signature_only(self):
        """docs/VERIFYING.md tells a person the very command that fits the second signature."""
        self.assertEqual(self.sign().returncode, 0)
        page = (ROOT / "docs/VERIFYING.md").read_text(encoding="utf-8")
        command = next(line for line in page.splitlines() if line.startswith("openssl "))
        command = command.replace("mkosi.extra/usr/share/beonux/keys/update-key.pem", str(self.folder / "stick/update-key.pem"))
        listed = self.folder / "bundle/SHA256SUMS"
        for text, wanted in ((listed.read_text(encoding="utf-8"), 0), ("another list", 1)):
            listed.write_text(text, encoding="utf-8")
            with self.subTest(text[:12]):
                self.assertEqual(subprocess.run(command.split(), cwd=listed.parent, capture_output=True, check=False).returncode, wanted)

    def test_the_list_carries_both_signatures(self):
        """The second one fits the list and the public key in the images, and only for an update."""
        done = self.sign()
        self.assertEqual(done.returncode, 0, done.stderr)
        bundle = self.folder / "bundle"
        names = {path.name for path in bundle.iterdir()}
        self.assertEqual(len(names), 22)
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

    def test_a_list_is_signed_when_a_program_starts_the_script(self):
        """Such a program may give it a socket as standard input, and OpenSSL took that for a broken console."""
        folder = self.folder / "list"
        folder.mkdir()
        (folder / "SHA256SUMS").write_text("0  file\n", encoding="utf-8")
        ours, theirs = socket.socketpair()
        with ours, theirs:
            done = subprocess.run(["bash", ROOT / "scripts/sign-list.sh", folder, self.folder / "stick/update-key.pem"], env=self.env,
                                  stdin=theirs, capture_output=True, text=True, check=False)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_a_password_file_without_an_end_of_line_is_read(self):
        """The script stopped without a word."""
        (self.folder / "password").write_text(PASSWORD, encoding="utf-8")
        self.make_key("other")

    def test_an_image_holds_the_public_half_of_a_key_of_this_kind(self):
        """The private one, or another kind, never gets into an image."""
        text = self.work("openssl", "pkey", "-pubin", "-in", str(KEYS / "update-key.pem"), "-noout", "-text").stdout
        self.assertTrue(text.startswith("ML-DSA-87 Public-Key:"), text[:40])


class Trusted(unittest.TestCase):
    """The keys that every image trusts."""

    def test_the_certificate_for_the_start_is_the_one_that_the_owner_made(self):
        """Its fingerprint stands in our guide, so that a person can compare it with their firmware."""
        text = (KEYS / "secure-boot.crt").read_text(encoding="ascii")
        made = hashlib.sha256(ssl.PEM_cert_to_DER_cert(text)).hexdigest()
        self.assertEqual(made, "fa7e8b6857141852cb26c331d932f56c624b294e1bccbb23221be9097f98f655")

    def test_no_private_key_is_in_the_image_source(self):
        """Only the three public halves lie there."""
        self.assertEqual(sorted(path.name for path in KEYS.iterdir()), ["beonux-release.pub", "secure-boot.crt", "update-key.pem"])
        for path in KEYS.iterdir():
            self.assertNotIn("PRIVATE", path.read_text(encoding="utf-8"))

    def test_the_build_gives_systemd_the_key_of_the_owner_and_no_other(self):
        """The step of the build runs here as it is, and the key has the fingerprint that the owner read."""
        text = (ROOT / "mkosi.postinst").read_text(encoding="utf-8")
        start = text.index("rm -f", text.index("# 7f."))
        step = "set -euo pipefail\n" + text[start:text.index("\n\n", start)]
        with tempfile.TemporaryDirectory(dir="/tmp") as folder:
            root = Path(folder)
            shutil.copytree(KEYS, root / "usr/share/beonux/keys")
            (root / "etc/systemd").mkdir(parents=True)
            # What the package of systemd brings.
            shipped = root / "usr/lib/systemd"
            shipped.mkdir(parents=True)
            for name in ("import-pubring.pgp", "import-pubring.gpg"):
                (shipped / name).write_bytes(b"the keys of others")
            subprocess.run(["bash", "-c", f"umask 077\n{step}"], check=True, env={**os.environ, "ROOT": folder})
            made = root / "etc/systemd/import-pubring.gpg"
            key = made.read_bytes()
            # Who looks for a newer list of parts is not root.
            self.assertEqual(made.stat().st_mode & 0o777, 0o644)
            self.assertEqual([(path.name, path.read_bytes()) for path in shipped.iterdir()], [("import-pubring.pgp", key)])
            self.assertEqual((shipped / "import-pubring.pgp").stat().st_mode & 0o777, 0o644)
        # OpenPGP version 4: the fingerprint is the SHA-1 of the first packet, behind 0x99 and its length.
        self.assertEqual(key[0], 0x98)
        body = key[2:2 + key[1]]
        found = hashlib.sha1(b"\x99" + len(body).to_bytes(2, "big") + body, usedforsecurity=False).hexdigest().upper()
        self.assertEqual(found, OWNER)
        self.assertIn(OWNER, (ROOT / "docs/RELEASE-CHECKS.md").read_text(encoding="utf-8"))

    def test_no_other_program_installs_an_update(self):
        """Looking for one stays allowed. What systemd answers is tried in the image."""
        rule = (ROOT / "mkosi.extra/usr/share/polkit-1/rules.d/40-beonux-updates.rules").read_text(encoding="utf-8")
        self.assertIn("polkit.Result.NO", rule)
        for name in ("update", "update-to-version", "vacuum", "manage-features"):
            self.assertIn(f'"org.freedesktop.sysupdate1.{name}"', rule)
        self.assertNotIn("sysupdate1.check", rule)


if __name__ == "__main__":
    unittest.main()

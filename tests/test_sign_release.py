"""The owner signs only what release.yml made, and the keys leave nothing behind."""
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
KNOWN = subprocess.run(["openssl", "list", "-signature-algorithms"], capture_output=True, text=True, check=False).stdout
PASSWORD = "a long password for the test"
# GitHub and KeePassXC, as far as the script talks to them. Both write down what they were asked.
GH = """#!/bin/bash
echo "gh $*" >> "$TRIAL/asked"
case "$1 $2" in
"release download")
    for word in "$@"; do
        case "$word" in SHA256SUMS | --pattern=*) cp "$TRIAL/draft/${word#--pattern=}" "${@: -1}/" ;; esac
    done ;;
"attestation verify") [[ ! -e "$TRIAL/forged" ]] || { echo "no attestation" >&2; exit 1; } ;;
"release view") jq -r "${@: -1}" "$TRIAL/view.json" ;;
"release upload") shift 5; for file in "$@"; do [[ $file == --clobber ]] || cp "$file" "$TRIAL/draft/"; done ;;
*) exit 9 ;;
esac
"""
KEEPASS = """#!/bin/bash
IFS= read -r given
[[ $given == opens ]] || { echo "wrong password" >&2; exit 1; }
if [[ $1 == show ]]; then cat "$TRIAL/password"; else cp "$TRIAL/keys/${@: -2:1}" "${@: -1}"; fi
"""
# What sign_image.py does is tried in its own test. Here it says which key it was given.
SIGN_IMAGE = """import subprocess, sys
folder, key, cert = sys.argv[1:]
public = subprocess.run(["openssl", "pkey", "-in", key, "-pubout"], check=True, capture_output=True, text=True).stdout
for name, text in (("image.raw.zst", "signed image"), ("image.efi", "signed start file"), ("beonux.cer", public)):
    open(f"{folder}/{name}", "w").write(text)
open(f"{folder}/SHA256SUMS", "w").write("the new list\\n")
"""


@unittest.skipUnless("ML-DSA-87" in KNOWN and shutil.which("jq"), "this OpenSSL is older than 3.5, or jq is missing")
class SignReleaseTests(unittest.TestCase):
    """The script on a copy of its files, with keys that were made for the test."""

    names = ("image.efi", "image.raw.zst", "image.usr.0a1b.raw.zst")

    @classmethod
    def setUpClass(cls):
        """One pair of keys for all tests, because making them is slow on purpose."""
        cls.made = Path(cls.enterClassContext(tempfile.TemporaryDirectory(dir="/tmp")))
        (cls.made / "password").write_text(PASSWORD + "\n", encoding="utf-8")
        (cls.made / "keys").mkdir()
        subprocess.run(["bash", ROOT / "scripts/make-update-key.sh", cls.made / "keys"], stdin=subprocess.DEVNULL, check=True,
                       capture_output=True, env={**os.environ, "BEONUX_UPDATE_PASSWORD_FILE": str(cls.made / "password")})
        cls.make_start_key(cls.made / "keys")

    @classmethod
    def make_start_key(cls, folder):
        """The key for Secure Boot, and its certificate."""
        folder.mkdir(exist_ok=True)
        subprocess.run(["bash", ROOT / "scripts/make-secure-boot-key.sh", folder], check=True, capture_output=True,
                       env={**os.environ, "BEONUX_UPDATE_PASSWORD_FILE": str(cls.made / "password")})

    def setUp(self):
        """A draft with an image, one part of it and its start file, and the programs."""
        self.trial = Path(self.enterContext(tempfile.TemporaryDirectory(dir="/tmp")))
        shutil.copytree(self.made, self.trial, dirs_exist_ok=True)
        public = self.trial / "root/mkosi.extra/usr/share/beonux/keys"
        public.mkdir(parents=True)
        shutil.copy(self.trial / "keys/release-key.asc", public / "beonux-release.pub")
        shutil.copy(self.trial / "keys/update-key.pem", public)
        shutil.copy(self.trial / "keys/secure-boot.crt", public)
        (self.trial / "root/scripts").mkdir()
        for name in ("sign-release.sh", "sign-list.sh"):
            shutil.copy(ROOT / "scripts" / name, self.trial / "root/scripts")
        (self.trial / "root/scripts/sign_image.py").write_text(SIGN_IMAGE, encoding="utf-8")
        (self.trial / "bin").mkdir()
        for name, text in (("gh", GH), ("keepassxc-cli", KEEPASS), *((name, "") for name in ("mcopy", "sbsign", "sfdisk", "zstd"))):
            (self.trial / "bin" / name).write_text(text, encoding="utf-8")
            (self.trial / "bin" / name).chmod(0o755)
        (self.trial / "draft").mkdir()
        self.digest = hashlib.sha256(b"image").hexdigest()
        for name in self.names:
            (self.trial / "draft" / name).write_bytes(b"image")
        (self.trial / "draft/SHA256SUMS").write_text("".join(f"{self.digest}  {name}\n" for name in self.names), encoding="utf-8")
        self.view()

    def view(self, draft=True, digest=None):
        """What GitHub says of the release."""
        assets = [{"name": name, "digest": f"sha256:{digest or self.digest}"} for name in self.names]
        assets.append({"name": "SHA256SUMS", "digest": "sha256:0"})
        (self.trial / "view.json").write_text(json.dumps({"isDraft": draft, "assets": assets}), encoding="utf-8")

    def sign(self, password="opens"):
        """Run it as the owner does. Its folders in /tmp from before and after must be the same."""
        env = {**os.environ, "TRIAL": str(self.trial), "PATH": f"{self.trial}/bin:{os.environ['PATH']}"}
        env["BEONUX_WORK"] = str(self.trial)
        before = set(Path("/tmp").glob("beonux-sign.*"))
        done = subprocess.run(["bash", self.trial / "root/scripts/sign-release.sh", "v0.0.1", self.trial / "my.kdbx"], env=env,
                              input=f"{password}\n", capture_output=True, text=True, check=False)
        self.assertEqual(set(Path("/tmp").glob("beonux-sign.*")), before, "a folder with keys was left behind")
        self.assertEqual(list(self.trial.glob("beonux-files.*")), [], "the files were left behind")
        self.assertNotIn(PASSWORD, done.stdout + done.stderr)
        return done

    def signatures(self):
        """The signatures that reached the draft."""
        return sorted(path.name for path in (self.trial / "draft").glob("SHA256SUMS.*"))

    def test_a_draft_gets_three_signature_files_and_stays_a_draft(self):
        """Nothing is published by it, and the list must come from the release workflow at this tag."""
        done = self.sign()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.signatures(), ["SHA256SUMS.asc", "SHA256SUMS.gpg", "SHA256SUMS.mldsa"])
        asked = (self.trial / "asked").read_text(encoding="utf-8")
        self.assertIn("--signer-workflow beonux/beonux-core/.github/workflows/release.yml --source-ref refs/tags/v0.0.1", asked)
        self.assertNotIn("release edit", asked)

    def test_what_a_computer_starts_is_signed_and_goes_back_into_the_draft(self):
        """The image and its start file, with the key of the owner. The parts for updates stay as they were tested."""
        done = self.sign()
        self.assertEqual(done.returncode, 0, done.stderr)
        draft = self.trial / "draft"
        self.assertEqual([(draft / name).read_text(encoding="utf-8") for name in self.names], ["signed start file", "signed image", "image"])
        self.assertEqual((draft / "SHA256SUMS").read_text(encoding="utf-8"), "the new list\n")
        public = subprocess.run(["openssl", "x509", "-in", self.trial / "keys/secure-boot.crt", "-noout", "-pubkey"], check=True,
                                capture_output=True, text=True).stdout
        self.assertEqual((draft / "beonux.cer").read_text(encoding="utf-8"), public)

    def test_a_key_that_is_not_the_one_people_added_signs_nothing(self):
        """No computer would start what it signed."""
        self.make_start_key(self.trial / "other")
        shutil.copy(self.trial / "other/secure-boot.crt", self.trial / "root/mkosi.extra/usr/share/beonux/keys")
        self.assertIn("does not fit the certificate", self.sign().stderr)
        self.assertEqual(self.signatures(), [])

    def test_a_computer_without_the_programs_signs_nothing(self):
        """The script names the first one that is missing, before it asks for a password."""
        (self.trial / "bin/sbsign").unlink()
        # Every program of this computer but that one, so the test says the same where sbsign is installed.
        others = self.trial / "others"
        others.mkdir()
        for folder in os.environ["PATH"].split(os.pathsep):
            for program in Path(folder).glob("*"):
                if program.name != "sbsign" and not (others / program.name).is_symlink():
                    (others / program.name).symlink_to(program.absolute())
        with mock.patch.dict(os.environ, PATH=str(others)):
            self.assertIn("sbsign is missing", self.sign().stderr)
        self.assertEqual(self.signatures(), [])

    def test_the_key_for_secure_boot_is_made_once_and_encrypted(self):
        """It is what every firmware takes, and another run changes nothing."""
        made = self.trial / "keys"
        self.assertIn("ENCRYPTED", (made / "secure-boot.private.pem").read_text(encoding="utf-8"))
        self.assertEqual((made / "secure-boot.private.pem").stat().st_mode & 0o77, 0)
        said = subprocess.run(["openssl", "x509", "-in", made / "secure-boot.crt", "-noout", "-text", "-checkend", str(19 * 365 * 86400)],
                              check=True, capture_output=True, text=True).stdout
        self.assertIn("2048 bit", said)
        self.assertIn("Beonux Secure Boot", said)
        with self.assertRaises(subprocess.CalledProcessError) as again:
            self.make_start_key(made)
        self.assertIn(b"already there. Nothing was changed", again.exception.stderr)
        self.assertEqual(list(made.glob(".secure-boot.*")), [])

    def test_a_list_from_elsewhere_is_never_signed(self):
        """Whoever can change the draft could otherwise get a signature for any file."""
        (self.trial / "forged").touch()
        self.assertNotEqual(self.sign().returncode, 0)
        self.assertEqual(self.signatures(), [])

    def test_a_file_that_was_exchanged_in_the_draft_stops_the_signing(self):
        """The list is right, and the file beside it is not."""
        self.view(digest="0" * 64)
        self.assertIn("not the ones in its list", self.sign().stderr)
        self.assertEqual(self.signatures(), [])

    def test_a_public_release_is_not_signed_again(self):
        """People may have fetched it already."""
        self.view(draft=False)
        self.assertIn("There is no draft of v0.0.1", self.sign().stderr)
        self.assertEqual(self.signatures(), [])

    def test_a_wrong_database_password_signs_nothing(self):
        """The entry stays closed."""
        self.assertNotEqual(self.sign("wrong").returncode, 0)
        self.assertEqual(self.signatures(), [])


if __name__ == "__main__":
    unittest.main()

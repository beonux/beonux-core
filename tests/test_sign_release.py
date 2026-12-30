"""The owner signs only what release.yml made, and the keys leave nothing behind."""
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KNOWN = subprocess.run(["openssl", "list", "-signature-algorithms"], capture_output=True, text=True, check=False).stdout
PASSWORD = "a long password for the test"
# GitHub and KeePassXC, as far as the script talks to them. Both write down what they were asked.
GH = """#!/bin/bash
echo "gh $*" >> "$TRIAL/asked"
case "$1 $2" in
"release download") cp "$TRIAL/draft/SHA256SUMS" "${@: -1}/" ;;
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


@unittest.skipUnless("ML-DSA-87" in KNOWN and shutil.which("jq"), "this OpenSSL is older than 3.5, or jq is missing")
class SignReleaseTests(unittest.TestCase):
    """The script on a copy of its files, with keys that were made for the test."""

    @classmethod
    def setUpClass(cls):
        """One pair of keys for all tests, because making them is slow on purpose."""
        cls.made = Path(cls.enterClassContext(tempfile.TemporaryDirectory(dir="/tmp")))
        (cls.made / "password").write_text(PASSWORD + "\n", encoding="utf-8")
        (cls.made / "keys").mkdir()
        subprocess.run(["bash", ROOT / "scripts/make-update-key.sh", cls.made / "keys"], stdin=subprocess.DEVNULL, check=True,
                       capture_output=True, env={**os.environ, "BEONUX_UPDATE_PASSWORD_FILE": str(cls.made / "password")})

    def setUp(self):
        """A draft with one file, and the two programs."""
        self.trial = Path(self.enterContext(tempfile.TemporaryDirectory(dir="/tmp")))
        shutil.copytree(self.made, self.trial, dirs_exist_ok=True)
        public = self.trial / "root/mkosi.extra/usr/share/beonux/keys"
        public.mkdir(parents=True)
        shutil.copy(self.trial / "keys/release-key.asc", public / "beonux-release.pub")
        shutil.copy(self.trial / "keys/update-key.pem", public)
        (self.trial / "root/scripts").mkdir()
        for name in ("sign-release.sh", "sign-list.sh"):
            shutil.copy(ROOT / "scripts" / name, self.trial / "root/scripts")
        (self.trial / "bin").mkdir()
        for name, text in (("gh", GH), ("keepassxc-cli", KEEPASS)):
            (self.trial / "bin" / name).write_text(text, encoding="utf-8")
            (self.trial / "bin" / name).chmod(0o755)
        (self.trial / "draft").mkdir()
        self.digest = hashlib.sha256(b"image").hexdigest()
        (self.trial / "draft/SHA256SUMS").write_text(f"{self.digest}  image.raw.zst\n", encoding="utf-8")
        self.view()

    def view(self, draft=True, digest=None):
        """What GitHub says of the release."""
        assets = [{"name": "image.raw.zst", "digest": f"sha256:{digest or self.digest}"}, {"name": "SHA256SUMS", "digest": "sha256:0"}]
        (self.trial / "view.json").write_text(json.dumps({"isDraft": draft, "assets": assets}), encoding="utf-8")

    def sign(self, password="opens"):
        """Run it as the owner does. Its folders in /tmp from before and after must be the same."""
        env = {**os.environ, "TRIAL": str(self.trial), "PATH": f"{self.trial}/bin:{os.environ['PATH']}"}
        before = set(Path("/tmp").glob("beonux-sign.*"))
        done = subprocess.run(["bash", self.trial / "root/scripts/sign-release.sh", "v0.0.1", self.trial / "my.kdbx"], env=env,
                              input=f"{password}\n", capture_output=True, text=True, check=False)
        self.assertEqual(set(Path("/tmp").glob("beonux-sign.*")), before, "a folder with keys was left behind")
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

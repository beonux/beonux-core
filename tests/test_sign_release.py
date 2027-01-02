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
GH = r"""#!/bin/bash
echo "gh $*" >> "$TRIAL/asked"
case "$1 $2" in
"release download")
    for word in "$@"; do
        case "$word" in SHA256SUMS | --pattern=*) cp "$TRIAL/draft/${word#--pattern=}" "${@: -1}/" ;; esac
    done ;;
"attestation verify") [[ ! -e "$TRIAL/forged" ]] || { echo "no attestation" >&2; exit 1; } ;;
"release view")
    # GitHub tells the digests of the files that are there now. A test can say another one.
    (cd "$TRIAL/draft" && sha256sum -- *) | jq -R 'split("  ") | {name: .[1], digest: "sha256:\(.[0])"}' |
        jq -s --slurpfile says "$TRIAL/view.json" '$says[0] as $says | {isDraft: $says.isDraft, assets: map(
            if $says.digest and (.name | startswith("SHA256SUMS") | not) then .digest = "sha256:\($says.digest)" else . end)}' |
        jq -r "${@: -1}" ;;
"release upload")
    shift 5
    for file in "$@"; do
        [[ $file == --clobber ]] || cp "$file" "$TRIAL/draft/"
        [[ $file == --clobber || ! -e "$TRIAL/breaks-off" ]] || exit 1
    done ;;
"release edit")
    cp "${@: -1}" "$TRIAL/notes"
    [[ ! -e "$TRIAL/exchanged" ]] || echo another > "$TRIAL/draft/image.usr.0a1b.raw.zst" ;;
*) exit 9 ;;
esac
"""
KEEPASS = """#!/bin/bash
IFS= read -r given
[[ $given == opens ]] || { echo "wrong password" >&2; exit 1; }
if [[ $1 == show ]]; then cat "$TRIAL/password"; else cp "$TRIAL/keys/${@: -2:1}" "${@: -1}"; fi
"""
# What sign_image.py does is tried in its own test. Here it says which key it was given.
SIGN_IMAGE = """import hashlib, pathlib, subprocess, sys
folder, key, cert = sys.argv[1:]
public = subprocess.run(["openssl", "pkey", "-in", key, "-pubout"], check=True, capture_output=True, text=True).stdout
for name, text in (("image.raw.xz", "signed image"), ("image.iso.xz", "signed image"), ("image.efi", "signed start file"), ("beonux.cer", public)):
    open(f"{folder}/{name}", "w").write(text)
old = [line.split()[1] for line in open(f"{folder}/SHA256SUMS")]
files = {name: pathlib.Path(folder, name) for name in sorted({*old, "beonux.cer"})}
sums = {name: hashlib.sha256(path.read_bytes() if path.exists() else b"image").hexdigest() for name, path in files.items()}
open(f"{folder}/SHA256SUMS", "w").write("".join(f"{digest}  {name}\\n" for name, digest in sums.items()))
"""
# The notes are tried with their own program. Here they are the sums that it was given.
NOTES = """import pathlib, sys
if sys.argv[1] != "notes":
    sys.exit(f"No release: {sys.argv[1]}" if pathlib.Path(__file__).parents[2].joinpath(f"no-{sys.argv[1]}").exists() else 0)
print(sys.argv[2], pathlib.Path(sys.argv[3], "SHA256SUMS").read_text())
"""
# Writes down each folder that it makes: another run of this test may have its own in /tmp at the same time.
MKTEMP = f"""#!/bin/sh
made=$({shutil.which("mktemp")} "$@") || exit
echo "$made" >> "$TRIAL/made"
echo "$made"
"""
# Nothing of the person who runs the test, such as how they sign their commits.
QUIET = {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null", "SSH_AUTH_SOCK": "/dev/null"}


@unittest.skipUnless("ML-DSA-87" in KNOWN and shutil.which("jq"), "this OpenSSL is older than 3.5, or jq is missing")
class SignReleaseTests(unittest.TestCase):
    """The script on a copy of its files, with keys that were made for the test."""

    names = ("image.efi", "image.iso.xz", "image.raw.xz", "image.usr.0a1b.raw.zst")

    @classmethod
    def setUpClass(cls):
        """One pair of keys for all tests, because making them is slow on purpose."""
        cls.made = Path(cls.enterClassContext(tempfile.TemporaryDirectory(dir="/tmp")))
        (cls.made / "password").write_text(PASSWORD + "\n", encoding="utf-8")
        (cls.made / "keys").mkdir()
        subprocess.run(["bash", ROOT / "scripts/make-update-key.sh", cls.made / "keys"], stdin=subprocess.DEVNULL, check=True,
                       capture_output=True, env={**os.environ, "BEONUX_UPDATE_PASSWORD_FILE": str(cls.made / "password")})
        cls.make_start_key(cls.made / "keys")
        for name in ("owner", "stranger"):
            subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", cls.made / f"ssh-{name}"], check=True)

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
        (self.trial / "root/scripts/release.py").write_text(NOTES, encoding="utf-8")
        self.make_history()
        (self.trial / "bin").mkdir()
        for name, text in (("gh", GH), ("keepassxc-cli", KEEPASS), ("mktemp", MKTEMP), *((name, "") for name in ("mcopy", "sbsign", "sfdisk", "xz"))):
            (self.trial / "bin" / name).write_text(text, encoding="utf-8")
            (self.trial / "bin" / name).chmod(0o755)
        (self.trial / "draft").mkdir()
        self.digest = hashlib.sha256(b"image").hexdigest()
        for name in self.names:
            (self.trial / "draft" / name).write_bytes(b"image")
        (self.trial / "draft/SHA256SUMS").write_text("".join(f"{self.digest}  {name}\n" for name in self.names), encoding="utf-8")
        self.view()

    def git(self, *words, place="root", key="owner"):
        """Run git in the checkout, or in the folder that stands for GitHub."""
        own = ["-c", "user.name=T", "-c", "user.email=t@example.org", "-c", "gpg.format=ssh", "-c", f"user.signingKey={self.trial}/ssh-{key}"]
        return subprocess.run(["git", "-C", self.trial / place, *own, *words], check=True, capture_output=True, text=True,
                              env={**os.environ, **QUIET}).stdout.strip()

    def make_history(self):
        """A checkout at the signed tag, and the same on GitHub."""
        (self.trial / "root/.github").mkdir()
        public = (self.trial / "ssh-owner.pub").read_text(encoding="utf-8")
        (self.trial / "root/.github/allowed_signers").write_text(f"t@example.org {public}", encoding="utf-8")
        self.git("init", "--quiet", "--initial-branch=main")
        self.git("add", ".")
        self.git("commit", "--quiet", "--message=all")
        (self.trial / "github").mkdir()
        self.git("init", "--quiet", "--bare", place="github")
        self.git("config", f"url.{self.trial}/github.insteadOf", "https://github.com/beonux/beonux-core.git")
        self.git("push", "--quiet", str(self.trial / "github"), "main")
        self.tag("beonux-core v0.0.1")

    def tag(self, says, key="owner"):
        """Put the tag on this commit, here and on GitHub."""
        self.git("tag", "--force", "--sign", f"--message={says}", "v0.0.1", key=key)
        self.git("push", "--quiet", "--force", str(self.trial / "github"), "v0.0.1")

    def view(self, draft=True, digest=None):
        """What GitHub says of the release: the digests of the files that are there, or the one given."""
        (self.trial / "view.json").write_text(json.dumps({"isDraft": draft, "digest": digest}), encoding="utf-8")

    def sign(self, password="opens"):
        """Run it as the owner does. No folder that it made in /tmp may be left."""
        env = {**os.environ, "TRIAL": str(self.trial), "PATH": f"{self.trial}/bin:{os.environ['PATH']}"}
        env.update(QUIET, BEONUX_WORK=str(self.trial), BEONUX_WAIT="0")
        done = subprocess.run(["bash", self.trial / "root/scripts/sign-release.sh", "v0.0.1", self.trial / "my.kdbx"], env=env,
                              input=f"{password}\n", capture_output=True, text=True, check=False)
        made = (self.trial / "made").read_text(encoding="utf-8").split() if (self.trial / "made").exists() else []
        self.assertEqual([path for path in made if Path(path).exists()], [], "a folder with keys was left behind")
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
        self.assertIn("--signer-workflow beonux/beonux-core/.github/workflows/release.yml --source-ref refs/tags/v0.0.1 "
                      f"--source-digest {self.git('rev-parse', 'HEAD')} --deny-self-hosted-runners", asked)
        self.assertNotIn("--draft=false", asked)
        self.assertEqual(list(self.trial.glob("beonux-signed-*")), [], "the signed files were left behind")

    def test_a_git_that_names_no_key_ends_it(self):
        """The owner compares the key with their own. An empty place there looked like an answer."""
        git = self.trial / "bin/git"
        git.write_text(f"""#!/bin/sh
case " $* " in *" --format="*) ;; *" verify-tag "*) echo 'Good signature' >&2; exit 0 ;; esac
exec {shutil.which("git")} "$@"
""", encoding="utf-8")
        git.chmod(0o755)
        done = self.sign()
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("does not say which key", done.stdout + done.stderr)
        self.assertEqual(self.signatures(), [])

    def test_the_notes_name_the_sums_of_the_signed_files(self):
        """The draft was written before the image, its start file and the list changed."""
        self.assertEqual(self.sign().returncode, 0)
        signed = (self.trial / "draft/SHA256SUMS").read_text(encoding="utf-8")
        self.assertEqual((self.trial / "notes").read_text(encoding="utf-8"), f"v0.0.1 {signed}\n")

    def test_an_upload_that_broke_off_goes_on_without_the_keys(self):
        """Half of the draft is new then, so it no longer fits the list that GitHub made."""
        (self.trial / "breaks-off").touch()
        self.assertIn("run this again", self.sign().stderr)
        (self.trial / "breaks-off").unlink()
        done = self.sign("no password is asked")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.signatures(), ["SHA256SUMS.asc", "SHA256SUMS.gpg", "SHA256SUMS.mldsa"])
        subprocess.run(["sha256sum", "--check", "--quiet", "SHA256SUMS"], cwd=self.trial / "draft", check=True)
        self.assertEqual(list(self.trial.glob("beonux-signed-*")), [])

    def test_a_file_that_is_exchanged_during_the_upload_is_seen(self):
        """The image takes long to go up. The signed files stay here, so another run can send them."""
        (self.trial / "exchanged").touch()
        done = self.sign()
        self.assertNotEqual(done.returncode, 0)
        self.assertNotIn("Done", done.stdout)
        self.assertIn("The draft does not hold what was signed", done.stderr)
        self.assertEqual(len(list(self.trial.glob("beonux-signed-*"))), 1)

    def test_half_an_upload_without_the_signed_files_names_a_way_out(self):
        """The old list no longer fits then, so only a fresh draft helps."""
        (self.trial / "breaks-off").touch()
        self.sign()
        (self.trial / "breaks-off").unlink()
        shutil.rmtree(self.trial / "beonux-signed-v0.0.1")
        self.assertIn("delete the draft on GitHub", self.sign().stderr)

    def test_a_draft_that_another_computer_signed_names_a_way_out(self):
        """Its list is the new one, and GitHub knows nothing of that."""
        self.assertEqual(self.sign().returncode, 0)
        done = self.sign()
        self.assertIn("This draft was signed already", done.stderr)
        self.assertNotIn("Password of the database", done.stdout + done.stderr)

    def test_a_commit_that_is_not_green_or_an_open_issue_stops_the_signing(self):
        """A tired owner forgets to look, and the script does not."""
        for step in ("preflight", "open"):
            (self.trial / f"no-{step}").touch()
            with self.subTest(step):
                self.refused(f"No release: {step}")
            (self.trial / f"no-{step}").unlink()

    def test_the_owner_reads_which_key_signed_the_tag(self):
        """Whoever brings a commit to main could bring a key of their own along."""
        mine = subprocess.run(["ssh-keygen", "-lf", self.trial / "ssh-owner.pub"], check=True, capture_output=True, text=True).stdout.split()[1]
        self.assertIn(f"is signed with the key {mine}.", self.sign().stdout)

    def test_signed_files_that_changed_before_the_second_run_stay_here(self):
        """Neither they nor the other files of the draft may be others by then."""
        (self.trial / "breaks-off").touch()
        self.sign()
        (self.trial / "breaks-off").unlink()
        self.view(digest="0" * 64)
        self.assertIn("The draft has other files", self.sign().stderr)
        self.view()
        (self.trial / "beonux-signed-v0.0.1/image.efi").write_text("another", encoding="utf-8")
        self.assertIn("not the ones that were signed", self.sign().stderr)

    def refused(self, why):
        """Nothing is signed, and nobody was asked for a password."""
        done = self.sign()
        self.assertIn(why, done.stderr)
        self.assertNotIn("Password of the database", done.stdout + done.stderr)
        self.assertEqual(self.signatures(), [])

    def test_a_tag_that_the_owner_did_not_sign_is_refused(self):
        """Its release.yml can be of anybody who can push, and GitHub attests that one as well."""
        self.tag("beonux-core v0.0.1", key="stranger")
        self.refused("The owner did not sign v0.0.1")

    def test_a_signed_tag_of_another_name_is_refused(self):
        """The signature of the owner on something else is no yes to this release."""
        self.tag("beonux-shell v0.0.1")
        self.refused("The signed tag says")

    def test_a_tag_that_differs_from_the_one_here_is_refused(self):
        """Somebody moved it on GitHub."""
        self.tag("beonux-core v0.0.1", key="stranger")
        self.git("tag", "--force", "--sign", "--message=beonux-core v0.0.1", "v0.0.1")
        self.refused("not the one in this checkout")

    def test_a_tag_beside_main_is_refused(self):
        """Nobody looked at that commit."""
        self.git("commit", "--quiet", "--allow-empty", "--message=aside")
        self.tag("beonux-core v0.0.1")
        self.refused("is not on main")

    def test_a_checkout_with_a_change_is_refused(self):
        """The public keys and the programs that sign come from it."""
        (self.trial / "root/scripts/sign_image.py").write_text("print()", encoding="utf-8")
        self.refused("something in it was changed")

    def test_what_a_computer_starts_is_signed_and_goes_back_into_the_draft(self):
        """The image and its start file, with the key of the owner. The parts for updates stay as they were tested."""
        done = self.sign()
        self.assertEqual(done.returncode, 0, done.stderr)
        draft = self.trial / "draft"
        self.assertEqual([(draft / name).read_text(encoding="utf-8") for name in self.names], ["signed start file", "signed image", "signed image", "image"])
        subprocess.run(["sha256sum", "--check", "--quiet", "SHA256SUMS"], cwd=draft, check=True)
        public = subprocess.run(["openssl", "x509", "-in", self.trial / "keys/secure-boot.crt", "-noout", "-pubkey"], check=True,
                                capture_output=True, text=True).stdout
        self.assertEqual((draft / "beonux.cer").read_text(encoding="utf-8"), public)

    def test_a_key_that_is_not_the_one_people_added_signs_nothing(self):
        """No computer would start what it signed."""
        self.make_start_key(self.trial / "other")
        shutil.copy(self.trial / "other/secure-boot.crt", self.trial / "root/mkosi.extra/usr/share/beonux/keys")
        self.git("commit", "--quiet", "--all", "--message=another certificate")
        self.git("push", "--quiet", str(self.trial / "github"), "main")
        self.tag("beonux-core v0.0.1")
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

"""scripts/sign_image.py: the tested image gets signatures and a certificate, and nothing else in it changes."""

import contextlib
import hashlib
import io
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_start_partition import SYSTEM, Tools, sign_image

IMAGE, DISC, PART, START = "beonux-v0.0.1.raw.xz", "beonux-v0.0.1.iso.xz", "beonux-v3_0.0.1.usr.0a1b.raw.zst", "beonux-v3_0.0.1.efi"


def digest(data):
    """The SHA-256 of these bytes."""
    return hashlib.sha256(data).hexdigest()


class Packed(Tools):
    """The same programs, and one that packs a disk."""

    def xz(self, words):
        """The bytes with a word before them, or without it again. The file it read is gone then."""
        source = Path(words[-1])
        data = source.read_bytes()
        source.unlink()
        if "-d" in words:
            source.with_suffix("").write_bytes(data.removeprefix(b"packed "))
        else:
            source.with_name(f"{source.name}.xz").write_bytes(b"packed " + data)


class SignImageTests(unittest.TestCase):
    """The files of one release in a folder."""

    def setUp(self):
        """An image, one partition for updates, the start file and their list."""
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.tools = Packed()
        self.enterContext(mock.patch.object(sign_image, "tool", self.tools.run))
        files = {IMAGE: b"packed disk", DISC: b"packed disk", PART: b"usr", START: b"system"}
        for name, data in files.items():
            (self.folder / name).write_bytes(data)
        self.write_list({name: digest(data) for name, data in files.items()})

    def write_list(self, digests):
        """The list as sha256sum writes it."""
        (self.folder / "SHA256SUMS").write_text("".join(f"{number}  {name}\n" for name, number in digests.items()), encoding="utf-8")

    def names(self):
        """What is in the folder."""
        return sorted(path.name for path in self.folder.iterdir())

    def run_it(self):
        """The program with a key and a certificate, and what it prints."""
        with mock.patch.object(sys, "argv", ["sign_image.py", str(self.folder), "my.key", "my.crt"]), \
                contextlib.redirect_stdout(io.StringIO()) as said:
            sign_image.main()
        return said.getvalue()

    def refuses(self, words):
        """It stops with these words, and every file is as it was."""
        before = {name: (self.folder / name).read_bytes() for name in self.names()}
        with self.assertRaisesRegex(SystemExit, words):
            self.run_it()
        self.assertEqual({name: (self.folder / name).read_bytes() for name in self.names()}, before)

    def test_every_start_program_is_signed_and_the_list_fits_again(self):
        """The certificate lies where a person finds it, and beside the image."""
        self.assertIn(START, self.run_it())
        self.assertEqual({name: data for name, data in self.tools.files.items() if name.startswith("::/EFI")},
                         {"::/EFI/BOOT/BOOTX64.EFI": b"menu signed", "::/EFI/systemd/systemd-bootx64.efi": b"menu signed",
                          SYSTEM: b"system signed"})
        self.assertEqual(self.tools.files["::/beonux-key/beonux.cer"], b"certificate")
        self.assertEqual((self.folder / START).read_bytes(), b"system signed")
        self.assertEqual((self.folder / DISC).read_bytes(), (self.folder / IMAGE).read_bytes())
        self.assertEqual((self.folder / PART).read_bytes(), b"usr")
        self.assertEqual(self.names(), sorted(["SHA256SUMS", IMAGE, DISC, START, PART, "beonux.cer"]))
        listed = dict(reversed(line.split("  ")) for line in (self.folder / "SHA256SUMS").read_text(encoding="utf-8").splitlines())
        self.assertEqual(listed, {name: digest((self.folder / name).read_bytes()) for name in self.names() if name != "SHA256SUMS"})

    def test_a_file_that_is_not_the_one_in_the_list_is_refused(self):
        """Somebody changed it after the tests."""
        (self.folder / START).write_bytes(b"another system")
        self.refuses(f"{START} is not the file in the list")

    def test_an_image_with_another_system_than_its_start_file_is_refused(self):
        """An update would bring something else than the USB stick."""
        (self.folder / START).write_bytes(b"other")
        self.write_list({IMAGE: digest(b"packed disk"), DISC: digest(b"packed disk"), START: digest(b"other")})
        self.refuses("The system in the image is not beonux")

    def test_a_list_without_an_image_or_with_two_is_refused(self):
        """There is nothing to choose from."""
        self.write_list({START: digest(b"system")})
        self.refuses("Expected one file .*raw.xz in the list, found 0")
        self.write_list({IMAGE: "1", "other.raw.xz": "2", START: "3"})
        self.refuses("found 2")
        self.write_list({IMAGE: "1", START: "3"})
        self.refuses("Expected one file .*iso.xz in the list, found 0")
        self.write_list({IMAGE: "1", DISC: "2", START: "3"})
        self.refuses(f"{DISC} holds something else than {IMAGE}")
        self.write_list({IMAGE: "1", DISC: "1", IMAGE.replace(".xz", ".zst"): "2", START: "3"})
        self.refuses("Another whole image would stay unsigned")

    def test_no_unsigned_program_stays_in_the_free_space(self):
        """It would make the download larger. The zeros fill exactly the room that is left, and go again."""
        seen = []
        with mock.patch.object(self.tools, "mdel", lambda words: seen.append(self.tools.files.pop(words[-1]))):
            self.run_it()
        self.assertEqual(seen, [bytes(5678)])
        self.assertNotIn("::/zeros", self.tools.files)

    def test_a_partition_that_hides_its_room_is_refused(self):
        """Another version of mtools may say it in other words."""
        self.tools.room = "nothing"
        self.refuses("does not say how much room it has")

    def test_a_disk_that_is_full_is_told_in_one_line(self):
        """Python says it with a page of its own code otherwise."""
        with mock.patch.object(sign_image.os, "link", side_effect=OSError("No space left on device")):
            self.refuses("Nothing was signed. No space left on device.")

    def test_a_program_in_a_strange_place_is_refused(self):
        """Nobody looked at it, so nobody signs it."""
        self.tools.files["::/tools/shell.efi"] = b"shell"
        self.refuses("Nobody expects a program here: .*shell.efi")

    def test_a_signature_that_does_not_fit_the_certificate_stops_everything(self):
        """The key and the certificate are not a pair."""
        with mock.patch.object(self.tools, "sbsign", lambda words: Path(words[-2]).write_bytes(b"signed by another")):
            self.refuses("Nothing was signed. sbverify: No signature")

    def test_the_program_explains_itself_when_called_wrongly(self):
        """It says how it is used."""
        with mock.patch.object(sys, "argv", ["sign_image.py"]), self.assertRaisesRegex(SystemExit, "usage: sign_image.py"):
            runpy.run_path(sign_image.__file__, run_name="__main__")


class NameTests(unittest.TestCase):
    """One name for the image, from the job that packs it to the person who writes it."""

    def test_the_image_for_a_stick_is_packed_as_the_writing_programs_unpack_it(self):
        """Fedora Media Writer 5.3.2 and balenaEtcher 2.1.12 write a .zst to the stick as it is."""
        root = Path(__file__).resolve().parents[1]
        job = (root / ".github/workflows/release.yml").read_text(encoding="utf-8")
        self.assertIn('xz -q -T0 -6 > "$stick"', job)
        self.assertIn('rm "${image%.manifest}.raw.zst"', job)
        names = "\n".join(line.strip() for line in job.splitlines() if line.strip().startswith("stick="))
        said = subprocess.run(["bash", "-c", f"image=beonux-v3_0.0.1.manifest\n{names}\necho $stick ${{stick%.raw.xz}}.iso.xz"], check=True, capture_output=True, text=True)
        self.assertEqual(said.stdout.split(), [IMAGE, DISC])
        self.assertIn('ln "$stick" "${stick%.raw.xz}.iso.xz"', job)
        self.assertIn(r"((raw|iso)\.xz|efi)", (root / "scripts/sign-release.sh").read_text(encoding="utf-8"))
        for page in ("LIVE-ISO.md", "VERIFYING.md"):
            text = (root / "docs" / page).read_text(encoding="utf-8")
            self.assertIn(IMAGE, text)
            self.assertIn(DISC, text)
            self.assertNotIn("v3_0.0.1.raw", text)


class ToolTests(unittest.TestCase):
    """The programs of the computer that signs."""

    def test_a_program_that_fails_ends_the_signing(self):
        """Its words come back when it works."""
        self.assertEqual(sign_image.tool("echo", Path("a")), "a\n")
        with self.assertRaises(subprocess.CalledProcessError):
            sign_image.tool("false")


if __name__ == "__main__":
    unittest.main()

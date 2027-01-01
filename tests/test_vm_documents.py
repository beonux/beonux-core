"""The image test of the PDF files that Preview must show: what it makes, and what it does not let pass."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_guest import Guest, vm_machine
from stand_in_vm import Clock, load

vm_documents = load("vm_documents")
vm_preview = sys.modules["vm_preview"]
Failure = vm_machine.Failure


class DocumentTests(unittest.TestCase):
    """A small system that shows every file, and files that say what they should."""

    def setUp(self):
        """No waiting, and an empty folder for the pictures."""
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        clock = Clock()
        for module in (vm_documents, vm_preview, vm_machine):
            self.enterContext(mock.patch.multiple(module, time=clock, PATIENCE=1))

    def guest(self, **broken):
        """A system of its own, whose answers to some commands are others."""
        guest = Guest(None, self.folder, self.folder)
        guest.broken = broken
        return guest

    def test_every_document_is_shown_and_goes_again(self):
        """Six files, one after the other, and a wrong password before the right one."""
        guest = self.guest()
        vm_documents.expect_documents(guest)
        self.assertEqual(list(dict.fromkeys(guest.shots)), [
            "preview-size-1", "preview-size-2", "preview-size-3", "preview-turned", "preview-many", "preview-asks", "preview-locked"])
        self.assertEqual(guest.keys.count(["end"]), 4)
        typed = "".join(keys[0] for keys in guest.keys if len(keys) == 1 and len(keys[0]) == 1)
        self.assertEqual(typed, "wrongbeonux")
        self.assertEqual([window["app_id"] for window in guest.windows], ["welcome"])
        self.assertEqual(len([command for command in guest.asked if command.startswith("rm /home/beonux/")]), 6)

    def test_each_document_command_must_work(self):
        """A system on which one of them fails is refused."""
        guest = self.guest()
        vm_documents.expect_documents(guest)
        for command in dict.fromkeys(guest.asked):
            with self.subTest(command=command[:90]), self.assertRaises(Failure):
                vm_documents.expect_documents(self.guest(**{command: (1, "broken")}))

    def test_a_page_that_is_not_turned_is_seen(self):
        """The colours are all there, and the wrong one stands above."""
        guest = self.guest()
        with mock.patch.object(guest, "drawn", lambda *_: self.upright()), \
                self.assertRaisesRegex(Failure, "turned.pdf should have blue above on the left, and has red"):
            vm_documents.expect_documents(guest)

    def upright(self):
        """What a screen shows that turns nothing."""
        guest = self.guest()
        guest.open_once("org.beonux.Preview")
        return guest.drawn(b"")

    def test_a_grey_screen_has_no_first_colour(self):
        """Nothing is above on the left then."""
        self.assertEqual(vm_documents.first_colour(self.guest().drawn(b"grey")), "none")

    def test_the_guest_can_be_given_a_thousand_pages(self):
        """Linux takes at most 128 KB for one word of a command."""
        guest = self.guest()
        many = {name: content for name, content, *_ in vm_documents.documents()}["many.pdf"]
        vm_preview.write(guest, "many.pdf", many)
        self.assertLess(len(guest.asked[0]), 1 << 16)
        self.assertGreater(len(many), 100_000)

    @unittest.skipUnless(shutil.which("pdftoppm"), "needs poppler")
    def test_the_documents_are_what_they_say(self):
        """poppler, which Preview uses, draws the last page of each with the right colour above."""
        files = [(name, content, above, []) for name, content, _, above in vm_documents.documents()]
        files.append(("locked.pdf", vm_documents.LOCKED.read_bytes(), "red", ["-upw", "beonux"]))
        for name, content, above, words in files:
            with self.subTest(name=name):
                (self.folder / name).write_bytes(content)
                last = {"many.pdf": 1000, "turned.pdf": 1, "locked.pdf": 1}.get(name, 3)
                subprocess.run(["pdftoppm", *words, "-png", "-r", "72", "-f", str(last), "-singlefile", name, "page"], cwd=self.folder, check=True)
                picture = (self.folder / "page.png").read_bytes()
                self.assertEqual((vm_preview.missing(picture), vm_documents.first_colour(picture)), ([], above))


if __name__ == "__main__":
    unittest.main()

"""A text file in the Notepad, on a stand-in and with faults."""
import json
import unittest

from test_vm_cases import Failure, WithGuest, vm_text


class TextTests(WithGuest):
    """The file opens in a window, takes a letter and is saved."""

    def test_a_text_file_opens_and_is_saved(self):
        """The window has its picture, and Save is asked for by key."""
        guest = self.guest()
        vm_text.expect_text_file(guest)
        self.assertEqual(set(guest.shots), {"text-file"})
        self.assertLess(guest.keys.index(["t"]), guest.keys.index(["ctrl", "s"]))

    def test_files_must_offer_the_editor_for_the_actual_document_types(self):
        """A missing association or another desktop entry is recorded by filename."""
        good = self.guest()
        vm_text.expect_text_handlers(good)
        report = json.loads((good.results / "text-handlers.json").read_text())
        self.assertEqual(set(report), set(vm_text.TEXT_FILES))
        self.assertEqual(report["style.css"]["type"], "text/css")
        report.pop("style.css")
        report["sample.sh"]["desktop"] = "other.desktop"
        wrong = self.guest("other", **{"file.query_default_handler": json.dumps(report)})
        with self.assertRaisesRegex(Failure, "sample.sh, style.css"):
            vm_text.expect_text_handlers(wrong)
        self.assertEqual(json.loads((wrong.results / "text-handlers.json").read_text()), report)

    def test_a_text_file_without_window_or_save_is_refused(self):
        """Each of the three waits must end well."""
        for number, (command, what) in enumerate({vm_text.SHOWN: "the window of the Notepad", "grep -q milk": "the saved text",
                                                  f"! {vm_text.SHOWN}": "the end of the Notepad"}.items()):
            with self.subTest(what), self.assertRaisesRegex(Failure, what):
                vm_text.expect_text_file(self.guest(f"guest-{number}", **{command: (1, "")}))


if __name__ == "__main__":
    unittest.main()

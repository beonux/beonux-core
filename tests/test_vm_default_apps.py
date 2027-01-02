# SPDX-FileCopyrightText: 2027 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
"""The six default-app choices in General are checked as the signed-in user."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_guest import DEFAULT_APPS
from stand_in_vm import load
from vm_choices import expect_visible_choices

vm_settings = load("vm_settings")


class DefaultAppRows(unittest.TestCase):
    """The default must be present in the chooser. A browser or mail app may still need installing."""

    def setUp(self):
        """Save the chooser report in a fresh result directory."""
        self.directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.guest = mock.Mock(results=self.directory)

    def check(self, rows):
        """Read the same structure as the GIO lookup on the image."""
        self.guest.run.return_value = json.dumps(rows)
        vm_settings.expect_defaults(self.guest)

    def test_the_image_saves_all_six_lookups(self):
        """The sign-in runner's artifact names the selected desktop entries and the choices."""
        self.check(DEFAULT_APPS)
        command = self.guest.run.call_args.args[0]
        self.assertIn("--machine=beonux@.host", command)
        self.assertEqual(command.split()[-6:], list(DEFAULT_APPS))
        self.assertEqual(json.loads((self.directory / "settings-default-apps.json").read_text()), DEFAULT_APPS)

    def test_missing_handlers_and_unlisted_defaults_are_reported_for_each_row(self):
        """A default which GIO can open can still be absent from the list shown in Settings."""
        for kind in DEFAULT_APPS:
            for row in ({"default": "test.desktop", "choices": [], "selected": None},
                        {"default": None, "choices": ["test.desktop"], "selected": None}):
                with self.subTest(kind=kind, row=row):
                    rows = {**DEFAULT_APPS, kind: row}
                    with self.assertRaisesRegex(vm_settings.Failure, kind):
                        self.check(rows)
                    self.assertEqual(json.loads((self.directory / "settings-default-apps.json").read_text()), rows)

    def test_the_four_bundled_handlers_are_required(self):
        """A clean account can open pictures, video, music and text files."""
        for kind in ("image/png", "video/mp4", "audio/mpeg", "text/plain"):
            with self.subTest(kind=kind), self.assertRaisesRegex(vm_settings.Failure, kind):
                self.check({**DEFAULT_APPS, kind: {"default": None, "choices": [], "selected": None}})

    def test_a_registered_editor_must_appear_in_the_settings_window(self):
        """An empty GTK control fails even when the registry lists the correct editor."""
        correct = {"Text editor": "Notepad", "Web browser": "No app is installed"}
        shown = {**correct, "Text editor": "No app is installed"}
        self.guest.run.return_value = json.dumps(shown)
        with self.assertRaisesRegex(vm_settings.Failure, "Text editor"):
            expect_visible_choices(self.guest, 37, correct)
        self.assertEqual(json.loads((self.directory / "settings-visible-apps.json").read_text()), shown)

    def test_visible_choices_follow_the_users_selected_handler(self):
        """The expected label follows the registered choice and may change with a new default."""
        expected = {"Text editor": "Neovim", "Mail app": "No app is installed"}
        self.guest.run.return_value = json.dumps(expected)
        expect_visible_choices(self.guest, 37, expected)
        self.guest.picture.assert_called_once_with("settings-default-apps")

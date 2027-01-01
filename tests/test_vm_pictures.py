"""The pictures for the website: every scene is taken in both looks and languages, and a missing one is named."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stand_in_guest import Guest, vm_machine
from stand_in_vm import SCRIPTS, Clock, load

test_vm = load("test-vm")
vm_pictures, vm_preview, vm_times, vm_video = (sys.modules[f"vm_{name}"] for name in ("pictures", "preview", "times", "video"))
Failure = vm_machine.Failure
ROOT = Path(SCRIPTS).parent
NAMES = {f"{scene.__name__}-{look}-{language}" for scene in vm_pictures.SCENES for look in ("dark", "light") for language in ("en", "fr")}


class Studio(Guest):
    """A computer on which each file and each page opens a window."""

    def model(self):
        """A new window each time, and all are gone when they are closed."""
        return ((r"gio open", lambda _: self.open_another()), (r"settings openWith| beonux-terminal$", lambda _: self.open_another()), *super().model())

    def open_another(self):
        """One more window."""
        self.windows.append(self.window(len(self.windows) + 2, f"app-{len(self.windows)}"))
        self.draw()


class PicturesTests(unittest.TestCase):
    """The scenes on a made-up computer."""

    def setUp(self):
        """A clock that does not wait, and a host with a graphics card."""
        self.clock = Clock()
        for module in (vm_machine, vm_pictures, vm_preview, vm_times, vm_video, test_vm):
            self.enterContext(mock.patch.multiple(module, time=self.clock, PATIENCE=1))
        self.enterContext(mock.patch.object(test_vm, "RENDER", Path("/dev/dri/renderD128")))

    def studio(self, broken=None):
        """A computer on which these commands fail."""
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        found = Studio(None, folder, folder)
        found.broken = broken or {}
        return found

    def taken(self, studio):
        """The pictures of scenes that were kept."""
        return {path.stem for path in studio.results.glob("*.png")} & NAMES

    def test_every_scene_is_kept_in_both_looks_and_languages(self):
        """The case signs in on the large screen, and nothing is missing."""
        studio = self.studio()
        test_vm.case_pictures(studio, None)
        self.assertEqual((studio.points, self.taken(studio)), (vm_pictures.SIZE, NAMES))
        self.assertEqual((studio.results / "missing").read_text(encoding="utf-8"), "")
        languages = [command.split("=")[1].split()[0] for command in studio.asked if "/etc/locale.conf" in command]
        self.assertEqual(languages, ["en_GB.UTF-8", "fr_FR.UTF-8"])

    def test_a_scene_that_does_not_come_up_is_named_and_the_others_go_on(self):
        """Also a picture of what was on the screen by then is not kept."""
        studio = self.studio({"control-center open": (1, "broken")})
        lost = {name for name in NAMES if name.startswith("controls-")}
        with self.assertRaisesRegex(Failure, f"4 of {len(NAMES)} pictures are missing"):
            vm_pictures.expect_pictures(studio, "correcthorse")
        self.assertEqual(self.taken(studio), NAMES - lost)
        told = (studio.results / "missing").read_text(encoding="utf-8").splitlines()
        self.assertEqual({line.partition(":")[0] for line in told}, lost)

    def test_a_scene_that_is_late_once_is_taken_again_and_written_down(self):
        """A window came too late once in sixty pictures. Whoever reads the results still learns of it."""
        studio, tries = self.studio(), []

        def late(_machine, _words):
            """The third window is missing the first time."""
            tries.append(1)
            if len(tries) == 1:
                raise Failure("there are 2 windows and not 3")

        words = vm_pictures.LANGUAGES["en"]
        self.assertIsNone(vm_pictures.take_twice(studio, late, words, "trip-dark-en"))
        self.assertEqual((studio.results / "again").read_text(encoding="utf-8"), "trip-dark-en: there are 2 windows and not 3\n")
        self.assertEqual(len(tries), 2)

    def test_a_screen_that_cannot_be_read_loses_only_its_scene(self):
        """The viewer raises errors of its own."""
        studio = self.studio()
        for reason in (RuntimeError("VNC socket closed"), OSError("gone"), Failure("Nothing was drawn")):
            with self.subTest(reason=reason), mock.patch.object(studio, "picture", side_effect=reason):
                words = vm_pictures.LANGUAGES["en"]
                self.assertEqual(vm_pictures.take(studio, vm_pictures.desktop, words, "one"), f"one: {reason}")

    def test_three_windows_share_the_screen(self):
        """All fit side by side, none is too narrow to read, and the first one is in use at the end."""
        studio = self.studio()
        with mock.patch.object(studio, "press") as press:
            vm_pictures.share_the_screen(studio, vm_pictures.SHARES)
        press.assert_not_called()
        orders = [order for command in studio.asked for order in re.findall(r"action (\S+(?: \d+%)?)", command)]
        wide = [f"set-column-width {share}%" for share in reversed(vm_pictures.SHARES)]
        self.assertEqual(orders, [wide[0], "focus-column-left", wide[1], "focus-column-left", wide[2]])
        self.assertTrue(min(vm_pictures.SHARES) >= 25 and sum(vm_pictures.SHARES) <= 97)

    def test_notepad_shows_one_tab_in_each_language(self):
        """A person who closed the empty note has one tab. The list of another language is not beside it."""
        for words in vm_pictures.LANGUAGES.values():
            held = json.loads(vm_pictures.one_tab(words))
            self.assertEqual([tab["filePath"] for tab in held["tabs"]], [f"/home/beonux/{words.list_name}"])
            self.assertFalse(held["tabs"][0]["isTemporary"])
        with mock.patch.object(vm_pictures, "write") as write, mock.patch.object(vm_pictures, "take_twice", return_value=None):
            vm_pictures.take_all(mock.Mock(), "fr")
        self.assertIn(mock.call(mock.ANY, ".local/state/dms/notepad-session.json", vm_pictures.one_tab(vm_pictures.LANGUAGES["fr"])), write.mock_calls)

    def test_the_search_is_one_phrase_and_the_photo_is_not_the_film(self):
        """The whole name finds only the app, and two pictures side by side on the website show two subjects."""
        studio = self.studio()
        words = vm_pictures.LANGUAGES["fr"]
        with mock.patch.object(vm_pictures, "hold"):
            for scene in (vm_pictures.launcher, vm_pictures.photo, vm_pictures.film):
                vm_pictures.clear(studio)
                scene(studio, words)
        self.assertTrue(any("openQuery 'paramètres système'" in command for command in studio.asked))
        self.assertTrue(any("Le-paon.jpg" in command for command in studio.asked))
        self.assertFalse(any("Sur-le-lac.jpg" in command for command in studio.asked))

    def test_the_bar_never_shows_the_hour_of_the_test(self):
        """The bar reads the clock when it starts and then each minute, so the clock is set before the sign-in."""
        studio = self.studio()
        order = mock.Mock()
        with mock.patch.object(vm_times, "sign_in", order.sign_in), mock.patch.object(vm_pictures, "set_clock", order.set_clock):
            vm_pictures.expect_pictures(studio, "correcthorse")
        self.assertEqual([call[0] for call in order.mock_calls], ["set_clock", "sign_in"] * 2)

    def test_the_players_leave_the_place_above_the_other_windows_by_the_key_of_the_image(self):
        """It is the last key of the scene, and the image has it."""
        studio, words = self.studio(), vm_pictures.LANGUAGES["en"]
        for scene in (vm_pictures.songs, vm_pictures.cinema):
            with self.subTest(scene=scene.__name__), mock.patch.object(vm_pictures, "hold"), mock.patch.object(studio, "press") as press:
                vm_pictures.clear(studio)
                scene(studio, words)
                self.assertEqual(press.call_args, mock.call("meta_l", "alt", "ret"))
        settings = (ROOT / "mkosi.extra/usr/share/beonux/niri/config.kdl").read_text(encoding="utf-8")
        self.assertRegex(settings, r"Mod\+Alt\+Return [^\n]*toggle-window-floating")

    def test_the_whole_screen_fits_into_a_picture(self):
        """QEMU gives no row below 2160 to a viewer, so the dock was missing on a screen of 2400."""
        self.assertLessEqual(vm_pictures.SIZE[1], 2160)
        self.assertEqual(vm_pictures.SIZE[0] * 10, vm_pictures.SIZE[1] * 16)

    def test_the_wide_screen_is_gone_before_the_next_scene(self):
        """Each look begins on the screen of a laptop, and only its last picture shows a wide one."""
        studio = self.studio()
        vm_pictures.expect_pictures(studio, "correcthorse")
        sizes = [command.split(" mode ")[1].split()[0] for command in studio.asked if " mode " in command]
        self.assertEqual(sizes, ["3456x2160", "3840x2160"] * 4)
        self.assertEqual((vm_pictures.SCENES[-1], vm_pictures.WIDE[1]), (vm_pictures.wide, 2160))

    def test_the_pointer_rests_at_the_lower_edge_in_every_picture(self):
        """Also on the wide screen, where the one place it had before is no edge."""
        studio, words, order = self.studio(), vm_pictures.LANGUAGES["en"], mock.Mock()
        with mock.patch.object(vm_pictures, "set_size", order.size), mock.patch.object(studio, "click", order.click):
            vm_pictures.take(studio, vm_pictures.desktop, words, "desktop")
            vm_pictures.take(studio, vm_pictures.wide, words, "wide")
        rest = mock.call.click(250, 1000)
        self.assertEqual(order.mock_calls, [rest, rest, mock.call.size(studio, vm_pictures.WIDE), rest])

    def test_the_photos_have_names_in_the_language_of_the_picture(self):
        """Also their folder, and every scene opens a photo that is there."""
        for language, folder in (("en", "Pictures"), ("fr", "Images")):
            words = vm_pictures.LANGUAGES[language]
            made = vm_pictures.make_photos(words)
            with self.subTest(language=language):
                self.assertEqual((words.folder, set(words.photos)), (folder, set(vm_pictures.ALBUMS)))
                for name, title in words.photos.items():
                    self.assertIn(f"{vm_pictures.PHOTOS}/{name}-light.jpg ~/{folder}/{title}.jpg", made)
        self.assertFalse(set(vm_pictures.LANGUAGES["en"].photos.values()) & set(vm_pictures.LANGUAGES["fr"].photos.values()))

    def test_the_samples_come_only_from_the_image(self):
        """Every album has its own photo and three songs, and no command asks the network."""
        studio = self.studio()
        vm_pictures.make_samples(studio)
        made = " ".join(studio.asked)
        self.assertNotRegex(made, "https?:|curl|wget")
        for name, (title, *songs) in vm_pictures.ALBUMS.items():
            self.assertIn(f"{vm_pictures.PHOTOS}/{name}-light.jpg", made)
            self.assertIn(title, made)
            self.assertEqual(len(songs), 3)
        self.assertEqual(made.count(".flac"), 18)

    def test_the_shell_can_read_every_line_that_makes_a_sample(self):
        """A quote too many would lose all songs."""
        lines = [*map(vm_pictures.make_photos, vm_pictures.LANGUAGES.values()), vm_pictures.make_film(),
                 *(vm_pictures.make_album(number, name, *words) for number, (name, words) in enumerate(vm_pictures.ALBUMS.items(), 1))]
        for line in lines:
            with self.subTest(line=line[:60]):
                subprocess.run(["bash", "-n", "-c", line], check=True)

    def test_the_plan_is_a_file_with_its_words_in_both_languages(self):
        """Signs beyond ASCII stand as numbers, and each page has a title and its hours."""
        for language, title, sign in (("en", b"(A weekend at the lake)", b"Supper"), ("fr", b"(Un week-end au lac)", b"D\\356ner")):
            made = vm_pictures.document([vm_pictures.sheet(*page) for page in vm_pictures.LANGUAGES[language].plan])
            with self.subTest(language=language):
                self.assertIn(title, made)
                self.assertIn(sign, made)
                self.assertIn(b"/Count 2", made)
                self.assertTrue(made.isascii())

    def test_no_job_waits_for_the_pictures(self):
        """The gate for a person needs the build and the promises, and the pictures cannot make a run red."""
        plan = (ROOT / ".github/workflows/build-release.yml").read_text(encoding="utf-8")
        job = plan.partition("\n  pictures:\n")[2].partition("\n  ready-for-a-person:")[0]
        self.assertIn("continue-on-error: true", job)
        self.assertIn("\n    needs: [build-images, test-images]\n", plan)
        self.assertNotRegex(plan, r"needs:.*pictures")

    def test_only_the_store_may_fail_in_a_green_run(self):
        """The case of the starts failed once, and the run was green all the same."""
        plan = (ROOT / ".github/workflows/build-release.yml").read_text(encoding="utf-8")
        job = plan.partition("\n  test-images:\n")[2].partition("\n  pictures:\n")[0]
        self.assertEqual(re.findall(r"continue-on-error: (.*)", job), ["${{ matrix.case == 'store' }}"])


if __name__ == "__main__":
    unittest.main()

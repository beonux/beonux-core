"""What a new account finds in its terminal, as scripts/write-new-account.sh writes it into the image."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = "usr/share/beonux/dotfiles/work"
# In place of the image's chezmoi: pack a folder, and note what it was asked.
CHROOT = """#!/usr/bin/env bash
root=$1; echo "$*" > "$ASKED"; tar --create --file "$root/${@: -1}" --directory "$MADE" .
"""


class TestNewAccount(unittest.TestCase):
    """The files are there, and nothing in them belongs to a person."""

    def setUp(self):
        """Make an image with an empty home for new accounts, and the files that chezmoi would write."""
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.skel, self.made = self.folder / "image/etc/skel", self.folder / "made"
        self.skel.mkdir(parents=True)
        (self.skel / ".bashrc").write_text("of the package bash\n", encoding="utf-8")
        for file in (".bashrc", ".config/zsh/.zshrc", ".config/fish/config.fish"):
            self.make(file, "alias ll='ls -l'\n")
        self.make(".config/bat/config", '--theme="TwoDark"\n--tabs=2\n')
        self.make(".zshenv", 'export WGETRC="$HOME/.config/wget/wgetrc"\nexport GEMRC=x\n')
        chroot = self.folder / "bin/chroot"
        chroot.parent.mkdir()
        chroot.write_text(CHROOT, encoding="utf-8")
        chroot.chmod(0o755)

    def make(self, file, text):
        """Let chezmoi write this file too."""
        (self.made / file).parent.mkdir(parents=True, exist_ok=True)
        (self.made / file).write_text(text, encoding="utf-8")

    def write(self):
        """Run the script on the image."""
        env = {"PATH": f"{self.folder / 'bin'}:{os.environ['PATH']}", "MADE": str(self.made), "ASKED": str(self.folder / "asked")}
        return subprocess.run(["bash", ROOT / "scripts/write-new-account.sh", self.folder / "image"], env=env, capture_output=True, text=True, check=False)

    def test_a_new_account_gets_the_files_of_the_beonux_profile(self):
        """They come from an empty home, and take the place of the file that bash brings."""
        done = self.write()
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertIn("alias ll", (self.skel / ".bashrc").read_text(encoding="utf-8"))
        self.assertEqual((self.folder / "image" / WORK / "chezmoi.toml").read_text(encoding="utf-8"), '[data]\nprofile = "beonux"\n')
        asked = (self.folder / "asked").read_text(encoding="utf-8")
        for part in ("env -i", f"HOME=/{WORK}/home", "--exclude scripts,externals"):
            self.assertIn(part, asked)

    def test_an_image_without_one_of_the_shells_files_is_refused(self):
        """An empty file would leave that shell bare."""
        self.make(".config/zsh/.zshrc", "")
        done = self.write()
        self.assertEqual(done.returncode, 1)
        self.assertIn("no .config/zsh/.zshrc", done.stderr)

    def test_two_lines_that_do_not_fit_beonux_are_changed(self):
        """The colours of "cat" are those of Terminal, and wget works. Once such a line is gone, the image says so."""
        self.assertEqual(self.write().returncode, 0)
        self.assertEqual((self.skel / ".config/bat/config").read_text(encoding="utf-8"), '--theme="ansi"\n--tabs=2\n')
        self.assertEqual((self.skel / ".zshenv").read_text(encoding="utf-8"), "\nexport GEMRC=x\n")
        self.assertEqual([found.name for found in self.skel.rglob("*.new")], [])
        self.make(".zshenv", "export GEMRC=x\n")
        done = self.write()
        self.assertEqual(done.returncode, 1)
        self.assertIn(".zshenv has no line", done.stderr)

    def test_an_image_with_something_personal_or_of_the_build_is_refused(self):
        """A file, an address and a folder of a person each stop it, and so does a folder of this build."""
        for file, text in ((".gitconfig", "x"), (".ssh/config", "x"), (".profile", "mail=somebody@gmail.com"), (".profile", "cd /Users/somebody"),
                           (".profile", "DOTFILES_DIR=/usr/share/beonux/dotfiles/defaults")):
            with self.subTest(file=file, text=text):
                self.make(file, text)
                done = self.write()
                self.assertEqual(done.returncode, 1)
                self.assertIn("A new account would get", done.stderr)
                self.setUp()

    def test_what_they_were_written_from_is_not_in_the_image(self):
        """Among it are templates for the owner's own computers."""
        removed = (ROOT / "mkosi.conf").read_text(encoding="utf-8").partition("RemoveFiles=")[2].partition("\n\n")[0].split()
        for folder in ("defaults", "work"):
            self.assertIn(f"/usr/share/beonux/dotfiles/{folder}", removed)


if __name__ == "__main__":
    unittest.main()

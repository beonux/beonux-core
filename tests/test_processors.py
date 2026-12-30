"""One image for Intel and AMD, one for Macs with an M chip: what differs stands apart."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARM = ROOT / "mkosi.profiles/arm64/sandbox"


def read(name):
    """The text of a file of this repository."""
    return (ROOT / name).read_text(encoding="utf-8")


def words(name):
    """Every package and option in a part of the configuration."""
    return set(re.findall(r"(?m)^ {4}([^\s#]+)$", read(name)))


class ProcessorsTests(unittest.TestCase):
    """Neither image gets what only the other one can use."""

    def test_the_shared_part_names_no_processor(self):
        """A package that one side lacks would stop its build."""
        shared = words("mkosi.conf")
        for part in ("x86-64", "arm64"):
            with self.subTest(part):
                self.assertFalse(shared & words(f"mkosi.conf.d/{part}.conf"))
                self.assertIn(f"\nArchitecture={part}\n", read(f"mkosi.conf.d/{part}.conf"))
        self.assertFalse([word for word in shared if re.search(r"cachyos|intel_|amd_pstate|ucode|asahi", word)])

    def test_each_side_has_one_kernel(self):
        """The start file is made from it."""
        self.assertIn("linux-cachyos", words("mkosi.conf.d/x86-64.conf"))
        self.assertIn("linux-asahi", words("mkosi.conf.d/arm64.conf"))

    def test_arm_packages_need_a_good_signature(self):
        """Their server speaks no HTTPS, so the signature is all that protects them."""
        config = (ARM / "etc/pacman.conf").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"(?m)^SigLevel.*", config), ["SigLevel    = Required DatabaseNever"])
        self.assertNotIn("TrustAll", config)

    def test_arm_trusts_five_known_keys_and_no_other(self):
        """Four of Arch Linux ARM, as its website lists them, and the one of asahi-alarm.

        The fourth signs the packages. It needs a line of its own: of the three signatures that vouch for it
        one uses SHA-1, which GnuPG refuses, and two are too few.
        """
        keys = ARM / "usr/share/pacman/keyrings"
        trusted = {line.split(":")[0] for name in ("archlinuxarm", "asahi-alarm") for line in (keys / f"{name}-trusted").read_text().split()}
        self.assertEqual(trusted, {
            "02922214DE8981D14DC2ACABBC704E86B823CD25", "9D22B7BB678DC056B1F7723CB55C5315DCD9EE1A",
            "69DD6C8FD314223E14362848BF7EEF7A9C6B5765", "12CE6799A94A3F1B5DDFFE88F576553597FB8FEB",
            "68B3537F39A313B3E574D06777193F152BDBE6A6",
        })
        self.assertEqual(len(list(keys.iterdir())), 4)

    def test_every_own_package_builds_for_both(self):
        """A recipe for one processor only would leave the other image without it."""
        for recipe in sorted(ROOT.glob("packages/*/PKGBUILD")):
            with self.subTest(recipe.parent.name):
                self.assertRegex(recipe.read_text(encoding="utf-8"), r"(?m)^arch=\(('any'|'x86_64' 'aarch64')\)$")


if __name__ == "__main__":
    unittest.main()

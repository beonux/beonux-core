"""Every key that a text names does what the text says: it is in the list of the window manager."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEYS = {"Super": "Mod", "Enter": "Return"}


def is_known(keys, config):
    """Whether these keys do something. Super with one letter belongs to the app unless the list has it."""
    parts = [KEYS.get(part, part) for part in keys.split(" + ")]
    if re.search(rf"(?m)^    {re.escape('+'.join(parts))} ", config):
        return True
    return len(parts) == 2 and parts[1] in "CVXZ" and "super-for-apps" in config


class TextKeysTests(unittest.TestCase):
    """The texts against config.kdl."""

    def test_each_key_of_a_text_is_in_the_list(self):
        """README and the documents, but not the plan, which tells the past."""
        config = (ROOT / "mkosi.extra/usr/share/beonux/niri/config.kdl").read_text(encoding="utf-8")
        texts = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
        found = [(text.name, keys) for text in texts if text.name != "IMPLEMENTATION-PLAN.md"
                 for keys in re.findall(r"\*\*((?:Super|Ctrl|Alt) \+ [^*]+)\*\*", text.read_text(encoding="utf-8"))]
        self.assertGreater(len(found), 5)
        for name, keys in found:
            with self.subTest(name, keys=keys):
                self.assertTrue(is_known(keys, config))

    def test_a_key_that_is_gone_is_found(self):
        """The control centre was at Super + A once, and Super + H put a window to the left."""
        self.assertFalse(is_known("Super + A", "    Mod+Alt+Space x\n    super-for-apps\n"))
        self.assertTrue(is_known("Super + Alt + Space", "    Mod+Alt+Space x\n"))
        self.assertTrue(is_known("Super + C", "    super-for-apps\n"))


if __name__ == "__main__":
    unittest.main()

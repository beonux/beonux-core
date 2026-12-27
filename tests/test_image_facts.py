#!/usr/bin/env python3
"""The facts of an image must show which apps have no dark drawing of their own."""

import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts/image-facts.py"
SPEC = importlib.util.spec_from_file_location("image_facts", SCRIPT)
FACTS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(FACTS)


class TestImageFacts(unittest.TestCase):
    """An inherited drawing counts, but it is named."""

    def test_an_inherited_dark_drawing_is_named(self) -> None:
        """One app has both drawings, one only the light one, one none."""
        with tempfile.TemporaryDirectory() as folder:
            usr = Path(folder)
            for theme, icon in (("beonux", "both"), ("beonux-dark", "both"), ("beonux", "light")):
                path = usr / "share/icons" / theme / "scalable/apps" / f"{icon}.svg"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("<svg/>", encoding="utf-8")
            for icon, facts in (("both", (False, True, True)), ("light", (True, True, True)),
                                ("none", (False, False, False))):
                with self.subTest(icon=icon):
                    self.assertEqual(FACTS.app(usr, "Files", icon, "Find files")[1:4], facts)


if __name__ == "__main__":
    unittest.main()

# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
"""The contrast figures in docs/DESIGN-SYSTEM.md are those of the colours that the desktop reads."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WHITE = "#FFFFFF"


def light(colour):
    """How much light a colour gives, as WCAG 2.2 counts it."""
    parts = [int(colour[place:place + 2], 16) / 255 for place in (1, 3, 5)]
    red, green, blue = (part / 12.92 if part <= 0.04045 else ((part + 0.055) / 1.055) ** 2.4 for part in parts)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast(one, other):
    """Between two colours, with one decimal place."""
    dark, bright = sorted((light(one), light(other)))
    return round((bright + 0.05) / (dark + 0.05), 1)


class DesignFigureTests(unittest.TestCase):
    """The line about contrast on cards."""

    def test_the_figures_on_cards_are_those_of_the_tokens(self):
        """Dusk first, then Porcelain. The darker accent of December left old figures behind."""
        tokens = json.loads((ROOT / "mkosi.extra/usr/share/beonux/theme/tokens.json").read_text(encoding="utf-8"))
        page = (ROOT / "docs/DESIGN-SYSTEM.md").read_text(encoding="utf-8")
        line = re.search(r"\*\*Contrast on cards.*", page)[0]
        looks = tokens["dark"], tokens["light"]
        for name, pair in (("text primary", ("text_primary", "surface_card")), ("text secondary", ("text_secondary", "surface_card")),
                           ("accent", ("accent", "surface_card")), ("white on the accent fill", (WHITE, "accent_fill"))):
            with self.subTest(name):
                wanted = " / ".join(f"{contrast(*(look.get(part, part) for part in pair))}:1" for look in looks)
                self.assertIn(f" {name} {wanted}", line)


if __name__ == "__main__":
    unittest.main()

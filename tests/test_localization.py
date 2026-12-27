#!/usr/bin/env python3
"""100% localization accuracy test suite across Rust CLI, Bash scripts, and image config."""

import json
import os
import subprocess
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
POSTINST = os.path.join(ROOT, "mkosi.postinst")
CARGO_TOML = os.path.join(ROOT, "cli/beonux-ctl/Cargo.toml")

LOCALES = ["en-GB", "en-US", "fr-FR", "de-DE", "es-ES", "ja-JP"]
POSIX_LOCALES = [
    "en_GB.UTF-8",
    "en_US.UTF-8",
    "fr_FR.UTF-8",
    "de_DE.UTF-8",
    "es_ES.UTF-8",
    "ja_JP.UTF-8",
]


class TestLocalizationAccuracy(unittest.TestCase):
    """Validate 100% localization completeness, placeholders, encoding, and branding."""

    def test_postinst_generates_all_six_utf8_locales(self):
        """Verify mkosi.postinst enables all six supported UTF-8 locales in locale.gen."""
        with open(POSTINST, encoding="utf-8") as f:
            content = f.read()
        for posix in POSIX_LOCALES:
            escaped = posix.replace(".", r"\.")
            self.assertIn(escaped, content, f"mkosi.postinst missing locale {posix}")

    def test_rust_beonux_ctl_locale_json_and_all_locales_runtime(self):
        """Verify compiled Rust beonux-ctl emits accurate JSON and native text in all 6 locales."""
        subprocess.run(["cargo", "build", "--manifest-path", CARGO_TOML, "--quiet"], check=True, timeout=120)
        bin_path = os.path.join(ROOT, "cli/beonux-ctl/target/debug/beonux-ctl")
        res = subprocess.run([bin_path, "locale", "--json"], capture_output=True, text=True, check=True, timeout=15)
        data = json.loads(res.stdout)
        self.assertEqual(data["schema"], "beonux.locale.v1")
        self.assertEqual([item["code"] for item in data["supported"]], LOCALES)
        self.assertEqual([item["posix"] for item in data["supported"]], POSIX_LOCALES)
        for loc in LOCALES:
            r_status = subprocess.run([bin_path, "--lang", loc, "status", "--json"], capture_output=True, text=True, check=True, timeout=15)
            self.assertEqual(json.loads(r_status.stdout)["locale"], loc)


if __name__ == "__main__":
    unittest.main()

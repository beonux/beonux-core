# SPDX-FileCopyrightText: 2026 Sebastien Rousseau and Beonux contributors
# SPDX-License-Identifier: MIT OR Apache-2.0
"""Printing works without a door to the network."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXTRA = ROOT / "mkosi.extra"


def settings(path):
    """The lines of a file that are not comments."""
    lines = (EXTRA / path).read_text(encoding="utf-8").splitlines()
    return [line.strip() for line in lines if line.strip() and not line.strip().startswith(("#", "//"))]


class PrintingTests(unittest.TestCase):
    """What the image says about printers."""

    def test_the_print_service_has_no_port(self):
        """It listens on its socket alone, has no web page and announces nothing."""
        lines = settings("etc/cups/cupsd.conf")
        listens = [line for line in lines if line.startswith(("Listen", "Port", "SSLListen", "SSLPort"))]
        self.assertEqual(listens, ["Listen /run/cups/cups.sock"])
        self.assertLessEqual({"Browsing No", "WebInterface No"}, set(lines))

    def test_only_an_administrator_changes_printers(self):
        """The group is the one of the first account, and the kernel says who asks."""
        self.assertLessEqual({"SystemGroup root wheel", "PeerCred on"}, set(settings("etc/cups/cups-files.conf")))
        policy = (EXTRA / "etc/cups/cupsd.conf").read_text(encoding="utf-8")
        change = policy[policy.index("<Limit CUPS-Add-Modify-Printer"):].split("</Limit>")[0]
        self.assertIn("Require user @SYSTEM", change)

    def test_nothing_else_listens_for_printers(self):
        """ipp-usb would start avahi, which listens on the network, so avahi's own units are blocked."""
        for unit in ("avahi-daemon.service", "avahi-daemon.socket"):
            self.assertEqual(str((EXTRA / "etc/systemd/system" / unit).readlink()), "/dev/null")
        lines = settings("etc/ipp-usb/ipp-usb.conf")
        self.assertLessEqual({"interface = loopback", "dns-sd = disable"}, set(lines))

    def test_the_firewall_opens_and_closes_with_the_search(self):
        """The chain is empty in the firewall itself, and the service empties it again however it ends."""
        firewall = settings("etc/nftables.conf")
        at = firewall.index("chain printers {")
        self.assertEqual(firewall[at + 1], "}")
        unit = settings("usr/lib/systemd/system/beonux-find-printers.service")
        self.assertIn("ExecStopPost=/usr/bin/nft -f /usr/share/beonux/printing/close.nft", unit)
        self.assertEqual(settings("usr/share/beonux/printing/close.nft"), ["flush chain inet filter printers"])
        self.assertTrue(any(line.startswith("ExecStart=/usr/bin/timeout 300 ") for line in unit))
        self.assertIn("disable-publishing=yes", settings("usr/share/beonux/printing/avahi.conf"))

    def test_apparmor_lets_the_search_read_its_settings(self):
        """The profile of avahi allows its own file in /etc and nothing else, so ours needs a rule."""
        unit = " ".join(settings("usr/lib/systemd/system/beonux-find-printers.service"))
        used = unit.split("avahi-daemon -s -f ")[1].split()[0]
        self.assertEqual(settings("etc/apparmor.d/local/usr.sbin.avahi-daemon"), [f"{used} r,"])

    def test_the_right_to_search_covers_one_service(self):
        """The rule names its unit, its verbs and the person at the computer."""
        rule = "\n".join(settings("usr/share/polkit-1/rules.d/50-beonux-printers.rules"))
        for part in ('=== "beonux-find-printers.service"', '["start", "stop"]', "subject.local", "subject.active",
                     'isInGroup("wheel")'):
            self.assertIn(part, rule)


if __name__ == "__main__":
    unittest.main()

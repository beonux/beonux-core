"""The check for quantum-safe keys passes on an image that has them, and names what lacks them."""

import base64
import subprocess
import unittest
from unittest import mock

from stand_in_vm import SCRIPTS, load

vm_quantum = load("vm_quantum")
FORM, KEY, SECRET, SEALED = b"form", b"k" * vm_quantum.KEY_BYTES, "ab" * 32, "cd" * 1088


class Image:
    """The answers of the image to the five questions."""

    def __init__(self, **other):
        """What it says, with some answers changed."""
        self.asked = []
        self.says = {"web": f"openssl {vm_quantum.TLS}\ncurl {vm_quantum.TLS}\n", "ssh": vm_quantum.SSH + "\n",
                     "public": base64.b64encode(FORM + KEY).decode(), "opened": SECRET, "sealed": f"{SEALED}\n{SECRET}"} | other

    def run(self, command, _seconds=30):
        """Tell the questions apart by what only they contain."""
        self.asked.append(command)
        marks = {"s_server": "web", "ssh-keygen": "ssh", "genpkey": "public", "-decap": "opened", "-encap": "sealed"}
        return self.says[next(name for mark, name in marks.items() if mark in command)]


def judge(command, **_):
    """Stands in for kyberlib, which finds the one secret of this test."""
    words = command[command.index("--") + 1:]
    answer = {"seal": f"{SEALED} {SECRET}", "key": KEY.hex(), "open": SECRET}[words[0]]
    return subprocess.CompletedProcess(command, 0, answer + "\n", "")


class Quantum(unittest.TestCase):
    """One answer at a time is wrong."""

    def check(self, **other):
        """Run the whole check on such an image."""
        image = Image(**other)
        with mock.patch.object(vm_quantum.subprocess, "run", judge):
            vm_quantum.expect_quantum_safe(image)
        return image

    def test_a_good_image_passes(self):
        """And OpenSSL gets the key of kyberlib in the form that it reads."""
        image = self.check()
        self.assertEqual(len(image.asked), 5)
        self.assertIn(base64.b64encode(FORM + KEY).decode(), image.asked[-1])

    def test_each_gap_in_quantum_safety_is_named(self):
        """An older exchange, no answer at all, and a secret that differs."""
        for other, words in (({"web": "openssl X25519\n"}, "web connection"), ({"web": ""}, "web connection"),
                             ({"web": f"openssl {vm_quantum.TLS}\ncurl x25519\n"}, "web connection"),
                             ({"ssh": "curve25519-sha256\n"}, "SSH"), ({"ssh": ""}, "SSH"),
                             ({"opened": "00" * 32}, "what kyberlib sealed"),
                             ({"sealed": f"{SEALED}\n{'00' * 32}"}, "what OpenSSL sealed")):
            with self.subTest(other), self.assertRaisesRegex(vm_quantum.Failure, words):
                self.check(**other)

    def test_the_judge_is_in_the_repository(self):
        """And its list of packages is fixed: kyberlib and the two that it needs."""
        lock = (SCRIPTS.parent / "tools/kyber-judge/Cargo.lock").read_text(encoding="utf-8")
        names = [line.split('"')[1] for line in lock.splitlines() if line.startswith("name = ")]
        self.assertEqual(names, ["kyber-judge", "kyberlib", "rand_core", "zeroize"])
        self.assertTrue(vm_quantum.JUDGE.is_file())

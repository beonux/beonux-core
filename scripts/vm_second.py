"""The two signatures of an update (D136): each one alone is not enough.

The second one is ML-DSA. The computer of the test may have an OpenSSL without
it, so the image itself makes the throwaway keys and signs.
"""
import base64
import hashlib
import re
from pathlib import Path

from vm_machine import Failure

KEYS = Path(__file__).resolve().parents[1] / "mkosi.extra/usr/share/beonux/keys"

RINGS = ("/etc/systemd/import-pubring.gpg", "/usr/lib/systemd/import-pubring.pgp")

ODD = "9.0.0-rc1"

TRUST = ("cd /run && umask 077 && openssl genpkey -algorithm ML-DSA-87 -out second-{0} 2>/dev/null && mkdir -p /etc/beonux && "
         "openssl pkey -in second-{0} -pubout -out /etc/beonux/update-key.pem")
SIGN = ("cd /run && echo {1} | base64 -d > second-list && openssl pkeyutl -sign -inkey second-{0} -rawin -in second-list "
        "-pkeyopt context-string:beonux-update -out second-signature && base64 -w0 second-signature")


def expect_owner_keys(machine):
    """The image trusts the two keys of the owner and no other, and says so in the form that each updater reads."""
    lines = (KEYS / "beonux-release.pub").read_text(encoding="utf-8").splitlines()
    ring = base64.b64decode("".join(line for line in lines if line and line[0] not in "-="))
    second = (KEYS / "update-key.pem").read_bytes()
    for data, path in ((ring, RINGS[0]), (ring, RINGS[1]), (second, "/usr/share/beonux/keys/update-key.pem")):
        machine.run(f"echo '{hashlib.sha256(data).hexdigest()}  {path}' | sha256sum --check --quiet")
    found = "find /etc/systemd /run/systemd /usr/lib/systemd /usr/local/lib/systemd -name 'import-pubring*' 2>/dev/null"
    machine.run(f"test \"$({found} | sort | xargs)\" = '{' '.join(RINGS)}'")


def expect_only_our_updater(machine):
    """Whoever is signed in may look for updates, and only beonux-upgrade installs one.

    The question comes from the account's own services, where the shell runs: a plain runuser belongs to no session and
    is refused. Nothing is released yet, so other errors are fine.
    """
    ask = ("systemd-run --quiet --pipe --wait --collect --user --machine=beonux@.host busctl call org.freedesktop.sysupdate1 "
           "/org/freedesktop/sysupdate1/target/host org.freedesktop.sysupdate1.Target {} 2>&1 || true")
    refused = re.compile("denied|authentication", re.IGNORECASE)
    answer = machine.run(ask.format("CheckNew"))
    if refused.search(answer):
        raise Failure(f"Looking for updates needs a password: {answer}")
    answer = machine.run(ask.format("Acquire st '' 0"))
    if not refused.search(answer):
        raise Failure(f"Another program than beonux-upgrade may install an update: {answer}")


def sign_again(machine, site, name):
    """Put the second signature on the list of files, with the key of this name."""
    words = base64.b64encode((site / "SHA256SUMS").read_bytes()).decode()
    (site / "SHA256SUMS.mldsa").write_bytes(base64.b64decode(machine.run(SIGN.format(name, words))))


def offer_signed(machine, release):
    """Offer an update that the machine accepts: it trusts both throwaway keys, and both signed."""
    release.offer(machine, release.sign("trusted"))
    machine.run(TRUST.format("trusted"))
    sign_again(machine, release.site, "trusted")


# A person reads one sentence, and the program of systemd writes its reason into the journal: only what came since counts.
TRY = ("at=$(journalctl -q -n 0 --show-cursor | sed -n 's/^-- cursor: //p'); beonux-update --try-once; status=$?; sleep 1; "
       "journalctl -q --no-pager -o cat -t beonux-update --after-cursor=\"$at\"; exit $status")


def expect_refused(machine, slots, signer, reason):
    """Nothing is installed, and the answer or the journal says why."""
    before = slots(machine)
    status, output = machine.try_run(TRY, 600)
    if status == 0 or slots(machine) != before:
        raise Failure(f"An update signed by {signer} was not refused:\n{output}")
    if reason not in output or "in the future" in output:
        raise Failure(f"The update was refused, but not for its signature:\n{output}")
    print(f"Refused an update signed by {signer}")


def add_odd_version(site, version):
    """Offer each file of this version under another one as well, and return the new names."""
    lines = (site / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    made = []
    for line in [line for line in lines if f"_{version}." in line]:
        digest, name = line.split("  ", 1)
        path = site / name.replace(f"_{version}.", f"_{ODD}.", 1)
        path.symlink_to((site / name).resolve())
        lines.append(f"{digest}  {path.name}")
        made.append(path)
    (site / "SHA256SUMS").write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")
    return made


def expect_two_signatures(machine, release, slots):
    """A stranger's first signature is refused, and a stranger's second one. Afterwards both are right."""
    for name in ("stranger", "trusted"):
        machine.run(TRUST.format(name))
    trusted = release.sign("trusted")
    release.sign("stranger")
    release.offer(machine, trusted)
    sign_again(machine, release.site, "trusted")
    expect_refused(machine, slots, "a stranger", "The signature of this update is not right.")
    release.offer(machine, release.sign("trusted-again"))
    sign_again(machine, release.site, "stranger")
    expect_refused(machine, slots, "a stranger the second time", "the second signature is not right: ")
    # The same files once more under a version that no release has: beonux-upgrade stops before any signature.
    names = (release.site / "SHA256SUMS").read_text(encoding="utf-8")
    odd = add_odd_version(release.site, release.version)
    release.offer(machine, release.sign("trusted-odd"))
    sign_again(machine, release.site, "stranger")
    expect_refused(machine, slots, "a stranger with an odd version", 'gave an unknown answer: {"available":"9.0.0-rc1"}')
    for path in odd:
        path.unlink()
    (release.site / "SHA256SUMS").write_text(names, encoding="utf-8")
    release.offer(machine, release.sign("trusted-at-last"))
    sign_again(machine, release.site, "trusted")

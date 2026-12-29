"""The two signatures of an update (D136): each one alone is not enough.

The second one is ML-DSA. The computer of the test may have an OpenSSL without
it, so the image itself makes the throwaway keys and signs.
"""
import base64

from vm_machine import Failure

TRUST = ("cd /run && umask 077 && openssl genpkey -algorithm ML-DSA-65 -out second-{0} 2>/dev/null && mkdir -p /etc/beonux && "
         "openssl pkey -in second-{0} -pubout -out /etc/beonux/update-key.pem")
SIGN = ("cd /run && echo {1} | base64 -d > second-list && openssl pkeyutl -sign -inkey second-{0} -rawin -in second-list "
        "-pkeyopt context-string:beonux-update -out second-signature && base64 -w0 second-signature")


def sign_again(machine, site, name):
    """Put the second signature on the list of files, with the key of this name."""
    words = base64.b64encode((site / "SHA256SUMS").read_bytes()).decode()
    (site / "SHA256SUMS.mldsa").write_bytes(base64.b64decode(machine.run(SIGN.format(name, words))))


def expect_refused(machine, slots, signer, reason):
    """Nothing is installed, and the answer says why."""
    before = slots(machine)
    status, output = machine.try_run("beonux-update --try-once", 600)
    if status == 0 or slots(machine) != before:
        raise Failure(f"An update signed by {signer} was not refused:\n{output}")
    if reason not in output or "in the future" in output:
        raise Failure(f"The update was refused, but not for its signature:\n{output}")
    print(f"Refused an update signed by {signer}")


def expect_two_signatures(machine, release, slots):
    """A stranger's first signature is refused, and a stranger's second one. Afterwards both are right."""
    for name in ("stranger", "trusted"):
        machine.run(TRUST.format(name))
    trusted = release.sign("trusted")
    release.sign("stranger")
    release.offer(machine, trusted)
    sign_again(machine, release.site, "trusted")
    expect_refused(machine, slots, "a stranger", "No public key")
    release.offer(machine, release.sign("trusted-again"))
    sign_again(machine, release.site, "stranger")
    expect_refused(machine, slots, "a stranger the second time", "The second signature of this update is not right.")
    sign_again(machine, release.site, "trusted")

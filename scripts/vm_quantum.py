"""Whether what is recorded on the way today stays closed to a later quantum computer (D136).

SSH and TLS talk to a server on the same computer, so the test depends on
nobody's server. Then kyberlib, which was written apart from OpenSSL, agrees on
two secrets with the OpenSSL of the image. Both follow FIPS 203 or they differ.
"""
import base64
import os
import subprocess
from pathlib import Path

from vm_machine import Failure

TLS, SSH = "X25519MLKEM768", "mlkem768x25519-sha256"
JUDGE = Path(__file__).resolve().parents[1] / "tools/kyber-judge/Cargo.toml"
HERE = "d=$(mktemp -d) && cd $d && trap 'kill $(jobs -p) 2>/dev/null; rm -r $d' EXIT && "
WEB = ("(" + HERE + "openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -subj /CN=localhost "
       "-days 2 -keyout key -out cert 2>/dev/null && "
       "{ openssl s_server -accept 127.0.0.1:8443 -key key -cert cert -quiet >/dev/null 2>&1 & } && sleep 2 && "
       "openssl s_client -connect 127.0.0.1:8443 </dev/null 2>/dev/null | sed -n 's/^Negotiated TLS1.3 group: /openssl /p'; "
       "curl -sv -m 3 --cacert cert --resolve localhost:8443:127.0.0.1 https://localhost:8443/ 2>&1 | "
       "sed -nE 's|^.*SSL connection using [^/]*/ [^/]* / ([^ ]+) /.*|curl \\1|p')")
SHELL = ("(" + HERE + "ssh-keygen -q -t ed25519 -N '' -f key && "
         "{ $(command -v sshd) -D -f /dev/null -h $d/key -o ListenAddress=127.0.0.1 -p 2222 -o PidFile=none "
         ">/dev/null 2>&1 & } && sleep 2 && "
         "ssh -v -p 2222 -o BatchMode=yes -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null 127.0.0.1 true 2>&1 | "
         "sed -n 's/^debug1: kex: algorithm: //p' | tr -d '\\r')")
# OpenSSL opens what kyberlib sealed: first a key of the image, then the secret that it finds.
MAKE = "openssl genpkey -algorithm ML-KEM-768 -out /run/kem 2>/dev/null && openssl pkey -in /run/kem -pubout -outform DER | base64 -w0"
OPEN = "openssl pkeyutl -decap -inkey /run/kem -in <(echo {} | base64 -d) -secret /run/kem-secret && od -An -v -tx1 /run/kem-secret | tr -d ' \\n'; rm /run/kem*"
# kyberlib opens what OpenSSL sealed.
SEAL = ("openssl pkeyutl -encap -pubin -keyform DER -inkey <(echo {} | base64 -d) -secret /run/kem-secret -out /run/kem-sealed && "
        "od -An -v -tx1 /run/kem-sealed | tr -d ' \\n' && echo && od -An -v -tx1 /run/kem-secret | tr -d ' \\n'; rm /run/kem*")
KEY_BYTES = 1184


def judge(*words):
    """Ask kyberlib, and return the words of its answer."""
    command = ["cargo", "run", "--quiet", "--locked", "--manifest-path", str(JUDGE), "--", *words]
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout.split()


def encoded(data):
    """Bytes as a word for the shell."""
    return base64.b64encode(data).decode()


def expect_same_secret(machine):
    """OpenSSL opens what kyberlib sealed, and kyberlib what OpenSSL sealed."""
    public = base64.b64decode(machine.run(MAKE))
    form, key = public[:-KEY_BYTES], public[-KEY_BYTES:]
    sealed, secret = judge("seal", key.hex(), os.urandom(32).hex())
    if machine.run(OPEN.format(encoded(bytes.fromhex(sealed)))).strip() != secret:
        raise Failure("The image's OpenSSL finds another secret than kyberlib in what kyberlib sealed")
    seed = os.urandom(64).hex()
    mine = bytes.fromhex(judge("key", seed)[0])
    sealed, secret = machine.run(SEAL.format(encoded(form + mine))).split()
    if judge("open", seed, sealed) != [secret]:
        raise Failure("kyberlib finds another secret than the image's OpenSSL in what OpenSSL sealed")


def expect_quantum_safe(machine):
    """A web connection of OpenSSL, one of curl and one over SSH join ML-KEM-768 with X25519. Each has both ends in the image."""
    found = machine.run(WEB).splitlines()
    if found != [f"openssl {TLS}", f"curl {TLS}"]:
        raise Failure(f"A web connection agreed on its keys without ML-KEM: {found}")
    found = machine.run(SHELL).split()
    if found != [SSH]:
        raise Failure(f"SSH agreed on its keys without ML-KEM: {found}")
    expect_same_secret(machine)

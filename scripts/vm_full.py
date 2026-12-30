"""How the desktop feels when the memory is full, with our reserve and with that of the kernel.

Our setting keeps more memory free, which counts as used. It is worth that only if the computer waits less.
"""
import base64

from vm_memory import ITS_OWN, RESERVE

# Runs inside. One process fills more than the memory that is left, half of it easy to compress, and writes to it all the
# time. The other is a program that a person looks at: it wakes every 5 ms, reads a little of its own, and notes how late it is.
FILL = """
import os, random, sys, time
def counts():
    stat = dict(line.split() for line in open("/proc/vmstat"))
    stall = open("/proc/pressure/memory").readline().rpartition("=")[2]
    return sum(int(stat[name]) for name in stat if name.startswith("allocstall")), int(stall) / 1000
free = next(int(line.split()[1]) for line in open("/proc/meminfo") if line.startswith("MemAvailable")) * 1024
own = bytearray(os.urandom(32 << 20))
direct, stalled = counts()
child = os.fork()
if child == 0:
    piece, held = (os.urandom(2048) + bytes(2048)) * 256, []
    while True:
        if len(held) << 20 < free * 1.15:
            held.append(bytearray(piece))
        block = random.choice(held)
        for page in range(0, 1 << 20, 4096):
            block[page] = 1
late, end = [], time.monotonic() + SECONDS
while time.monotonic() < end:
    begin = time.monotonic()
    time.sleep(0.005)
    for _ in range(8):
        own[random.randrange(len(own))]
    late.append((time.monotonic() - begin) * 1000 - 5)
alive = os.waitpid(child, os.WNOHANG) == (0, 0)
os.kill(child, 9) if alive else None
after = counts()
late.sort()
print(round(late[len(late) // 100 * 99], 1), round(late[-1], 1), after[0] - direct, round(after[1] - stalled), int(alive))
"""
SECONDS = 20
HEAD = ("setting", "99 of 100 wakes late by at most, ms", "the latest, ms", "times a program had to clear memory itself",
        "ms in which one waited for memory", "the full program lived")


def full(machine):
    """A table with four rounds of each setting, in an order that favours none. Ours is put back."""
    ours = machine.run(f"sysctl -n {RESERVE}").strip()
    code = base64.b64encode(FILL.replace("SECONDS", str(SECONDS)).encode()).decode()
    rows = [HEAD]
    for value in (ours, ITS_OWN, ITS_OWN, ours) * 2:
        said = machine.run(f"sysctl -qw {RESERVE}={value} && python3 -c \"$(echo {code} | base64 -d)\"", 120)
        rows.append((str(value), *said.split()))
    machine.run(f"sysctl -qw {RESERVE}={ours}")
    (machine.results / "memory-full.tsv").write_text("".join("\t".join(row) + "\n" for row in rows), encoding="utf-8")

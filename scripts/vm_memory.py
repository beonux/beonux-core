"""Where the memory of an idle desktop goes, in MB.

PSS is the memory of a program and its share of what it uses together with
others, so the numbers can be added up.
"""

from vm_machine import Failure

# One line for each program: its PSS in KiB and its name. Then the parts that belong to no program.
# A program may end while it is read. The shell complains about that itself, so the whole loop is kept quiet.
ASK = ("for p in /proc/[0-9]*; do n=$(tr '\\0' ' ' < $p/cmdline 2>/dev/null); s=$(sed -n 's/^Pss: *//p' $p/smaps_rollup 2>/dev/null); "
       "[[ -z $n || -z $s ]] || echo ${s% kB} ${n%% *}; done 2>/dev/null; "
       "sed -nE 's/^(Shmem|Slab|KernelStack|PageTables|Zswap|Percpu): *([0-9]+) kB/\\2 kernel:\\1/p' /proc/meminfo")
SHOWN = 25
# What fills the desktop and the kernel's part: for each process of the shell its command and the kinds of its memory, then
# the kernel's largest stores, the files that live in memory, and how many pages the kernel keeps free (one is 4 KiB).
INSIDE = ("for p in $(pgrep -f '^([^ ]*/)?dms( |$)'); do echo \"== $(tr '\\0' ' ' < /proc/$p/cmdline)\"; "
          "grep -E '^(Pss|Pss_Anon|Pss_File|Pss_Shmem|Private_Dirty):' /proc/$p/smaps_rollup; "
          "awk '/^[0-9a-f]+-[0-9a-f]+ /{n=$6; if (n == \"\") n=\"[anon]\"} /^Pss:/{s[n]+=$2} END{for (n in s) print s[n], n}' /proc/$p/smaps "
          "| sort -rn | sed -n 1,20p; done; echo '== kernel'; slabtop -o -s c | sed -n 1,20p; "
          "grep -E '^(SReclaimable|SUnreclaim|Shmem|KReclaimable|MemFree|MemAvailable):' /proc/meminfo; "
          "echo '== files in memory'; du -xsm /run /run/user/* /dev/shm /tmp 2>/dev/null; "
          "echo '== kept free'; awk '/^Node|high /' /proc/zoneinfo")
# Homes that can be carried away are not in 0.0.1, a person brings an SSH agent, and the portal of GTK answers for that of GNOME.
UNUSED = ("systemd-homed", "systemd-nsresource", "gcr-ssh-agent", "xdg-desktop-portal-gnome")


# How much more the kernel keeps free than it does by itself, by one setting of ours: what counts as used with each value.
RESERVE = "vm.watermark_scale_factor"
ITS_OWN = 10


def reserve(machine):
    """What counts as used with our reserve and with that of the kernel, in MB, one right after the other. Ours is put back."""
    ours = machine.run(f"sysctl -n {RESERVE}").strip()
    lines = []
    for value in (ours, ITS_OWN, ours):
        used = machine.run(f"sysctl -qw {RESERVE}={value} && free -m | awk '/^Mem:/{{print $3}}'").strip()
        lines.append(f"{used} MB used with {RESERVE} = {value}")
    return "\n".join(lines) + "\n"


def by_program(said):
    """The total of each program, the largest first, as pairs of MB and a name, with the MB of each when it has several processes."""
    totals = {}
    for line in said.splitlines():
        size, path = line.split(maxsplit=1)
        name = path.rsplit("/", 1)[-1]
        totals.setdefault(name, []).append(int(size))
    rows = [(round(sum(sizes) / 1024, 1), name if len(sizes) == 1 else
             f"{name} ×{len(sizes)}: {', '.join(f'{size / 1024:.1f}' for size in sorted(sizes, reverse=True))}")
            for name, sizes in totals.items()]
    return sorted(rows, reverse=True)


def report(machine):
    """Print the largest and keep the whole list with the results."""
    free = f"Memory with an idle desktop: {machine.run('free -m | sed -n 2p')}"
    print(free, flush=True)
    programs = by_program(machine.run(ASK))
    lines = [free] + [f"{size:8} MB  {name}" for size, name in programs]
    (machine.results / "memory").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (machine.results / "memory-inside").write_text(machine.run(INSIDE) + "\n", encoding="utf-8")
    (machine.results / "memory-reserve").write_text(reserve(machine), encoding="utf-8")
    print("\n".join(lines[1:SHOWN]), flush=True)
    if unused := [name for _, name in programs if name.startswith(UNUSED)]:
        raise Failure(f"Nobody uses these programs, and they run: {', '.join(unused)}")

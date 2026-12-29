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


def by_program(said):
    """The total of each program, the largest first, as pairs of MB and a name with the number of its processes."""
    totals = {}
    for line in said.splitlines():
        size, path = line.split(maxsplit=1)
        name = path.rsplit("/", 1)[-1]
        total, count = totals.get(name, (0, 0))
        totals[name] = (total + int(size), count + 1)
    rows = [(round(total / 1024, 1), f"{name} ×{count}" if count > 1 else name) for name, (total, count) in totals.items()]
    return sorted(rows, reverse=True)


def report(machine):
    """Print the largest and keep the whole list with the results."""
    free = f"Memory with an idle desktop: {machine.run('free -m | sed -n 2p')}"
    print(free, flush=True)
    programs = by_program(machine.run(ASK))
    # Homes that can be carried away are not in 0.0.1, and their services are switched off.
    if unused := [name for _, name in programs if name.startswith(("systemd-homed", "systemd-nsresource"))]:
        raise Failure(f"Nobody uses these programs, and they run: {', '.join(unused)}")
    lines = [free] + [f"{size:8} MB  {name}" for size, name in programs]
    (machine.results / "memory").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[1:SHOWN]), flush=True)

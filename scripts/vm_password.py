"""Whether only a wrong password counts as one.

Five of them lock the account for a while. A question that is closed without an
answer once counted too, so five closed windows locked a person out.
"""
from vm_machine import Failure

# Questions are asked on a terminal of their own. It ends with Control+D, which sudo takes as no answer.
ASK = "runuser -u beonux -- script -qec 'sudo -K; sudo true' /dev/null"
CLOSED = f"for i in 1 2 3 4 5; do sleep 2 | {ASK}; done; true"
MISTAKE = f"(sleep 2; echo wrong; sleep 6) | {ASK}; true"
ENTRIES = "faillock --user beonux | grep -cE '^[0-9]{4}-'; true"


def expect_fair_count(machine):
    """Close five questions, then give one wrong password. Leave the count as it was at the start."""
    machine.run("faillock --user beonux --reset")
    for what, command, right in ("five closed questions", CLOSED, 0), ("one wrong password", MISTAKE, 1):
        said = machine.run(command, 60)
        if "assword" not in said:
            raise Failure(f"Nobody asked for a password: {said}")
        counted = int(machine.run(ENTRIES))
        if counted != right:
            raise Failure(f"After {what}, {counted} wrong passwords are counted instead of {right}")
    machine.run("faillock --user beonux --reset")

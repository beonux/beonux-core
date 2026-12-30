"""Whether only a wrong password counts as one.

Five of them lock the account for a while. A question that is closed without an
answer once counted too, so five closed windows locked a person out.
"""
from vm_machine import Failure

# Questions are asked on a terminal of their own. It ends with Control+D, which sudo takes as no answer. sudo
# forgets what was typed before its question, so an answer waits until the question is there.
SEEN = "/tmp/asked"
ASK = f"runuser -u beonux -- script -qfec 'sudo -K; sudo true' {SEEN}"


def asked(times):
    """Wait until the password was asked for so many `times`, for 20 seconds at most."""
    count = f"$(grep -o assword {SEEN} 2>/dev/null | wc -l)"
    return f"for t in $(seq 100); do [ {count} -ge {times} ] && break; sleep 0.2; done"


# One line for each question that was really there. What sudo says when it gives up has the word, and no colon after it.
HEARD = f"grep -qE 'assword[^:]*:' {SEEN} && echo A question was heard"
CLOSED = f"for i in 1 2 3 4 5; do rm -f {SEEN}; ({asked(1)}) | {ASK}; {HEARD}; done; true"
MISTAKE = f"rm -f {SEEN}; ({asked(1)}; echo wrong; {asked(2)}) | {ASK}; {HEARD}; true"
ENTRIES = "faillock --user beonux | grep -cE '^[0-9]{4}-'; true"


def expect_fair_count(machine):
    """Close five questions, then give one wrong password. Leave the count as it was at the start."""
    machine.run("faillock --user beonux --reset")
    for what, command, questions, right in ("five closed questions", CLOSED, 5, 0), ("one wrong password", MISTAKE, 1, 1):
        said = machine.run(command, 60)
        heard = said.count("A question was heard")
        if heard != questions:
            raise Failure(f"The password was asked for {heard} times instead of {questions}: {said}")
        counted = int(machine.run(ENTRIES))
        if counted != right:
            raise Failure(f"After {what}, {counted} wrong passwords are counted instead of {right}")
    machine.run("faillock --user beonux --reset")

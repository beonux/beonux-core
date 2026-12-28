# Changelog

All notable changes to this project will be documented in this file.

## [0.0.1] - Unreleased

- The installer writes the disk in a unit of the system. Closing its window, or a terminal that fails, left half a system on the disk and said nothing. A dot every three seconds shows that it works.
- The installer says the truth when it is stopped: that nothing was changed, or that Beonux is installed and the recovery key was not confirmed.
- The launcher shows the first apps that a person installs without starting again.
- A held key repeats after 400 ms, no longer 250.
- Nothing stops the installer while it writes the disk: Control and C left a half-written disk and no word about it. Before that, its window says that nothing was changed. Its lines break between words, and its French is whole.
- Start sooner: the first stage leaves out 19,829 files of documentation that were unpacked at every start, and the rules of AppArmor are translated once and then kept.
- Write the name Beonux one way in every page, and check it with the other tests.
- In the terminal a command with options, such as `cat -v`, `ps aux` or `find . -name`, runs the program that it names. The modern tools, which do not know those options, answer the plain commands.
- Make lines, buttons and menus of GTK apps large enough for a finger on a computer with a touch screen.
- Measure every Python script, also the ones that a test starts, and run each of their lines in a test. The scripts that test the image are run against a stand-in for QEMU.

# Changelog

All notable changes to this project will be documented in this file.

## [0.0.1] - Unreleased

- `beonux-ctl` is one program, in Rust. It says "unknown" where it could not look, and its updates check both signatures. The shell script is gone.
- On a touch screen, buttons that an app made taller keep their height.
- A new version that did not start well is remembered: Beonux says which one it was, does not offer it again, and offers the one after it.
- When the desktop stops five times in two minutes, a window says so and offers to start it again, to go back to the version before or to restart the computer. It was started again for ever.
- The sign-in test of the image opens the list of everyone whose work is in Beonux, and proves that it heard which names the system looks up. An empty list could have meant that nobody listened.
- Nobody on the internet is asked where the computer is. The weather and the evening colours take the city of the time zone.
- The keys for the light of the keyboard work, also on the lock screen. Nothing was bound to them. Not tried on a real keyboard yet.
- The image proves that the notepad takes letters at once when it opens.
- Everything in Beonux comes with its licence, also the libraries inside our own programs: each package, library and wallpaper is listed with the text that a person can read without a network. An image with one text missing is not built.
- System Settings has a page About: everyone whose work is in Beonux, with the whole text of every licence, without a network. An image with one text missing is not built.
- The licences of xz, systemd and others are in the image. They were links into manuals that the image leaves out.
- An update needs two signatures: OpenPGP, and ML-DSA, which a quantum computer cannot forge. With a wrong one nothing is installed, and the window for updates says why.
- Passkeys: on a computer with a security chip (TPM 2.0), Beonux keeps passkeys for websites itself. System Settings shows and erases them.
- Windows that ask for a password stay out of shared screens and of pictures of the screen, always.
- Wi-Fi and Bluetooth on Macs with a T2 chip: a script copies the files they need from your own macOS to the USB key ([guide](docs/MAC.md)). Not tried on such a Mac yet.
- Windows that ask for a password are never seen by others while you share the screen.
- Tab reaches every control of System Settings, and the sign-in test of the image looks at that.
- 0.0.1 has no date any more: it comes out when everything in the plan is ready.
- A check on GitHub holds the French texts to the words and the style of [beonux-i18n](https://github.com/beonux/beonux-i18n).
- The tests of the image want keys that a quantum computer cannot open later, for SSH and web connections, and compare OpenSSL with [kyberlib](https://github.com/sebastienrousseau/kyberlib).
- Preview is new: it opens pictures, also the photos of phones (HEIC), and PDF files, says what they are, and prints them. Papers stays for forms.
- Six new wallpapers come with the system: Balloon, Peak, Peacock, Golden light, Boat and Jetty, each for dark and light. The Wallpaper page of System Settings shows them. Dusk and Porcelain stay the standard pair.
- Return in an empty password field sends nothing. It counted as a wrong password, and five of them locked the account for ten minutes.
- Tests read every settings file of the image, and hold the firewall, the kernel's protection and the choice of keys for SSH. They used to check copies in another repository.
- At the sign-in screen Tab goes round every button with one account too, and Escape leads from the field for a name back to the list of people.
- The list of people at the sign-in screen works by keyboard: the arrows, Return and Escape. Tab reaches it after the password and the keyboard button, Shift and Tab at once. Its last row is 44 high, enough for a finger.
- A laptop on battery turns its screen off after 5 minutes and sleeps after 15. Both were "Never".
- Files no longer offers "Search Everywhere", which found nothing. Searching inside a folder stays.
- Every colour of the terminal can be read, in both looks: 7 to 1 on its ground. The prompt had the colours of the dark look on the light one. The text editor's default colours reach it too; a colour scheme that a person chose stays.
- The installer takes a "yes" for a yes when it asks whether the letters came out right, and says when it asks again.
- The assistant knows more ways to ask what Beonux sends over the internet.
- A tap on an app in the launcher starts it. It opened the menu of the right button.
- The keyboard of the screen no longer rises into a picture of the screen.
- System Settings says which keyboard the sign-in screen keeps when the password question is closed, and a search in a long list says when nothing matches.
- Hold half as much memory in the window manager after signing in again: large pages of memory only where a program asks for them.
- What lies behind the bar, the Dock and the menus is soft, like frosted glass.
- The installer asks for the password itself, in English or French, and sudo adds no words of its own. After three wrong ones it says that nothing was changed.
- The window that asks for a file starts in the home folder, and has larger lines and buttons on a computer with a touch screen.
- The control centre has a tile for a picture of the screen, and every tile says its name.
- The installer says when Beonux is on a disk already and its recovery key was not confirmed. Stopping it at the password no longer says that Beonux is installed.
- What is typed right after Super and Space reaches the launcher. The first letters went to the window in use.
- The launcher knows the assistant. The image had it in a folder where the shell did not look; the test of the image asks for it now.
- Super with S, Z, A, F and X reaches the text editor and nothing else in the terminal, where it would paste, scroll or move a window.
- With more than one person the sign-in screen names who signs in, and a touch on the name chooses someone else. Its box for an automatic sign-in, which did nothing, is gone.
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

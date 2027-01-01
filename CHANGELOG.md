# Changelog

All notable changes to this project will be documented in this file.

## [0.0.1] - Unreleased

### Highlights

- **A system that repairs itself**: an update goes beside the running system. If the new one does not start well, the computer goes back by itself.
- **Your files are yours**: the installer encrypts the disk, nothing waits for connections from outside, and no account is needed.
- **Made as one**: the desktop, the window manager and nine apps are ours, in English and French, for mouse, keys and touch.
- **An early version**: so far it was tried in virtual computers. Please do not rely on it as your only computer.

### Changes

- `dot ai install` knows its versions again. The image had left out the file that holds them, so nothing was installed.
- Terminal and System Settings open after a second at most when another part of the desktop does not answer.
- The installer throws away what was typed before it asked, so no early key answers a question that nobody has read.
  Disks inside the computer come first in its list.
- The code of conduct names an address for a private report.
- The pages say what a person can do and how, and name no program that does not exist.
- The installer tells two disks of the same kind apart by their number, says what is on a disk and that it is outside,
  and looks once more right before it writes. Nothing that somebody put beside the system on a USB key goes along.
- Only `beonux-upgrade` installs an update, and only the owner can sign one. The image tests look at both.
- A release is signed only when the owner signed its tag and the commit is on `main`. An upload that breaks off goes on.
- An update no longer touches the signed start menu, so a computer with Secure Boot on still starts after it.
- Signing refuses a program on the start partition that nobody expects, and is tried with the real programs on every image.
- A guard stands between an AI agent and the tools that others offer it. You see each tool before an agent can use it, and
  Beonux asks you before a call. A tool that changed, or that hides an order in its answer, does not get through. An
  agent that can run commands of its own can go around the guard.
- Every image has all the drivers it needs to start. The tool that builds it could leave one out by chance, and one image
  in our tests could not open its encrypted disk. The tool is repaired, and an image with a gap is refused.
- The window of the installer stays open until you have read its last words, also when you pressed Return too early.
- What you leave out of the search stays out however you write it: `private`, `/private`, `~/private` or the whole path.
  A list of rules that cannot be read or understood leaves every file out.
- `beonux-ctl` lost the readers that no program used. Updates are read by beonux-upgrade.
- `beonux-ctl` has recipes for packages on Debian, Ubuntu, Fedora and Arch Linux, and GitHub tries each of them.
- A list names every package of others that our programs are built with. It can only get shorter.
- The manual begins with signing in, and what only testers need stands at its end. The benchmarks show our own desktop.
- Every text of the desktop has a contrast of 7 to 1 or more, also on a row under the pointer: the accent in light is a little darker, and quiet text in dark a little brighter.
- Windows move in one even way, whose times are powers of the golden ratio, and a window that comes does so with a small pop. Less motion leaves both out.
- The bar loads again. A name in the button of The Wiser One stopped it, so the first image with it showed only the wallpaper; a check now loads every file of the desktop before an image is made. A break shows its two buttons.
- New pages say how to check who signed a download, what we take from others and why, and how to package `beonux-ctl`. A development container has everything that the tests need.
- The Wiser One stands in the bar: a quote for each day, and a timer that calls for a break. A break shows a watch
  whose hands are the x of Beonux.
- System Settings names the photographer of its background under Attributions.
- A test gives its virtual computer a minute to start, and says with which exit status it ended.
- One row of windows runs through all screens that stand side by side. A window at the edge continues on the next screen.
  A switch in System Settings, Displays, gives each screen its own row again.
- A text keeps its lines when its font changes from Inter to Beonux Sans.
- A window can take a quarter of the screen. The shortcut for its width goes through four sizes.
- A window stays readable when another one is in front. Its text was drawn at half of its colour.
- Two pictures that nothing used, and whose maker nobody knew, are gone.
- System Settings searches everything that Beonux is made of, without a network. It fetches a newer list only when a
  person presses the button for it, and the privacy text says so.
- Beonux is 181 MB smaller in its two image files, without the parts that nobody used.
- Beonux Sans Mono may be put into a document. Its files said by mistake that they are for looking and printing only.
- A check holds the form of our pages: one title, headings in their order, words for each picture.
- The installer and the file search have a manual page each, and tests hold both to what the programs say.
- The list of all parts says rightly which licences have a known name, shows no text twice, and knows which libraries are ours.
- Tab completes the words of the update and recovery commands.
- A report about security gets an answer within 14 days. The program that only counted files of this repository is gone.
- `beonux-update` comes from the package of beonux-upgrade, so there is one copy of it. The old place leads to it.
- The licences of the shell are complete on the computer: each sound, symbol and protocol that is not from Dux Shell.
- Each part of Beonux has a plain sentence that says what it does and why it is here, in English and French. The list of
  all 932 parts is in the image, for a search.
- Parts that nobody used are gone: a second updater, a service without rules, files for building programs, and texts in
  languages that cannot be chosen.
- Disks formats a stick that Windows, a Mac or a camera also reads, with FAT or exFAT. The start partition is checked
  before it is used.
- What you delete from the clipboard's history is gone. A second program kept a copy of everything, and is out.
- What you keep out of a shared screen stays out of it, and windows have the colours of light and dark again. Two files
  for the window manager had not been written. The image test reads them now.
- A person who signs out can sign in again at once. A helper for Bluetooth headphones now and then never ended, and held
  the old session open.
- Notepad keeps words that were not saved, also after a restart, and notes that had lost their tab are back.
- Each check in CI asks whether a crate has a known fault. 744 of 754 files say under which licence they are.
- A click on the time shows what comes next: events of Calendar, and the time in the cities of Clock. The test of the image
  stops when the desktop leaves out one of its own parts.
- The text console has the colours of Terminal, each 7 to 1 or more, and a prompt with signs that its letters have. A
  sign-in shell of zsh shows a red sign after a command that failed, and how long a slow one took.
- At sign-in, a person who pulls the security key out types the password at once, without a click into the field. The
  buttons in the field stand in the same order as on the lock screen.
- Terminal is not see-through any more: over a bright or a dark picture its letters fell below 7 to 1.
- `cat` takes the colours of Terminal, light and dark, and `wget` works in a new account.
- The image test talks with the computer's own AI in `dot ai`: it remembers a word, is stopped, and a restart in the
  middle of an answer costs no conversation. A small program speaks in the place of the model.
- `dot ai` has its screen: the package builds it, and nothing is built on the computer of a person.
- The image test presses the keys that the handbook names for windows and for Terminal.
- The build stops when a file of a new account names a folder of the build: a shell would run what somebody puts there.
- A new account has short commands, colours and keys in zsh, bash and fish, from the owner's dotfiles. Nothing personal is in them, and the build stops if it is.
- Beonux installs on a disk that is sold as 32 GB. The computer stays awake while it is written, also with its lid closed, and a disk that the system still holds is not erased.
- A settings file that a full disk or a power cut has shortened at the first sign-in is written again.
- The first window that a person opens shows once, by itself, what can be done with it. Typing puts that away.
- A version that a person started from the start menu can be kept, and the way back of the recovery holds. A test of the image tries each of the five ways to choose a version.
- An alarm that rings goes on until it is stopped, and the next one is planned. Small dialogs, such as the one that rings, float in the middle of the screen.
- A text console asks a new person nothing and shows a prompt. curl saves on a USB stick too.
- Each window has a handle in the middle of its top edge. A click or a tap opens what can be done with the window, in plain words: Width, Keep in view, Hide, Close. Pulling the handle moves the window.
- Clock is in the image: the times of the world, alarms, timers and a stopwatch. A test of the image waits for a timer to ring.
- With a security key plugged in, the login screen takes the password at once. It asks for the key only after a press on the button with the key.
- Super + Alt + F changes the width of a window: half, a comfortable width to read, the whole screen.
- An agent sees and uses a terminal only after a yes to that one window. A test of the image has it refused, asked about and allowed.
- Beonux AI opens an app that a person names. A test of the image sees that nothing opens before Return.
- Light and dark can follow the sun, with a wallpaper for each. Choose it in System Settings under Appearance. A test of the image sets a place where it is noon, and one where it is midnight.
- Terminal is our own app, Beonux Terminal, and kitty has left the image. It follows light and dark by itself, and it is the only terminal with a window.
- A security key signs its person in and unlocks the screen. It is off until somebody adds one on the page Passkeys in System Settings, and the password always works too.
- The panel under the clock shows the days of Calendar with their events, and works out a sum. Both apps open from there.
- An image built on a computer whose files a group may change no longer keeps that right. ssh refused to work in such an image.
- Calculator and Calendar are in the image. A sum keeps its fractions and is not rounded on the way, and the days of a person stay in one file on this computer. Calendar files open in it.
- The owner can sign the very image that GitHub built and tested, so that it starts with Secure Boot on. The certificate that a person adds to the computer lies on the USB key as `beonux-key/beonux.cer`, alone in its folder.
- A computer starts from the disk after an installation with Secure Boot on: the installer keeps the signed start menu of the USB key. The one it put there before had no signature.
- The menu of an app in the dock shows all of its windows at once. Four fingers up or down lead from the desktop to the
  windows and on to all of them. No window in use hides behind another any more.
- Preview reads files in a part that may do less than before.
- In zsh, Esc no longer changes what the keys do, and the last answer above the prompt stays. zsh had taken the keys of vi because the editor is Neovim. Who wants them writes `bindkey -v` in `~/.zshrc`.
- A usual command in the terminal, such as `grep`, `du` or `diff`, leads to the modern tool only on a screen. A pipe and a
  file get the original, and so does a search with a sign that the two read differently. `find` shows hidden files again.
- The repair shell of the USB key opens an installed Beonux. It asked for parts of the disk that do not exist, and ended.
  A test now locks a disk, opens it from the key with both secrets, leaves a file and starts from the disk again.
- System Settings, About shows the Terms and the Privacy Policy, in English and French.
- The desktop is built without six known faults of Go.
- Take the public build of zstd, so that its whole source goes with a release.
- Each build of the image takes the pictures for the website: ten scenes with real apps, dark and light, in English and French.
- The modern tools answer to `ls`, `grep` and the others in every bash too. `man` and `help` show examples for a command.
- A new terminal asks no server for tools for developers. You add them yourself, with `mise use`.
- The parts for signing in with a security key or a fingerprint are in the image. Nothing asks for either yet.
- `make check` tries the 62 kept inputs of the fuzzers again, in under three seconds and without a fuzzer. There were 9 of them.
- Every decision of the plan leads to a page that gives its reason and its price.
- A second image is built, for Macs with an M1 or M2 chip. It has not started on a real Mac yet, so this
  release does not hold it.
- The play key starts a song again that has played to its end.
- A film keeps its size when it is carried to a smaller screen and back.
- Audio Player makes, sorts, saves and opens playlists.
- Every image trusts the two keys that sign the updates of Beonux, and the test of the image proves it.
- An image that does not start with Secure Boot is a failed image.
- Every text of the desktop that came new from Dux Shell is there in French.
- The window of a film fits the screen it opens on, also with two screens of different size. Subtitles and sound tracks have a button.
- The keys for updates are stronger: ML-DSA-87 beside Ed25519, made by one script, with a password that is slow to guess.
- An agent, a program that works for a person, can ask to see the desktop. It is off until `agents "ask"` is in `~/.config/niri/beonux/agents.kdl`. Beonux asks each time; Stop is on every screen, any key or touch pauses the agent, and Super+Alt+Escape ends it. It may also ask to click and type; the person can let it look only, and terminals, System Settings and password windows stay closed to it. Claude Code, Codex and other programs that speak MCP reach it through `beonux-agent`.
- Only the keys for screenshots, the shell and the question of a video call take pictures of the screen. Before, every program outside a sandbox could, unasked. Other screenshot tools get none, so grim and slurp are out of the image.
- A text file opens in a window of the Notepad, not in Neovim. Neovim is in "Open With".
- The automatic place of the weather follows a time zone changed in System Settings, and nobody is asked for its name.
- A text from the clipboard history keeps its bold and its links.
- GNOME's windows for files and sharing are out of the image. Those of GTK and wlroots do the work.
- The sign-in screen asks nobody for anything. It fetched the weather of London before anyone had signed in.
- The sign-in test of the image locks the screen, tries a wrong password, which must not open it, and then the right one.
- Video Player is there, and films open in it from Files. Its window has the shape of the film.
- One click on the bell of a new message keeps its app quiet for an hour.
- A build without a profile makes the `x86-64-v3` image, the one that is tested. It was the one for Zen 4.
- WebP and SVG pictures open in Chrome. The apps that were named for them are not in Beonux.
- While an app keeps the screen awake, such as one that plays a film, the cup is in the bar by itself.
- The window of Video Player takes the shape of the film, without black bars.
- Each image is started five times, and a table says how long every part of a start and four apps take. It also measures a terminal that waits unseen.
- The first window after the first sign-in takes no more memory than every later one: what the graphics chip needs is prepared in the background.
- An image can be built again from the very same packages of Arch and CachyOS: this repository names each file with its sum.
- System Settings keeps "Do not disturb" in step with the desktop, and the programs that it starts can open their own windows for files.
- Terminal keeps its memory under a long load: eight busy tabs no longer grow with every minute.
- Each release brings the source of every part whose licence asks for it, in one file beside the image. A part that lacks a file stops the release.
- `scripts/collect-sources.py` collects the source of every package in an image, for the licences that ask for it. It also looks in the history of CachyOS, and for files that left their place, where they are now.
- Two services for homes that can be carried away no longer run: nothing used them.
- `beonux-ctl` is one program, in Rust. It says "unknown" where it could not look, and its updates check both signatures. The shell script is gone.
- On a touch screen, buttons that an app made taller keep their height.
- A new version that did not start well is remembered: Beonux says which one it was, does not offer it again, and offers the one after it.
- System Settings notices a screen that is plugged in or out while its page Displays is open.
- Audio Player opens songs. Media keys and the bar do not reach it yet.
- The inventory beside each image names the maker, licences, website and size of every package.
- The proof of the way back describes the health check that is really used.
- The page on architecture is a map now: which programs run, as whom, what they talk to and which trusts which.
- The print window lists printers and "Print to File". "Print to LPR", a second way to the same printers, is gone.
- The window "The desktop stopped" opens only when Beonux has given up. One stop, or a slow end, opened it over a desktop that worked.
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
- Preview is new: it opens pictures, also the photos of phones (HEIC), and PDF files, says what they are, and prints them. It cannot fill in forms yet. Papers can, and is one click away in the store.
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

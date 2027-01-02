# Changelog

All notable changes to this project will be documented in this file.

## [0.0.1] - Unreleased

### Highlights
- **One file to download**: `beonux-v0.0.1.raw.xz` is the image for a USB stick, and [this guide](https://beonux.com/live-usb/) shows how to use it. The other files are for updates and for checking the download.
- **An update beside the running system**: if a new version does not start, the computer starts the one before. We have tested this in virtual computers.
- **Made as one**: the desktop, the window manager and the apps for everyday things are ours, in English and French, for mouse, keys and touch.
- **An early version**: the image has been tested in virtual computers. A USB trial reached the desktop on one Intel MacBook Air with a T2 chip. NVIDIA cards and Macs with an M chip are not supported yet. Please do not rely on it as your only computer.

### Changes

- On an Intel Mac with a T2 chip, refreshing the Wi-Fi and Bluetooth files on the USB stick keeps the previous complete set until the new files are in place. Beonux can start or install with that set after an interrupted copy.
- Recovery and Upgrade use GPL-3.0-or-later. The image includes the licence text for each tool and keeps the separate notices for the library used by Upgrade.
- Recovery recognises installed PC and ARM root partitions and can restore their firmware menus from a Beonux USB stick. The image also updates its Upgrade tools.
- The sign-in screen uses the same on-screen keyboard code and symbol list as the desktop.
- The store has its list of apps before you open it for the first time. Beonux gets the list from Flathub once, after the first sign-in.
- Calendar keeps its view buttons visible when the bar changes size. Calculator updates its toolbar icons and key colours.
- Clock, Preview, Audio Player and Video Player say in their menu, under "About", which version they are and under which licence.
- Clock, Audio Player and Video Player are under the GPL-3.0-or-later, as Calendar, Calculator and Preview are.
- Every app has an icon of the same size, in the dock, the launcher, folders and messages. The symbols in Files have one line.
- The handle of a window opens its pill above the window, and no longer over its title.
- A start no longer waits for the network. Without one it took two minutes until everything ran.
- The screen has a quiet colour of the wallpaper until that is there, and not black. So has the sign-in screen.
- Audio Player and Video Player stand in the row like every app, and float once something plays. Calculator opens as wide as its keys need.
- The image also comes as an `.iso`, for virtual machines that start from a disc. It is the same file under another name.
- The start partition no longer waits for the other parts of the disk. In our tests that took about a second of most starts.
- System Settings says what a new keyboard layout means for passwords, asks before a VPN goes off, names each change to the people of a computer, and removes an app only once it is closed.
- The start screen speaks French when the computer does. The sign-in screen names the first password until it is changed.
- With two screens the dock stands on the main one, and no longer on both.
- The bar shows when a program records with the microphone, uses the camera or shares the screen through PipeWire.
- `dot ai install` knows its versions again. The image had left out the file that holds them, so nothing was installed.
- Cities have their French names, and a city is found by either name. What lies on a disk stands in the quotes of its language.
- Edges of fields and buttons are the same in every app.
- Terminal and System Settings open after a second at most when another part of the desktop does not answer.
- The installer throws away what was typed before it asked, so no early key answers a question that nobody has read.
  Disks inside the computer come first in its list.
- The code of conduct names an address for a private report.
- The pages say what a person can do and how, and name no program that does not exist.
- The installer tells two disks of the same kind apart by their number, says what is on a disk and that it is outside,
  and looks once more right before it writes. Only the start files that Beonux knows by name go along from the USB stick.
- Only `beonux-upgrade` installs an update, and only the owner can sign one. The image tests look at both.
- A release is signed only when the owner signed its tag, and when every check of that commit on `main` is green. An upload that breaks off goes on.
- A computer with Secure Boot on starts after an installation and after an update: both leave the signed start menu of the USB stick as it is.
- Signing refuses a program on the start partition that nobody expects, and is tried with the real programs on every image.
- A guard stands between an AI agent and the tools that others offer it. You see each tool before an agent can use it, and
  Beonux asks you before a call. A tool that changed, or that hides an order in its answer, does not get through. An
  agent that can run commands of its own can go around the guard.
- Every image has all the drivers it needs to start. The tool that builds it could leave one out by chance, and one image
  in our tests could not open its encrypted disk. The tool is repaired, and an image with a gap is refused.
- The window of the installer stays open until you have read its last words, also when you pressed Return too early.
- What you leave out of the search stays out however you write it: `private`, `/private`, `~/private` or the whole path.
  A list of rules that cannot be read or understood leaves every file out.
- `beonux-ctl` has recipes for packages on Debian, Ubuntu, Fedora and Arch Linux, and GitHub tries each of them.
- A list names every package of others that our programs are built with. It can only get shorter.
- The manual begins with signing in, and what only testers need stands at its end. The benchmarks show our own desktop.
- Every text of the desktop has a contrast of 7 to 1 or more, also on a row under the pointer.
- Windows move in one even way, whose times are powers of the golden ratio, and a window that comes does so with a small pop. Less motion leaves both out.
- A check loads every file of the desktop before an image is made.
- New pages say how to check who signed a download, what we take from others and why, and how to package `beonux-ctl`. A development container has everything that the tests need.
- The Wiser One stands in the bar: a quote for each day, and a timer that calls for a break. A break shows a watch
  whose hands are the x of Beonux.
- System Settings names the photographer of its background under Attributions.
- A test gives its virtual computer a minute to start, and says with which exit status it ended.
- One row of windows runs through all screens that stand side by side. A window at the edge continues on the next screen.
  A switch in System Settings, Displays, gives each screen its own row again. Not tried on two real screens yet.
- A text keeps its lines when its font changes from Inter to Beonux Sans.
- A window can take a quarter of the screen. The shortcut for its width goes through four sizes.
- A window stays readable when another one is in front. Its text was drawn at half of its colour.
- Two pictures that nothing used, and whose maker nobody knew, are gone.
- System Settings searches everything that Beonux is made of, without a network. It fetches a newer list only when a
  person presses the button for it, and the privacy text says so.
- Beonux is 181 MB smaller in its two image files: a second updater, a service without rules, files for building programs,
  and texts in languages that cannot be chosen are gone.
- Beonux Sans Mono may be put into a document. Its files said by mistake that they are for looking and printing only.
- A check holds the form of our pages: one title, headings in their order, words for each picture.
- The installer and the file search have a manual page each, and tests hold both to what the programs say.
- The list of all parts says rightly which licences have a known name, shows no text twice, and knows which libraries are ours.
- Tab completes the words of the update and recovery commands.
- A report about security gets an answer within 14 days. The program that only counted files of this repository is gone.
- `beonux-update` comes from the package of beonux-upgrade, so there is one copy of it. The old place leads to it.
- The licences of the shell are complete on the computer: each sound, symbol and protocol that is not from Dux Shell.
- Each part of Beonux has a plain sentence that says what it does and why it is here, in English and French. The list of
  all parts is in the image, for a search.
- Disks formats a stick that Windows, a Mac or a camera also reads, with FAT or exFAT. The start partition is checked
  before it is used.
- What you delete from the clipboard's history is gone. A second program kept a copy of everything, and is out.
- What you keep out of a shared screen stays out of it, and windows have the colours of light and dark again. Two files
  for the window manager had not been written. The image test reads them now.
- A person who signs out can sign in again at once. A helper for Bluetooth headphones now and then never ended, and held
  the old session open.
- Notepad keeps words that were not saved, also after a restart, and notes that had lost their tab are back.
- Each check in CI asks whether a crate has a known fault.
- A click on the time shows the days and events of Calendar, the time in the cities of Clock, and a field that works out a sum.
  The apps open from there.
- Terminal, the text console and `cat` have the same colours, in light and dark, each 7 to 1 or more. Terminal is not see-through.
- A security key signs its person in and unlocks the screen. It is off until you add one in System Settings, Passkeys. The
  password always works: type it at once, or press the button with the key.
- A sign-in shell of zsh shows a red sign after a command that failed, and how long a slow one took. `wget` works in a new account.
- The image test talks with the computer's own AI in `dot ai`: it remembers a word, is stopped, and a restart in the
  middle of an answer costs no conversation. A small program speaks in the place of the model.
- `dot ai` has its screen: the package builds it, and nothing is built on the computer of a person.
- The image test presses the keys that the handbook names for windows and for Terminal.
- The build stops when a file of a new account names a folder of the build: a shell would run what somebody puts there.
- A new account has short commands, colours and keys in zsh, bash and fish, from the owner's dotfiles. Nothing personal is in them, and the build stops if it is.
- The bar of a laptop shows how full its battery is.
- The page Apps in System Settings is sorted by what you want to do: Documents, Spreadsheets, Presentations, Edit PDFs and Remote Desktop.
- When Beonux AI is downloaded, the launcher opens by itself, ready for your question.
- On a sharp screen, the window in which an app asks for a file shows all of itself. A strip at its left and its top was missing.
- Beonux starts on a Mac with a T2 chip. The screen stayed black before, because of a protection that this Mac does not bear.
- macOS can open the start partition of a Beonux stick, so that the script for the Wi-Fi files of a Mac can put them there. If the partition cannot be mounted, the script shows the reason from macOS.
- On an Intel Mac, a firmware refresh now checks the replacement before exchanging it with the installed files. Wi-Fi can keep using the current files until the next start.
- The installer makes a fresh start partition for the target disk and copies the boot files for the running version of Beonux.
- The image registers its text editor with the desktop so System Settings can show it under Default apps.
- Beonux installs on a disk that is sold as 32 GB. The computer stays awake while it is written, also with its lid closed, and a disk that the system still holds is not erased.
- A settings file that a full disk or a power cut has shortened at the first sign-in is written again.
- The first window that a person opens shows once, by itself, what can be done with it. Typing puts that away.
- A version that a person started from the start menu can be kept, and the way back of the recovery holds. A test of the image tries each of the five ways to choose a version.
- An alarm that rings goes on until it is stopped, and the next one is planned. Small dialogs, such as the one that rings, float in the middle of the screen.
- A text console asks a new person nothing and shows a prompt. curl saves on a USB stick too.
- Each window has a handle in the middle of its top edge. A click or a tap opens what can be done with the window, in plain words: Width, Keep in view, Hide, Close. Pulling the handle moves the window.
- Calendar finds the time for a task: you say how long it takes and when it is due, and it proposes an hour and says why. Nothing moves before you accept.
- Clock, Calculator and Calendar are in the image. A sum keeps its fractions, and the days of a person stay in one file on this computer. Calendar files open in it.
- A test of the image has an agent refused, asked about and allowed in a terminal.
- Beonux AI opens an app that a person names. A test of the image sees that nothing opens before Return.
- Light and dark can follow the sun, with a wallpaper for each. Choose it in System Settings under Appearance. A test of the image sets a place where it is noon, and one where it is midnight.
- Terminal is our own app, Beonux Terminal, and kitty has left the image. It follows light and dark by itself, and it is the only terminal with a window.
- An image built on a computer whose files a group may change no longer keeps that right. ssh refused to work in such an image.
- The owner can sign the very image that GitHub built and tested, so that it starts with Secure Boot on. The certificate that a person adds to the computer lies on the USB stick as `beonux-key/beonux.cer`, alone in its folder.
- The menu of an app in the dock shows all of its windows at once. Four fingers up or down lead from the desktop to the
  windows and on to all of them. No window in use hides behind another any more.
- Preview reads files in a part that may do less than before.
- In zsh, Esc no longer changes what the keys do, and the last answer above the prompt stays. zsh had taken the keys of vi because the editor is Neovim. Who wants them writes `bindkey -v` in `~/.zshrc`.
- In a terminal, `ls`, `grep`, `du` and others lead to modern tools, in bash, zsh and fish. A pipe, a file, and an option that
  the modern tool does not know get the original. `man` and `help` show examples for a command.
- The repair shell of the USB stick opens an installed Beonux. It asked for parts of the disk that do not exist, and ended.
  A test now locks a disk, opens it from the key with both secrets, leaves a file and starts from the disk again.
- System Settings, About shows the Terms and the Privacy Policy, in English and French.
- The desktop is built without six known faults of Go.
- Take the public build of zstd, so that its whole source goes with a release.
- Each build of the image takes the pictures for the website: 15 scenes with real apps, dark and light, in English and French.
- A new terminal asks no server for tools for developers. You add them yourself, with `mise use`.
- The parts for signing in with a fingerprint are in the image. Nothing asks for one yet.
- `make check` tries every kept input of the fuzzers again, without a fuzzer.
- Every decision of the plan leads to a page that gives its reason and its price.
- An image for Macs with an M1 or M2 chip is built for tests. It has not started on a real Mac yet and is not part of this release.
- The play key starts a song again that has played to its end.
- A film keeps its size when it is carried to a smaller screen and back.
- Audio Player makes, sorts, saves and opens playlists.
- Every image trusts the two keys that sign the updates of Beonux, and the test of the image proves it.
- An image that does not start with Secure Boot is a failed image.
- Every text of the desktop that came new from Dux Shell is there in French.
- The second signature of an update uses ML-DSA-87. One script makes both keys, with a password that is slow to guess.
- An agent, a program that works for a person, can ask to see the desktop, to click and to type. It is off until you switch it on in System Settings. Beonux asks each time; Stop is on every screen, any key or touch pauses the agent, and Super+Alt+Escape ends it. System Settings and password windows stay closed to it, and each terminal needs a yes of its own. Claude Code, Codex and other programs that speak MCP reach it through `beonux-agent`. We have tried this with a test program of our own, and not yet with Claude Code or Codex.
- Only the keys for screenshots, the shell and the question of a video call take pictures of the screen. Before, every program outside a sandbox could, unasked. Other screenshot tools get none, so grim and slurp are out of the image.
- A text file opens in a window of the Notepad, not in Neovim. Neovim is in "Open With".
- A text from the clipboard history keeps its bold and its links.
- GNOME's windows for files and sharing are out of the image. Those of GTK and wlroots do the work.
- The sign-in screen asks nobody for anything. It fetched the weather of London before anyone had signed in.
- The sign-in test of the image locks the screen, tries a wrong password, which must not open it, and then the right one.
- Video Player is there, and films open in it from Files. Its window takes the shape of the film, without black bars, and fits the screen it opens on. Subtitles and sound tracks have a button.
- One click on the bell of a new message keeps its app quiet for an hour.
- A build without a profile makes the `x86-64-v3` image, the one that is tested. It was the one for Zen 4.
- WebP and SVG pictures open in Chrome. The apps that were named for them are not in Beonux.
- While an app keeps the screen awake, such as one that plays a film, the cup is in the bar by itself.
- Each image is started five times, and a table says how long every part of a start and four apps take. It also measures a terminal that waits unseen.
- The first window after the first sign-in takes no more memory than every later one: what the graphics chip needs is prepared in the background.
- The first song or film finds the list of formats ready: it is made in the background after the sign-in.
- An image can be built again from the very same packages of Arch and CachyOS: this repository names each file with its sum.
- System Settings keeps "Do not disturb" in step with the desktop, and the programs that it starts can open their own windows for files.
- Terminal keeps its memory under a long load: eight busy tabs no longer grow with every minute.
- Each release brings the source of every part whose licence asks for it, in files beside the image. A part that lacks a file stops the release.
- Two services for homes that can be carried away no longer run: nothing used them.
- `beonux-ctl` is one program, in Rust. It says "unknown" where it could not look, and leaves updates to beonux-upgrade.
- On a touch screen, buttons that an app made taller keep their height.
- A new version that did not start well is remembered: Beonux says which one it was, does not offer it again, and offers the one after it.
- System Settings notices a screen that is plugged in or out while its page Displays is open.
- Audio Player opens songs. Media keys, the bar and the lock screen reach it.
- The inventory beside each image names the maker, licences, website and size of every package.
- The proof of the way back describes the health check that is really used.
- The page on architecture is a map now: which programs run, as whom, what they talk to and which trusts which.
- The print window lists printers and "Print to File". "Print to LPR", a second way to the same printers, is gone.
- When the desktop stops five times in two minutes, a window says so and offers to start it again or to restart the computer.
- The sign-in test of the image opens the list of everyone whose work is in Beonux, and proves that it heard which names the system looks up. An empty list could have meant that nobody listened.
- Nobody on the internet is asked where the computer is. The weather and the evening colours take the city of the time zone, also after you change it in System Settings.
- The keys for the light of the keyboard work, also on the lock screen. Nothing was bound to them. Not tried on a real keyboard yet.
- The image proves that the notepad takes letters at once when it opens.
- Everything in Beonux comes with its licence, also the libraries inside our own programs. System Settings, About lists everyone whose work is in Beonux, with each text, without a network. An image with one text missing is not built.
- The licences of xz, systemd and others are in the image. They were links into manuals that the image leaves out.
- An update needs two signatures: OpenPGP, and ML-DSA, which a quantum computer cannot forge. With a wrong one nothing is installed, and the window for updates says why.
- Passkeys: on a computer with a security chip (TPM 2.0), Beonux keeps passkeys for websites itself. System Settings shows and erases them.
- Windows that ask for a password stay out of shared screens and of pictures of the screen, always.
- Wi-Fi and Bluetooth on Macs with a T2 chip: a script copies the files they need from your own macOS to the USB stick ([guide](docs/MAC.md)). It puts all of them there or none, and says when it may not read the stick. Not tried on such a Mac yet.
- Tab reaches every control of System Settings, and the sign-in test of the image looks at that.
- A check on GitHub holds the French texts to the words and the style of [beonux-i18n](https://github.com/beonux/beonux-i18n).
- The tests of the image want keys that a quantum computer cannot open later, for SSH and web connections, and compare OpenSSL with [kyberlib](https://github.com/sebastienrousseau/kyberlib).
- Preview is new: it opens pictures, also the photos of phones (HEIC), and PDF files, says what they are, and prints them. It cannot fill in forms yet. Papers can, and is one click away in the store.
- Six new wallpapers come with the system: Balloon, Peak, Peacock, Golden light, Boat and Jetty, each for dark and light. The Wallpaper page of System Settings shows them. Dusk and Porcelain stay the standard pair.
- Return in an empty password field sends nothing. It counted as a wrong password, and five of them locked the account for ten minutes.
- Tests read every settings file of the image, and hold the firewall, the kernel's protection and the choice of keys for SSH. They used to check copies in another repository.
- At the sign-in screen Tab reaches every button, and the list of people works with the arrows, Return and Escape.
- A laptop on battery turns its screen off after 5 minutes and sleeps after 15. Both were "Never".
- Files no longer offers "Search Everywhere", which found nothing. Searching inside a folder stays.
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
- The installer says when Beonux is on a disk already and its recovery key was not confirmed.
- What is typed right after Super and Space reaches the launcher. The first letters went to the window in use.
- The launcher knows the assistant. The image had it in a folder where the shell did not look; the test of the image asks for it now.
- Super with S, Z, A, F and X reaches the text editor and nothing else in the terminal, where it would paste, scroll or move a window.
- With more than one person the sign-in screen names who signs in, and a touch on the name chooses someone else. Its box for an automatic sign-in, which did nothing, is gone.
- The installer writes the disk in a unit of the system, so neither Control and C nor a closed window stops it half way. A dot
  every three seconds shows that it works. When it is stopped before or after, it says the truth: nothing was changed, or
  Beonux is installed and the recovery key was not confirmed.
- The launcher shows the first apps that a person installs without starting again.
- A held key repeats after 400 ms, no longer 250.
- Start sooner: the first stage leaves out 19,829 files of documentation that were unpacked at every start, and the rules of AppArmor are translated once and then kept.
- Write the name Beonux one way in every page, and check it with the other tests.
- Make lines, buttons and menus of GTK apps large enough for a finger on a computer with a touch screen.
- Measure every Python script, also the ones that a test starts, and run each of their lines in a test. The scripts that test the image are run against a stand-in for QEMU.

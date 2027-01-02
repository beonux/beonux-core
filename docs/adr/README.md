# Decision records

One page for each decision that somebody may question later: why it was made, what it costs and where the proof is. Every decision, also the small ones, stands in the [implementation plan](../IMPLEMENTATION-PLAN.md#2-decisions) with its number and date.

| Decision | Status | Date |
| --- | --- | --- |
| [The system is read-only and comes in two copies](0001-read-only-system.md) | Accepted | 2026-12-18 |
| [A new version must prove itself before it stays](0002-health-before-approval.md) | Accepted | 2026-12-18 |
| [The disk opens with a passphrase; the TPM comes later](0003-disk-opens-with-a-passphrase.md) | Accepted | 2026-12-26 |
| [Separate images for older and newer PC processors](0004-three-processor-variants.md) | Accepted | 2026-12-18 |
| [Beonux has a window manager of its own](0005-own-window-manager.md) | Accepted | 2026-12-27 |
| [NVIDIA drivers come as a signed extension](0006-nvidia-as-an-extension.md) | Accepted, not built yet | 2026-12-29 |
| [Updates come from GitHub until there is a server](0007-updates-from-github.md) | Accepted | 2026-12-28 |
| [An update needs two signatures](0008-two-signatures-on-updates.md) | Accepted | 2026-12-30 |
| [Decisions that can destroy something are proved](0009-proved-decisions.md) | Accepted | 2026-12-26 |
| [Each new dependency is approved by name](0010-few-named-dependencies.md) | Accepted | 2026-12-29 |
| [Macs with M1 and M2 get an image of their own](0011-macs-with-apple-chips.md) | Accepted, not built yet | 2026-12-30 |
| [The window manager stands on Smithay and stays small](0012-window-manager-on-smithay.md) | Accepted | 2026-12-28 |
| [Mesa stays the one of Arch for the launch](0013-mesa-without-llvm.md) | Accepted | 2026-12-27 |
| [The border of a window says how its work stands](0014-window-border-and-pill.md) | Accepted | 2026-12-28 |
| [Super is for apps, Super and Alt is for the desktop](0015-keys-corners-and-touch.md) | Accepted | 2026-12-28 |
| [One guide rules every picture and every size](0016-design-from-one-guide.md) | Accepted | 2026-12-28 |
| [Beonux has a font family of its own](0017-fonts-of-our-own.md) | Accepted | 2026-12-29 |
| [Wallpapers come from photographs that are free](0018-wallpapers-from-free-photographs.md) | Accepted | 2026-12-29 |
| [System Settings is a program of its own](0019-system-settings-is-a-program.md) | Accepted | 2026-12-29 |
| [The assistant works on the computer and is off at first](0020-offline-assistant-off-at-first.md) | Accepted | 2026-12-30 |
| [Search keeps an index in the home folder of the person](0021-search-without-an-index.md) | Accepted | 2026-12-31 |
| [Nobody looks at the screen without a yes](0022-nothing-looks-without-a-yes.md) | Accepted | 2026-12-29 |
| [An agent asks each time, and the person can always stop it](0023-agents-ask-every-time.md) | Accepted | 2026-12-30 |
| [Beonux makes its own apps for pictures, films and music](0024-own-apps-for-pictures-films-music.md) | Accepted | 2026-12-30 |
| [People add apps from Flathub, and the browser is Chrome](0025-apps-from-flathub.md) | Accepted | 2026-12-28 |
| [The first start asks little, and asks for a new password](0026-first-start.md) | Accepted | 2026-12-29 |
| [An update starts only when the person starts it](0027-updates-when-the-person-wants.md) | Accepted | 2026-12-28 |
| [PCs with Intel or AMD first, and only what was tried is promised](0028-computers-beonux-is-for.md) | Accepted | 2026-12-30 |
| [The USB key starts the image that is installed](0029-usb-key-starts-the-same-image.md) | Accepted | 2026-12-29 |
| [The network learns as little as possible](0030-network-says-little.md) | Accepted | 2026-12-28 |
| [The desktop has a limit for memory, and a laptop rests](0031-goals-for-memory-and-power.md) | Accepted | 2026-12-29 |
| [The scheduler of the kernel is chosen by a measurement](0032-kernel-scheduler.md) | Open | 2026-12-18 |
| [Everything is tested, and what decides is proved](0033-everything-is-tested.md) | Accepted | 2026-12-30 |
| [Which packages and tools were approved](0034-packages-approved-by-name.md) | Accepted | 2026-12-30 |
| [Each part has a repository of its own](0035-one-repository-for-each-part.md) | Accepted | 2026-12-30 |
| [The owner decides and signs, agents prepare](0036-how-we-work.md) | Accepted | 2026-12-30 |
| [The first release comes when everything is ready](0037-release-when-everything-is-ready.md) | Accepted | 2026-12-29 |
| [The software is open source, the name and the icons are protected](0038-licences-and-legal-texts.md) | Accepted | 2026-12-30 |
| [One calm voice, in English and French](0039-words-and-languages.md) | Accepted | 2026-12-29 |
| [Beonux is free, and sponsorship comes first](0040-money.md) | Accepted | 2026-12-30 |
| [The website shows the desktop as it is](0041-website-shows-the-real-desktop.md) | Accepted | 2026-12-28 |
| [Beonux keeps passkeys itself](0042-passkeys-kept-by-beonux.md) | Accepted | 2026-12-29 |
| [An app for macOS puts Beonux beside it](0043-app-for-macos.md) | Accepted, not built yet | 2026-12-30 |
| [Fixes go both ways between Dux Shell and Beonux](0044-fixes-go-both-ways.md) | Accepted | 2026-12-29 |
| [Everyday tools come with Beonux, large programs with one click](0045-everyday-tools-and-one-click.md) | Accepted | 2026-12-30 |
| [Our apps look and work like one](0046-our-apps-look-like-one.md) | Accepted | 2026-12-30 |
| [A security key can sign a person in](0047-sign-in-with-a-key-or-a-finger.md) | Accepted | 2026-12-30 |
| [The first release is for PCs, and starts with our own key](0048-first-release-for-pcs-with-our-own-key.md) | Accepted, not tried on a real computer | 2026-12-30 |
| [Beonux has a terminal of its own](0049-terminal-of-our-own.md) | Accepted | 2026-12-30 |
| [Our Rust has no unsafe code, but for named places](0050-no-unsafe-code.md) | Accepted | 2026-12-30 |
| [The owner signs the image that GitHub tested](0051-sign-the-tested-image.md) | Accepted | 2026-12-30 |
| [Every window shows where it is held](0052-a-handle-on-every-window.md) | Accepted | 2026-12-30 |
| [The interface is made of SVG only](0053-the-interface-is-svg.md) | Accepted | 2026-12-30 |
| [Every text reaches 7 to 1](0054-every-text-reaches-aaa.md) | Accepted | 2026-12-31 |
| [Beonux formats sticks that others read](0055-sticks-for-other-computers.md) | Accepted | 2026-12-31 |
| [Every repository reaches eight](0056-every-repository-reaches-eight.md) | Accepted | 2026-12-31 |
| [A list of what Beonux is made of](0057-a-list-of-what-beonux-is-made-of.md) | Accepted | 2026-12-31 |
| [One row of windows across the screens](0058-one-row-across-the-screens.md) | Accepted | 2026-12-31 |
| [The scores come before the date](0059-the-scores-come-before-the-date.md) | Accepted | 2026-12-31 |
| [The manuals come with the release](0060-manuals-come-with-the-release.md) | Accepted | 2026-12-31 |
| [The Wiser One gives a thought and a break](0061-the-wiser-one-and-breaks.md) | Accepted | 2026-12-31 |
| [Only public work goes into Beonux](0062-only-public-work-goes-in.md) | Accepted | 2026-12-31 |
| [The release waits for Audio Player on the Mac](0063-the-release-waits-for-the-mac-player.md) | Accepted, not built yet | 2026-12-31 |
| [How Audio Player comes to the Mac](0064-how-audio-player-comes-to-the-mac.md) | Accepted, not built yet | 2026-12-31 |
| [One terminal with a window](0065-one-terminal-with-a-window.md) | Accepted | 2026-12-31 |
| [One even movement, and a small pop](0066-one-even-movement-and-a-small-pop.md) | Accepted | 2026-12-31 |
| [A guard between agents and their tools](0067-a-guard-between-agents-and-their-tools.md) | Accepted, not built yet | 2026-12-31 |
| [What the last night before the release decides](0068-what-the-last-night-decides.md) | Accepted | 2026-12-31 |
| [What the owner answered on the last evening](0069-what-the-owner-answered-on-the-last-evening.md) | Accepted | 2026-12-31 |
| [Terminal is repaired before the release](0070-terminal-is-repaired-before-the-release.md) | Accepted | 2027-01-01 |
| [Known faults are repaired before the release](0071-known-faults-are-repaired-before-the-release.md) | Accepted | 2027-01-01 |
| [What may go out before the release, and from which commit](0072-what-may-go-out-before-the-release.md) | Accepted | 2027-01-01 |
| [What the owner decided on the morning of the release](0073-what-the-owner-decided-on-the-morning-of-the-release.md) | Accepted | 2027-01-01 |
| [What the owner decided on the day of signing](0074-what-the-owner-decided-on-the-day-of-signing.md) | Accepted | 2027-01-01 |
| [What the owner decided once the words were approved](0075-what-the-owner-decided-after-the-freeze-of-the-words.md) | Accepted | 2027-01-01 |
| [No app asks the window manager, and a task brings no windows back in 0.0.1](0076-no-app-asks-the-window-manager.md) | Accepted | 2027-01-01 |
| [0.0.1 waits for dotfiles 0.2.585, and the store fetches its list after the first sign-in](0077-what-the-owner-decided-for-the-night-to-2-january.md) | Accepted | 2027-01-01 |
| [Beonux has a store and a text editor of its own, and apps are named by what people do](0078-a-store-and-a-text-editor-of-our-own.md) | Accepted | 2027-01-01 |
| [The programs that a person opens have one licence, and say so](0079-one-licence-for-the-programs-a-person-opens.md) | Accepted | 2027-01-02 |

To change a decision, write a new record that names the old one. Do not rewrite an accepted record, except to correct a fact.

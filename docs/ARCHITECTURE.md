# How Beonux fits together

This page says which programs run, as whom, what they talk to and which of them trusts which. Each line names the file that decides it, so a reader can check it. What an attacker could try is in the [threat model](THREAT_MODEL.md), and why things are as they are in the [decisions](adr/README.md).

## From the firmware to the desktop

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 48, "rankSpacing": 60}}}%%
flowchart TB
    BOOT["<b>Boot file</b><br/>Kernel, start system, hash of /usr"]:::security
    USR["<b>/usr</b><br/>Read only, checked block by block"]:::storage
    ROOT["<b>Root</b><br/>Settings, /var and /home"]:::storage
    GREET["<b>greetd</b><br/>Asks for the password"]:::security
    WM["<b>beonux-makiniri</b><br/>Windows, keys, lock"]:::control
    SHELL["<b>beonux-shell</b><br/>Bar, dock, launcher"]:::control
    APPS["<b>Apps</b><br/>Files, Preview, terminal"]:::ingress
    BOOT --> USR
    BOOT --> ROOT
    USR --> GREET
    GREET --> WM
    WM --> SHELL
    WM --> APPS
    SHELL -.-> APPS
    classDef ingress fill:#E8F0FE,stroke:#1D4ED8,stroke-width:2px,color:#0F172A
    classDef control fill:#FEF3E2,stroke:#9A4A00,stroke-width:2px,color:#0F172A
    classDef security fill:#E7F6EC,stroke:#166534,stroke-width:2px,color:#0F172A
    classDef storage fill:#EEF2F6,stroke:#334155,stroke-width:2px,color:#0F172A
```

Figure 1. What starts what - each part is started by the one above it, and the
shell opens apps for a person.

**Legend:** green is a check, grey is what is kept on the disk, amber is what
draws the desktop, blue is what a person uses and Beonux does not trust. A solid
line means "starts", a dotted line means "opens on request".

**Terms & units:** /usr: the folder with all programs. greetd: the service that
signs a person in. Hash: a short number that changes when anything in a file
changes.

1. **The boot file** holds the kernel, the start system and the hash of `/usr` ([`mkosi.conf`](../mkosi.conf)). With Secure Boot the firmware checks its signature. Each image is tested for this with a key made for the test ([`vm_secure_boot.py`](../scripts/vm_secure_boot.py)). The key of Beonux signs releases only, and never lies on GitHub.
2. **`/usr`** is an EROFS partition. dm-verity compares every block with the hash when it is read, so a changed byte is refused ([`mkosi.repart`](../mkosi.repart/)). The kernel is from CachyOS, the other packages from Arch Linux, CachyOS and our own [recipes](../packages/).
3. **The root partition** is Btrfs and can be written. It holds `/etc`, `/var` and `/home`. The installer encrypts it with LUKS2, under a passphrase and a recovery key.
4. **greetd** shows the sign-in screen as the user `greeter` and starts nothing without a password ([`mkosi.postinst`](../mkosi.postinst)).
5. **beonux-makiniri**, the window manager, runs as the person. systemd starts the shell beside it as `dms.service`.

## Which programs run

| Program | Runs as | Talks to | Kept in by |
| :--- | :--- | :--- | :--- |
| greetd | root | PAM, the sign-in screen | starts one session at a time |
| beonux-passkeyd | a user of its own | browsers through a virtual security key, the TPM | its [service file](https://github.com/beonux/beonux-passkey): no network, one part of the disk, no new rights |
| iwd, systemd-networkd, systemd-resolved | root or their own users | the network, D-Bus | the firewall; nothing listens for others |
| beonux-makiniri | the person | the graphics card and input, given by systemd-logind; apps over Wayland | it is the one program that sees all keys |
| beonux-shell (`dms`) | the person | the window manager over a socket, services over D-Bus | the same rights as the person |
| beonux-system-settings | the person | the window manager, the shell, systemd over D-Bus | polkit asks for the password where a change reaches everybody |
| Preview, Video Player | the person | a reader or decoder of its own, over a pipe | that process is locked in, see below |
| llama-server (Beonux AI) | the person, only once a model was fetched | one socket in the person's own folder | no network: `RestrictAddressFamilies=AF_UNIX` |
| Apps from Flathub | the person, in a sandbox | portals | Flatpak |

## Who trusts whom

- **A window gets no key that was not meant for it**, and cannot see another window. Only the window manager knows both.
- **The lock** is the window manager's. While it is on, only the surfaces of the lock are drawn, and keys go nowhere else ([`lock.rs`](https://github.com/beonux/beonux-makiniri)).
- **Sharing the screen** goes through a portal, and the person chooses the screen or window. Messages, the clipboard list and password windows are left out of the picture.
- **Pictures of the screen** without a question are for the few programs that the config names, such as our screenshot tool. This stops programs that look by the usual way. It is no wall: a program that runs as the person outside of a sandbox can still get around it, read the clipboard (F351 in the [plan](IMPLEMENTATION-PLAN.md)) and read the person's files. Only a sandbox, such as that of Flathub apps, is a wall.
- **A file from a stranger** is read by a separate process. Preview has a reader and Video Player a decoder. It gets the open file and no path, and Landlock and seccomp keep it from the network, other files and new programs ([beonux-common](https://github.com/beonux/beonux-common)).
- **An agent**, such as Claude Code, can ask to see the screen or to use it. This is off until the person turns it on. The permission belongs to one connection. A yes counts only after a press on the question, so no program can answer for the person. Terminals, System Settings and password windows stay closed to it, a touch makes it wait, and Stop is in the bar.

## The network

The firewall drops everything that comes in and was not asked for ([`nftables.conf`](../mkosi.extra/etc/nftables.conf)). No program listens for others. A test looks at this in each image, before and after a person has used the desktop ([`vm_names.py`](../scripts/vm_names.py)). There is one exception: while the page Printers is open, the computer looks for printers for at most five minutes, and the firewall lets their answers in ([`beonux-find-printers.service`](../mkosi.extra/usr/lib/systemd/system/beonux-find-printers.service)).

Before anyone signs in, the computer asks for the time and nothing else. With the weather on, it asks one service, with the city of the time zone or the place that the person typed.

## Updates, and the way back

The disk has two sets of partitions for `/usr`, its hash and its signature. An update writes the set that is not in use and then adds a boot file ([`sysupdate.d`](../mkosi.extra/usr/lib/sysupdate.d/)). It starts only when a person asks for it, and needs two signatures: OpenPGP and ML-DSA-87.

A new version is on trial. The [health service](../mkosi.extra/usr/lib/systemd/system/beonux-health.service) approves it when the sign-in screen has run for ten seconds and no service has failed. After three starts that fail, the computer starts the version before, names the one that failed and does not offer it again.

When the desktop itself stops, systemd starts it again. After five stops in two minutes it gives up, and a window offers to start it again, to go back to the version before, if there is one, or to restart the computer.

[Release checks](RELEASE-CHECKS.md) lists what each image is tested for.

## Where a file comes from

| Place | Written by | After an update |
| :--- | :--- | :--- |
| `/usr` | the build, never by a running system | replaced as a whole |
| `/etc`, `/var` | the first start, then services and a person with the password | stays |
| `~/.config/niri/config.kdl` | the first sign-in, as a copy of ours; then System Settings | stays |
| `/usr/share/beonux/attributions.tsv` | [`licences.py`](../scripts/licences.py), which stops a build when a licence has no text | replaced |

## Which repository holds what

Each repository has one task. The [ecosystem page](ECOSYSTEM.md) lists them all. This one holds the recipe of the image, the settings files in it, the tests on running images, and the [plan](IMPLEMENTATION-PLAN.md). Our own programs come from their repositories, each fixed to one commit in [`packages`](../packages/).

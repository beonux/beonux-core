//! The commands: what a person types, and what the program answers.

use crate::i18n::{fill, Locale, Texts};
use crate::probe::Probe;
use crate::{escape_json, parse_os_release};

const VERSION: &str = env!("CARGO_PKG_VERSION");

/// What the person wants.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Command {
    /// The version, the protected system, the firewall and the clock.
    Status,
    /// Open ports, Secure Boot, mise and sudo-rs.
    Doctor,
    /// Look for a new version.
    CheckUpdate,
    /// Install the new version.
    Update,
    /// Apply the dotfiles of this repository, which the person named.
    Dotfiles(String),
    /// The language in use, or all of them.
    Locale {
        /// All of them.
        list: bool,
    },
    /// The version of this program.
    Version,
    /// Every command and option.
    Help,
}

/// What the person typed.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Options {
    /// What to do.
    pub command: Command,
    /// The language of the answer.
    pub locale: Locale,
    /// The answer is for a program.
    pub json: bool,
    /// Findings of `doctor` end with 1.
    pub strict: bool,
}

impl Options {
    /// Read what stands behind the name of the program. Options may stand anywhere. A mistake is explained in words.
    pub fn parse(words: &[&str], locale: Locale) -> Result<Self, String> {
        let mut options = Self {
            command: Command::Help,
            locale,
            json: false,
            strict: false,
        };
        let mut plain = Vec::new();
        let mut words = words.iter().copied();
        while let Some(word) = words.next() {
            match word {
                "--json" => options.json = true,
                "--strict" => options.strict = true,
                "--lang" => {
                    let missing = || fill(options.locale.texts().missing_value, &[word]);
                    options.locale = language(words.next().ok_or_else(missing)?, options.locale)?;
                },
                _ => match word.strip_prefix("--lang=") {
                    Some(code) => options.locale = language(code, options.locale)?,
                    None => plain.push(word),
                },
            }
        }
        options.command = command(&plain, options.locale.texts())?;
        Ok(options)
    }
}

fn language(code: &str, now: Locale) -> Result<Locale, String> {
    Locale::parse(code).ok_or_else(|| fill(now.texts().unknown_locale, &[code]))
}

fn command(plain: &[&str], texts: &Texts) -> Result<Command, String> {
    let second = plain.get(1).copied().unwrap_or("").trim();
    match plain.first().copied().unwrap_or("help") {
        "status" => Ok(Command::Status),
        "doctor" => Ok(Command::Doctor),
        "check-update" => Ok(Command::CheckUpdate),
        "update" => Ok(Command::Update),
        "dotfiles" if second.is_empty() => Err(texts.needs_repository.to_string()),
        "dotfiles" => Ok(Command::Dotfiles(second.to_string())),
        "locale" => Ok(Command::Locale {
            list: second == "list",
        }),
        "-V" | "--version" | "version" => Ok(Command::Version),
        "-h" | "--help" | "help" => Ok(Command::Help),
        other => Err(fill(texts.unknown_command, &[other])),
    }
}

/// Whether something runs. A computer that cannot say is not a computer on which it is off.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum State {
    /// It runs.
    Active,
    /// It does not run.
    Inactive,
    /// The computer could not say.
    Unknown,
}

impl State {
    /// How `systemctl is-active` ends: 0 for a service that runs, 3 for one that does not, 4 for one that is not there.
    fn of_service(status: Option<i32>) -> Self {
        match status {
            Some(0) => Self::Active,
            Some(3 | 4) => Self::Inactive,
            _ => Self::Unknown,
        }
    }

    const fn word(self, texts: &Texts) -> &'static str {
        match self {
            Self::Active => texts.active,
            Self::Inactive => texts.inactive,
            Self::Unknown => texts.unknown,
        }
    }
}

/// What `status` knows. What the computer did not say is missing.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Status {
    /// The file that names the system.
    pub release: String,
    /// The version of the kernel.
    pub kernel: Option<String>,
    /// Whether each block of the system is checked as it is read.
    pub verity: State,
    /// What AppArmor says about itself.
    pub apparmor: Option<String>,
    /// Whether the firewall runs.
    pub firewall: State,
    /// Whether the clock is set over the network with signatures.
    pub time: State,
    /// The driver that sets the speed of the processor.
    pub driver: Option<String>,
}

/// What a program printed, if it ended well and said something.
fn said(probe: &dyn Probe, program: &str, words: &[&str]) -> Option<String> {
    let answer = probe.ask(program, words);
    (answer.status == Some(0) && !answer.text.is_empty()).then_some(answer.text)
}

fn verity(probe: &dyn Probe) -> State {
    if probe.exists("/dev/mapper/usr") {
        return State::Active;
    }
    match said(probe, "lsblk", &["-o", "NAME,TYPE"]) {
        Some(disks) if disks.contains("verity") => State::Active,
        Some(_) => State::Inactive,
        None => State::Unknown,
    }
}

impl Status {
    /// Ask the computer.
    pub fn of(probe: &dyn Probe) -> Self {
        let service = |name| {
            State::of_service(
                probe
                    .ask("systemctl", &["is-active", "--quiet", name])
                    .status,
            )
        };
        let driver = probe.read("/sys/devices/system/cpu/cpu0/cpufreq/scaling_driver");
        Self {
            release: probe.read("/usr/lib/os-release").unwrap_or_default(),
            kernel: said(probe, "uname", &["-r"]),
            verity: verity(probe),
            apparmor: said(probe, "aa-enabled", &[]),
            firewall: service("nftables"),
            time: service("ntpd-rs"),
            driver: driver.map(|name| name.trim().to_string()),
        }
    }

    fn text(&self, texts: &Texts) -> String {
        let ours = ["PRETTY_NAME=", "IMAGE_ID=", "IMAGE_VERSION="];
        let named = |line: &&str| ours.iter().any(|name| line.starts_with(name));
        let mut lines = vec![texts.status.to_string()];
        lines.extend(self.release.lines().filter(named).map(str::to_string));
        let known = |text: &Option<String>| text.clone().unwrap_or(texts.unknown.to_string());
        for (name, value) in [
            (texts.kernel, known(&self.kernel)),
            ("dm-verity", self.verity.word(texts).to_string()),
            ("AppArmor", known(&self.apparmor)),
            (texts.firewall, self.firewall.word(texts).to_string()),
            (texts.time, self.time.word(texts).to_string()),
            ("AMD EPP", known(&self.driver)),
        ] {
            lines.push(format!("{:<10} {value}", format!("{name}:")));
        }
        lines.join("\n")
    }

    /// For programs. What is not known is `null`.
    pub fn to_json(&self, locale: Locale) -> String {
        let release = parse_os_release(&self.release);
        let named = |name: &str| json_text(release.get(name).map(String::as_str));
        let state = |state: State| match state {
            State::Unknown => "null".to_string(),
            known => (known == State::Active).to_string(),
        };
        json(
            "status",
            &[
                ("locale", json_text(Some(locale.code()))),
                ("pretty_name", named("PRETTY_NAME")),
                ("image_id", named("IMAGE_ID")),
                ("image_version", named("IMAGE_VERSION")),
                ("kernel", json_text(self.kernel.as_deref())),
                ("dm_verity_active", state(self.verity)),
                ("apparmor", json_text(self.apparmor.as_deref())),
                ("firewall_active", state(self.firewall)),
                ("nts_active", state(self.time)),
                ("scaling_driver", json_text(self.driver.as_deref())),
            ],
        )
    }
}

fn json_text(text: Option<&str>) -> String {
    text.map_or("null".to_string(), |text| {
        format!("\"{}\"", escape_json(text))
    })
}

fn json(name: &str, parts: &[(&str, String)]) -> String {
    let parts: Vec<String> = parts
        .iter()
        .map(|(name, value)| format!(",\"{name}\":{value}"))
        .collect();
    format!("{{\"schema\":\"beonux.{name}.v1\"{}}}", parts.concat())
}

/// What `doctor` knows. What the computer did not say is missing.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Doctor {
    /// The table of open ports.
    pub ports: Option<String>,
    /// What sbctl says about Secure Boot.
    pub secure_boot: Option<String>,
    /// The version of mise.
    pub mise: Option<String>,
    /// The program behind the name sudo.
    pub sudo: Option<String>,
}

impl Doctor {
    /// Ask the computer.
    pub fn of(probe: &dyn Probe) -> Self {
        Self {
            ports: said(probe, "ss", &["-tulnp"]),
            secure_boot: said(probe, "sbctl", &["status"]),
            mise: said(probe, "mise", &["--version"]),
            sudo: said(probe, "readlink", &["-f", "/usr/bin/sudo"]),
        }
    }

    /// How many ports other computers could reach. The table has one line of headings, and the address is fifth.
    pub fn open_ports(&self) -> Option<usize> {
        let local = |line: &str| {
            let address = line.split_whitespace().nth(4).unwrap_or("");
            address.starts_with("127.") || address.starts_with("[::1]")
        };
        let table = self.ports.as_ref()?;
        Some(table.lines().skip(1).filter(|line| !local(line)).count())
    }

    /// How many things a person should look at: ports that are open or unknown, and a sudo that is not sudo-rs.
    pub fn findings(&self) -> usize {
        let other_sudo = !self.sudo.as_deref().unwrap_or("").ends_with("sudo-rs");
        usize::from(self.open_ports() != Some(0)) + usize::from(other_sudo)
    }

    /// Stops after the ports when they cannot be read.
    fn text(&self, texts: &Texts) -> String {
        let mut text = format!("{}\n{}", texts.doctor, texts.ports);
        let Some(ports) = &self.ports else {
            return text;
        };
        text = format!("{text}\n{ports}");
        for (heading, found) in [
            (texts.secure_boot, &self.secure_boot),
            (texts.mise, &self.mise),
            (texts.sudo, &self.sudo),
        ] {
            let found = found.as_deref().unwrap_or(texts.unknown);
            text = format!("{text}\n{heading}\n{found}");
        }
        text
    }

    /// For programs. What is not known is `null`.
    pub fn to_json(&self, locale: Locale) -> String {
        let ports = self
            .open_ports()
            .map_or("null".to_string(), |ports| ports.to_string());
        json(
            "doctor",
            &[
                ("locale", json_text(Some(locale.code()))),
                ("open_ports", ports),
                ("secure_boot", json_text(self.secure_boot.as_deref())),
                ("mise", json_text(self.mise.as_deref())),
                ("sudo", json_text(self.sudo.as_deref())),
                ("findings", self.findings().to_string()),
            ],
        )
    }
}

/// The answer: how the program ends, what it says, and what went wrong. An empty text is not printed.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct Reply {
    /// The exit status.
    pub status: u8,
    /// For the output.
    pub said: String,
    /// For the errors.
    pub wrong: String,
}

impl Reply {
    fn of(said: String) -> Self {
        Self {
            said,
            ..Self::default()
        }
    }

    /// Another program did the work and spoke for itself. One that did not run, or was stopped, ends with 1 here.
    fn ended(status: Option<i32>) -> Self {
        let status = status.and_then(|status| u8::try_from(status).ok());
        Self {
            status: status.unwrap_or(1),
            ..Self::default()
        }
    }
}

/// Read what was typed and answer. A mistake in what was typed ends with 2.
pub fn execute(words: &[&str], locale: Locale, probe: &dyn Probe) -> Reply {
    let options = match Options::parse(words, locale) {
        Ok(options) => options,
        Err(wrong) => {
            return Reply {
                status: 2,
                wrong,
                ..Reply::default()
            };
        },
    };
    let texts = options.locale.texts();
    match &options.command {
        Command::Version => Reply::of(format!("beonux-ctl {VERSION}")),
        Command::Help => {
            let header = fill(texts.header, &[VERSION]);
            Reply::of(format!("{header}\n\n{}", texts.usage))
        },
        Command::Status if options.json => Reply::of(Status::of(probe).to_json(options.locale)),
        Command::Status => Reply::of(Status::of(probe).text(texts)),
        Command::Doctor => doctor(&options, &Doctor::of(probe)),
        Command::Locale { list } => Reply::of(languages(&options, *list)),
        Command::CheckUpdate => Reply::ended(probe.run("beonux-upgrade", &["check"])),
        Command::Update => Reply::ended(probe.run("sudo", &["beonux-upgrade", "apply"])),
        Command::Dotfiles(repo) => {
            Reply::ended(probe.run("chezmoi", &["init", "--apply", "--", repo]))
        },
    }
}

fn doctor(options: &Options, found: &Doctor) -> Reply {
    let texts = options.locale.texts();
    let said = if options.json {
        found.to_json(options.locale)
    } else {
        found.text(texts)
    };
    let wrong = if found.ports.is_none() {
        texts.no_ports.to_string()
    } else if options.strict && found.findings() > 0 {
        fill(texts.findings, &[&found.findings().to_string()])
    } else {
        String::new()
    };
    Reply {
        status: u8::from(!wrong.is_empty()),
        said,
        wrong,
    }
}

fn languages(options: &Options, list: bool) -> String {
    let (locale, texts) = (options.locale, options.locale.texts());
    if options.json {
        let all = Locale::ALL.map(|each| {
            let (code, posix, name) = (each.code(), each.posix_locale(), each.native_name());
            format!("{{\"code\":\"{code}\",\"posix\":\"{posix}\",\"native_name\":\"{name}\"}}")
        });
        let supported = format!("[{}]", all.join(","));
        let active = json_text(Some(locale.code()));
        return json("locale", &[("active", active), ("supported", supported)]);
    }
    if list {
        let all = Locale::ALL.map(|each| format!("\n  {} - {}", each.code(), each.native_name()));
        return format!("{}{}", texts.locales, all.concat());
    }
    fill(texts.locale, &[locale.code(), locale.native_name()])
}

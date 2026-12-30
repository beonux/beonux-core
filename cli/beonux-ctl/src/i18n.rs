//! The texts of `beonux-ctl` in six languages. UK English is used when the computer asks for another one.
//!
//! Each language is one [`Texts`], so the compiler refuses a language in which a text is missing.

/// The languages of `beonux-ctl`.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum Locale {
    /// English (United Kingdom) - default locale.
    EnGb,
    /// English (United States).
    EnUs,
    /// French (France).
    FrFr,
    /// German (Germany).
    DeDe,
    /// Spanish (Spain).
    EsEs,
    /// Japanese (Japan).
    JaJp,
}

impl Locale {
    /// Complete list of supported locales in canonical order.
    pub const ALL: [Locale; 6] = [
        Locale::EnGb,
        Locale::EnUs,
        Locale::FrFr,
        Locale::DeDe,
        Locale::EsEs,
        Locale::JaJp,
    ];

    /// Return the BCP-47 language tag (for example `"en-GB"`).
    pub const fn code(self) -> &'static str {
        match self {
            Self::EnGb => "en-GB",
            Self::EnUs => "en-US",
            Self::FrFr => "fr-FR",
            Self::DeDe => "de-DE",
            Self::EsEs => "es-ES",
            Self::JaJp => "ja-JP",
        }
    }

    /// Return the POSIX UTF-8 locale identifier (for example `"en_GB.UTF-8"`).
    pub const fn posix_locale(self) -> &'static str {
        match self {
            Self::EnGb => "en_GB.UTF-8",
            Self::EnUs => "en_US.UTF-8",
            Self::FrFr => "fr_FR.UTF-8",
            Self::DeDe => "de_DE.UTF-8",
            Self::EsEs => "es_ES.UTF-8",
            Self::JaJp => "ja_JP.UTF-8",
        }
    }

    /// Return the native display name of the locale.
    pub const fn native_name(self) -> &'static str {
        match self {
            Self::EnGb => "English (United Kingdom)",
            Self::EnUs => "English (United States)",
            Self::FrFr => "Français (France)",
            Self::DeDe => "Deutsch (Deutschland)",
            Self::EsEs => "Español (España)",
            Self::JaJp => "日本語 (日本)",
        }
    }

    /// Parse a BCP-47 tag, POSIX locale, or short language code.
    ///
    /// # Examples
    ///
    /// ```
    /// use beonux_ctl::i18n::Locale;
    ///
    /// assert_eq!(Locale::parse("en_GB.UTF-8"), Some(Locale::EnGb));
    /// assert_eq!(Locale::parse("fr-FR"), Some(Locale::FrFr));
    /// assert_eq!(Locale::parse("ja"), Some(Locale::JaJp));
    /// assert_eq!(Locale::parse("C"), None);
    /// ```
    pub fn parse(input: &str) -> Option<Self> {
        let trimmed = input.trim();
        if trimmed.is_empty() {
            return None;
        }
        // Strip POSIX encoding (`.UTF-8`) and modifier (`@euro`).
        let base = trimmed
            .split(['.', '@'])
            .next()
            .unwrap_or("")
            .replace('_', "-")
            .to_ascii_lowercase();

        match base.as_str() {
            "en" | "en-gb" => Some(Self::EnGb),
            "en-us" => Some(Self::EnUs),
            "fr" | "fr-fr" => Some(Self::FrFr),
            "de" | "de-de" => Some(Self::DeDe),
            "es" | "es-es" => Some(Self::EsEs),
            "ja" | "ja-jp" => Some(Self::JaJp),
            _ => None,
        }
    }

    /// Resolve the active locale from ordered environment variable candidates
    /// (typically `[BEONUX_LANG, LC_ALL, LC_MESSAGES, LANG]`), falling back to
    /// [`Locale::EnGb`].
    pub fn from_env_vars(candidates: &[Option<&str>]) -> Self {
        for cand in candidates.iter().flatten() {
            if let Some(locale) = Self::parse(cand) {
                return locale;
            }
        }
        Self::EnGb
    }
}

/// Everything that the program says, in one language.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Texts {
    /// What the program is, with its version as `{0}`.
    pub header: &'static str,
    /// Every command and every option.
    pub usage: &'static str,
    /// The heading of `status`.
    pub status: &'static str,
    /// The heading of `doctor`.
    pub doctor: &'static str,
    /// Names the kernel.
    pub kernel: &'static str,
    /// Names the firewall.
    pub firewall: &'static str,
    /// Names the signed time from the network.
    pub time: &'static str,
    /// Something runs.
    pub active: &'static str,
    /// Something does not run.
    pub inactive: &'static str,
    /// The computer could not say.
    pub unknown: &'static str,
    /// Heading of the open ports.
    pub ports: &'static str,
    /// The open ports could not be read.
    pub no_ports: &'static str,
    /// Heading of Secure Boot.
    pub secure_boot: &'static str,
    /// Heading of mise.
    pub mise: &'static str,
    /// Heading of sudo-rs.
    pub sudo: &'static str,
    /// Heading of the languages.
    pub locales: &'static str,
    /// The language in use, `{0}` its code and `{1}` its name.
    pub locale: &'static str,
    /// `dotfiles` without a repository.
    pub needs_repository: &'static str,
    /// A word that is no command, `{0}`.
    pub unknown_command: &'static str,
    /// A language that is not here, `{0}`.
    pub unknown_locale: &'static str,
    /// An option without its value, `{0}`.
    pub missing_value: &'static str,
    /// `--strict` found something, `{0}` how often.
    pub findings: &'static str,
}

impl Texts {
    /// All texts, for the tests.
    pub const fn all(&self) -> [&'static str; 22] {
        [
            self.header,
            self.usage,
            self.status,
            self.doctor,
            self.kernel,
            self.firewall,
            self.time,
            self.active,
            self.inactive,
            self.unknown,
            self.ports,
            self.no_ports,
            self.secure_boot,
            self.mise,
            self.sudo,
            self.locales,
            self.locale,
            self.needs_repository,
            self.unknown_command,
            self.unknown_locale,
            self.missing_value,
            self.findings,
        ]
    }
}

impl Locale {
    /// The texts of this language.
    pub const fn texts(self) -> &'static Texts {
        match self {
            Self::EnGb | Self::EnUs => &ENGLISH,
            Self::FrFr => &FRENCH,
            Self::DeDe => &GERMAN,
            Self::EsEs => &SPANISH,
            Self::JaJp => &JAPANESE,
        }
    }
}

/// Put `values` in the places `{0}`, `{1}` and so on of a text.
///
/// ```
/// use beonux_ctl::i18n::fill;
///
/// assert_eq!(fill("{0} ({1})", &["fr-FR", "Français"]), "fr-FR (Français)");
/// ```
pub fn fill(text: &str, values: &[&str]) -> String {
    let mut filled = text.to_string();
    for (place, value) in values.iter().enumerate() {
        filled = filled.replace(&format!("{{{place}}}"), value);
    }
    filled
}

const ENGLISH: Texts = Texts {
    header: "beonux-ctl {0} - says how this Beonux computer stands",
    usage: "Usage:\n\
             \x20 beonux-ctl status [--json]             The version, the protected system, the firewall and the clock\n\
             \x20 beonux-ctl doctor [--json] [--strict]  Open ports, Secure Boot, mise and sudo-rs\n\
             \x20 beonux-ctl check-update                Look for a new version\n\
             \x20 beonux-ctl update                      Install the new version\n\
             \x20 beonux-ctl dotfiles <repository>       Apply your own dotfiles with chezmoi\n\
             \x20 beonux-ctl locale [list]               The language in use, or all of them\n\
             \x20 beonux-ctl version                     The version of this program\n\
             \n\
             Options:\n\
             \x20 --lang <code>                          Answer in en-GB, en-US, fr-FR, de-DE, es-ES or ja-JP\n\
             \x20 --json                                 Answer for programs\n\
             \x20 --strict                               End with 1 when doctor finds something",
    status: "=== Beonux System Status ===",
    doctor: "=== Beonux Security & Hardware Doctor ===",
    kernel: "Kernel",
    firewall: "Firewall",
    time: "NTS Time",
    active: "active",
    inactive: "inactive",
    unknown: "unknown",
    ports: "[1] Listening ports (expected: none):",
    no_ports: "Socket check unavailable. Check that iproute2 is installed.",
    secure_boot: "[2] Secure Boot status:",
    mise: "[3] mise toolchain:",
    sudo: "[4] sudo-rs verification:",
    locales: "Languages of Beonux:",
    locale: "Language in use: {0} ({1})",
    needs_repository: "Usage: beonux-ctl dotfiles <repository>",
    unknown_command: "unknown command: {0}",
    unknown_locale: "this language is not here: {0}",
    missing_value: "this option needs a value: {0}",
    findings: "doctor found {0} thing(s) to look at",
};

const FRENCH: Texts = Texts {
    header: "beonux-ctl {0} - indique l'état de cet ordinateur Beonux",
    usage: "Utilisation :\n\
             \x20 beonux-ctl status [--json]             La version, le système protégé, le pare-feu et l'heure\n\
             \x20 beonux-ctl doctor [--json] [--strict]  Ports ouverts, Secure Boot, mise et sudo-rs\n\
             \x20 beonux-ctl check-update                Chercher une nouvelle version\n\
             \x20 beonux-ctl update                      Installer la nouvelle version\n\
             \x20 beonux-ctl dotfiles <dépôt>            Appliquer vos propres dotfiles avec chezmoi\n\
             \x20 beonux-ctl locale [list]               La langue utilisée, ou toutes les langues\n\
             \x20 beonux-ctl version                     La version de ce programme\n\
             \n\
             Options :\n\
             \x20 --lang <code>                          Répondre en en-GB, en-US, fr-FR, de-DE, es-ES ou ja-JP\n\
             \x20 --json                                 Répondre pour des programmes\n\
             \x20 --strict                               Finir avec 1 si doctor trouve quelque chose",
    status: "=== État du système Beonux ===",
    doctor: "=== Diagnostic de sécurité et du matériel Beonux ===",
    kernel: "Noyau",
    firewall: "Pare-feu",
    time: "Heure NTS",
    active: "actif",
    inactive: "inactif",
    unknown: "inconnu",
    ports: "[1] Ports en écoute (attendu : aucun) :",
    no_ports: "Impossible de lire les ports. Vérifiez qu'iproute2 est installé.",
    secure_boot: "[2] État de Secure Boot :",
    mise: "[3] Outils mise :",
    sudo: "[4] Vérification de sudo-rs :",
    locales: "Langues de Beonux :",
    locale: "Langue utilisée : {0} ({1})",
    needs_repository: "Utilisation : beonux-ctl dotfiles <dépôt>",
    unknown_command: "commande inconnue : {0}",
    unknown_locale: "cette langue n'est pas disponible : {0}",
    missing_value: "cette option demande une valeur : {0}",
    findings: "doctor a trouvé {0} point(s) à vérifier",
};

const GERMAN: Texts = Texts {
    header: "beonux-ctl {0} - sagt, wie es um diesen Beonux-Computer steht",
    usage: "Verwendung:\n\
             \x20 beonux-ctl status [--json]             Version, geschütztes System, Firewall und Uhr\n\
             \x20 beonux-ctl doctor [--json] [--strict]  Offene Ports, Secure Boot, mise und sudo-rs\n\
             \x20 beonux-ctl check-update                Nach einer neuen Version suchen\n\
             \x20 beonux-ctl update                      Die neue Version installieren\n\
             \x20 beonux-ctl dotfiles <Repository>       Eigene Dotfiles mit chezmoi anwenden\n\
             \x20 beonux-ctl locale [list]               Die benutzte Sprache oder alle Sprachen\n\
             \x20 beonux-ctl version                     Die Version dieses Programms\n\
             \n\
             Optionen:\n\
             \x20 --lang <Code>                          Antwort in en-GB, en-US, fr-FR, de-DE, es-ES oder ja-JP\n\
             \x20 --json                                 Antwort für Programme\n\
             \x20 --strict                               Mit 1 enden, wenn doctor etwas findet",
    status: "=== Beonux Systemstatus ===",
    doctor: "=== Beonux Sicherheits- und Hardware-Diagnose ===",
    kernel: "Kernel",
    firewall: "Firewall",
    time: "NTS-Zeit",
    active: "aktiv",
    inactive: "inaktiv",
    unknown: "unbekannt",
    ports: "[1] Offene Ports (erwartet: keine):",
    no_ports: "Die Ports lassen sich nicht lesen. Ist iproute2 installiert?",
    secure_boot: "[2] Status von Secure Boot:",
    mise: "[3] Werkzeuge von mise:",
    sudo: "[4] Prüfung von sudo-rs:",
    locales: "Sprachen von Beonux:",
    locale: "Benutzte Sprache: {0} ({1})",
    needs_repository: "Verwendung: beonux-ctl dotfiles <Repository>",
    unknown_command: "unbekannter Befehl: {0}",
    unknown_locale: "diese Sprache gibt es hier nicht: {0}",
    missing_value: "diese Option braucht einen Wert: {0}",
    findings: "doctor hat {0} Punkt(e) zum Prüfen gefunden",
};

const SPANISH: Texts = Texts {
    header: "beonux-ctl {0} - indica el estado de este ordenador Beonux",
    usage: "Uso:\n\
             \x20 beonux-ctl status [--json]             La versión, el sistema protegido, el cortafuegos y la hora\n\
             \x20 beonux-ctl doctor [--json] [--strict]  Puertos abiertos, Secure Boot, mise y sudo-rs\n\
             \x20 beonux-ctl check-update                Buscar una versión nueva\n\
             \x20 beonux-ctl update                      Instalar la versión nueva\n\
             \x20 beonux-ctl dotfiles <repositorio>      Aplicar tus propios dotfiles con chezmoi\n\
             \x20 beonux-ctl locale [list]               El idioma en uso, o todos los idiomas\n\
             \x20 beonux-ctl version                     La versión de este programa\n\
             \n\
             Opciones:\n\
             \x20 --lang <código>                        Responder en en-GB, en-US, fr-FR, de-DE, es-ES o ja-JP\n\
             \x20 --json                                 Responder para programas\n\
             \x20 --strict                               Terminar con 1 si doctor encuentra algo",
    status: "=== Estado del sistema Beonux ===",
    doctor: "=== Diagnóstico de seguridad y hardware de Beonux ===",
    kernel: "Núcleo",
    firewall: "Cortafuegos",
    time: "Hora NTS",
    active: "activo",
    inactive: "inactivo",
    unknown: "desconocido",
    ports: "[1] Puertos a la escucha (esperado: ninguno):",
    no_ports: "No se pueden leer los puertos. Comprueba que iproute2 está instalado.",
    secure_boot: "[2] Estado de Secure Boot:",
    mise: "[3] Herramientas de mise:",
    sudo: "[4] Verificación de sudo-rs:",
    locales: "Idiomas de Beonux:",
    locale: "Idioma en uso: {0} ({1})",
    needs_repository: "Uso: beonux-ctl dotfiles <repositorio>",
    unknown_command: "comando desconocido: {0}",
    unknown_locale: "este idioma no está disponible: {0}",
    missing_value: "esta opción necesita un valor: {0}",
    findings: "doctor encontró {0} punto(s) que revisar",
};

const JAPANESE: Texts = Texts {
    header: "beonux-ctl {0} - この Beonux コンピューターの状態を表示",
    usage: "使い方:\n\
             \x20 beonux-ctl status [--json]             バージョン、保護されたシステム、ファイアウォール、時刻\n\
             \x20 beonux-ctl doctor [--json] [--strict]  開いているポート、Secure Boot、mise、sudo-rs\n\
             \x20 beonux-ctl check-update                新しいバージョンを探す\n\
             \x20 beonux-ctl update                      新しいバージョンをインストール\n\
             \x20 beonux-ctl dotfiles <repository>       chezmoi で自分の dotfiles を適用\n\
             \x20 beonux-ctl locale [list]               使用中の言語、またはすべての言語\n\
             \x20 beonux-ctl version                     このプログラムのバージョン\n\
             \n\
             オプション:\n\
             \x20 --lang <code>                          en-GB, en-US, fr-FR, de-DE, es-ES, ja-JP のいずれかで表示\n\
             \x20 --json                                 プログラム向けに表示\n\
             \x20 --strict                               doctor が何かを見つけたら 1 で終了",
    status: "=== Beonux システム状態 ===",
    doctor: "=== Beonux セキュリティ・ハードウェア診断 ===",
    kernel: "カーネル",
    firewall: "ファイアウォール",
    time: "NTS 時刻",
    active: "有効",
    inactive: "無効",
    unknown: "不明",
    ports: "[1] 待機中のポート (想定: なし):",
    no_ports: "ポートを確認できません。iproute2 がインストールされているか確認してください。",
    secure_boot: "[2] Secure Boot の状態:",
    mise: "[3] mise ツール:",
    sudo: "[4] sudo-rs の確認:",
    locales: "Beonux の言語:",
    locale: "使用中の言語: {0} ({1})",
    needs_repository: "使い方: beonux-ctl dotfiles <repository>",
    unknown_command: "不明なコマンドです: {0}",
    unknown_locale: "この言語はありません: {0}",
    missing_value: "このオプションには値が必要です: {0}",
    findings: "doctor が確認すべき点を {0} 件見つけました",
};

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_language_is_found_by_each_of_its_names() {
        for language in Locale::ALL {
            assert_eq!(Locale::parse(language.code()), Some(language));
            assert_eq!(Locale::parse(language.posix_locale()), Some(language));
            assert!(!language.native_name().is_empty());
        }
        assert_eq!(Locale::parse("fr_FR.UTF-8@euro"), Some(Locale::FrFr));
        assert_eq!(Locale::parse(""), None);
        assert_eq!(Locale::parse("C"), None);
    }

    #[test]
    fn the_first_language_that_we_speak_wins() {
        let asked = [None, Some("C"), Some("fr_FR.UTF-8"), Some("de")];
        assert_eq!(Locale::from_env_vars(&asked), Locale::FrFr);
        assert_eq!(Locale::from_env_vars(&[None, Some("POSIX")]), Locale::EnGb);
    }

    #[test]
    fn every_language_has_the_same_places_and_the_name_beonux() {
        for language in Locale::ALL {
            for (text, english) in language.texts().all().iter().zip(ENGLISH.all()) {
                assert!(!text.is_empty());
                for place in ["{0}", "{1}"] {
                    assert_eq!(text.contains(place), english.contains(place), "{text}");
                }
                assert!(!text.replace("beonux-ctl", "").contains("beonux"), "{text}");
            }
        }
    }

    #[test]
    fn every_language_names_every_command_and_option() {
        let words = [
            "status",
            "doctor",
            "check-update",
            "update",
            "dotfiles",
            "locale",
            "version",
            "--lang",
            "--json",
            "--strict",
        ];
        for language in Locale::ALL {
            for word in words {
                assert!(language.texts().usage.contains(word), "{language:?} {word}");
            }
        }
    }
}

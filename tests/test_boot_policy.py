"""Regression checks for update targeting and boot approval."""
import configparser
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class BootPolicyTests(unittest.TestCase):
    """Test suite `BootPolicyTests`."""
    def test_no_step_of_the_image_build_hides_its_failure(self):
        """A step that fails stops the build, and a person looks at it."""
        for script in ("mkosi.postinst", "mkosi.finalize"):
            self.assertNotRegex((ROOT / script).read_text(encoding="utf-8"), r"\|\| *(true|:)", script)

    def test_transfer_payloads_only_write_usr_slots(self):
        """Run `test_transfer_payloads_only_write_usr_slots`."""
        found = {}
        for path in (ROOT / "mkosi.extra/usr/lib/sysupdate.d").glob("*.transfer"):
            transfer = configparser.ConfigParser(interpolation=None)
            transfer.read(path)
            target = transfer["Target"]
            if target["Type"] == "partition":
                kind = target["MatchPartitionType"]
                self.assertNotIn(kind, found)
                found[kind] = transfer["Source"]["MatchPattern"]
        self.assertEqual(found, {
            kind: f"%M_@v.{kind}.@u.raw.zst"
            for kind in ("usr", "usr-verity", "usr-verity-sig")
        })

    def test_spare_slots_are_not_hidden_from_systemd(self):
        """systemd-sysupdate 263 leaves NoAuto set on the slot it fills.

        systemd then cannot find the running /usr: the disk stays read-only
        and the boot partition is not mounted. An empty slot needs no mark,
        because its _empty label already makes systemd skip it.
        """
        spare = [path for path in sorted((ROOT / "mkosi.repart").glob("*.conf"))
                 if "Label=_empty" in path.read_text(encoding="utf-8")]
        self.assertEqual(len(spare), 3)
        for path in spare:
            with self.subTest(path=path.name):
                self.assertNotIn("NoAuto=yes", path.read_text(encoding="utf-8"))

    def test_update_exposes_boot_entry_after_partitions(self):
        """Run `test_update_exposes_boot_entry_after_partitions`."""
        transfers = sorted((ROOT / "mkosi.extra/usr/lib/sysupdate.d").glob("*.transfer"))
        uki = configparser.ConfigParser(interpolation=None)
        uki.read(transfers[-1])
        self.assertEqual(uki["Target"]["Type"], "regular-file")
        self.assertEqual(uki["Target"]["PathRelativeTo"], "boot")
        self.assertEqual(uki["Target"]["Path"], "/EFI/Linux")
        # The boot loader counts attempts by renaming this file, and the
        # firmware refuses to rename one that is read-only.
        self.assertTrue(int(uki["Target"]["Mode"], 8) & 0o200, "the boot file is read-only")

    def test_names_are_looked_up_by_resolved(self):
        """The filesystem package ships an empty resolv.conf, which breaks curl and Go programs."""
        steps = (ROOT / "mkosi.postinst").read_text(encoding="utf-8")
        self.assertIn('ln -sfn ../run/systemd/resolve/stub-resolv.conf "${ROOT}/etc/resolv.conf"', steps)

    def test_a_file_that_a_group_may_change_is_closed_by_the_build(self):
        """The checkout of a person can have such files, and ssh refuses to work with them."""
        steps = (ROOT / "mkosi.postinst").read_text(encoding="utf-8")
        command = next(line for line in steps.splitlines() if line.startswith("find ") and "-perm /022" in line)
        with tempfile.TemporaryDirectory() as folder:
            files = [Path(folder) / name for name in ("etc/ssh.conf", "usr/tool")]
            for file, rights in zip(files, (0o664, 0o777), strict=True):
                file.parent.mkdir()
                file.touch()
                file.chmod(rights)
            files[0].parent.chmod(0o775)
            subprocess.run(["bash", "-euc", command], env={"ROOT": folder, "PATH": os.environ["PATH"]}, check=True)
            self.assertEqual([path.stat().st_mode & 0o777 for path in (*files, files[0].parent)], [0o644, 0o755, 0o755])

    def test_no_company_is_asked_for_names(self):
        """Without the empty line systemd would fall back to servers of its own choice."""
        text = "".join(path.read_text(encoding="utf-8") for path in
                       sorted((ROOT / "mkosi.extra/etc/systemd").glob("*/*.conf")))
        self.assertIn("\nFallbackDNS=\n", text)
        self.assertNotIn("\nDNS=", text)

    def test_first_login_is_for_people(self):
        """The login screen's own account has no home folder to fill."""
        unit = configparser.ConfigParser(interpolation=None, strict=False)
        unit.optionxform = str
        unit.read(ROOT / "mkosi.extra/usr/lib/systemd/user/beonux-seed-config.service")
        self.assertEqual(unit["Unit"].get("ConditionUser"), "!@system")

    def test_the_first_window_is_prepared_after_sign_in(self):
        """Behind everything else, never for the login screen, and with an end."""
        unit = configparser.ConfigParser(interpolation=None, strict=False)
        unit.optionxform = str
        unit.read(ROOT / "mkosi.extra/usr/lib/systemd/user/beonux-first-window.service")
        self.assertIn("dms.service", unit["Unit"]["After"])
        self.assertEqual(unit["Unit"]["ConditionUser"], "!@system")
        for key, value in (("Nice", "19"), ("CPUSchedulingPolicy", "idle"), ("IOSchedulingClass", "idle"), ("TimeoutStartSec", "30")):
            self.assertEqual(unit["Service"][key], value)
        self.assertIn(" beonux-first-window.service ", (ROOT / "mkosi.postinst").read_text(encoding="utf-8"))

    def test_the_first_song_finds_the_list_of_formats(self):
        """Once at each sign-in of a person, when nobody waits. What it may see is what an app may see."""
        unit = configparser.ConfigParser(interpolation=None, strict=False)
        unit.optionxform = str
        unit.read(ROOT / "mkosi.extra/usr/lib/systemd/user/beonux-media-list.service")
        self.assertEqual(unit["Unit"]["ConditionUser"], "!@system")
        for key, value in (("Nice", "19"), ("CPUSchedulingPolicy", "idle"), ("IOSchedulingClass", "idle"), ("TimeoutStartSec", "30")):
            self.assertEqual(unit["Service"][key], value)
        self.assertNotRegex(" ".join(unit["Service"]), "Private|Protect")
        self.assertIn(" beonux-media-list.service ", (ROOT / "mkosi.postinst").read_text(encoding="utf-8"))

    def test_start_needs_the_root_partition(self):
        """Without its disk the system stops, instead of going on in memory."""
        settings = configparser.ConfigParser(interpolation=None, strict=False)
        settings.optionxform = str
        settings.read(ROOT / "mkosi.conf")
        self.assertIn("root=gpt-auto", settings["Content"]["KernelCommandLine"].split())
        # With "always" the window manager held 114 MB after the second sign-in, in place of 59.
        self.assertIn("transparent_hugepage=madvise", settings["Content"]["KernelCommandLine"].split())
        # Without it a serial port turns the picture at the start and at the end into text.
        self.assertIn("plymouth.ignore-serial-consoles", settings["Content"]["KernelCommandLine"].split())

    def test_a_build_without_a_profile_is_the_one_that_is_tested(self):
        """mkosi.conf itself names none, because mkosi adds that one to every other."""
        self.assertNotRegex((ROOT / "mkosi.conf").read_text(encoding="utf-8"), r"(?m)^Profiles=")
        self.assertIn("PROFILE ?= x86-64-v3\n", (ROOT / "Makefile").read_text(encoding="utf-8"))
        for name in ("build-local.sh", "test-qemu.sh", "test-vm.sh"):
            self.assertIn('PROFILE="${1:-x86-64-v3}"', (ROOT / "scripts" / name).read_text(encoding="utf-8"), name)

    def test_the_threat_model_names_proofs_that_exist(self):
        """Each name in brackets behind a Lean file is a theorem of that file."""
        text = (ROOT / "docs/THREAT_MODEL.md").read_text(encoding="utf-8")
        named = [(file, name) for file, names in re.findall(r"`(\w+\.lean)` \(([^)]+)\)", text) for name in re.findall(r"`(\w+)`", names)]
        self.assertGreater(len(named), 4)
        for file, name in named:
            with self.subTest(name):
                self.assertRegex((ROOT / "proofs/BeonuxProofs" / file).read_text(encoding="utf-8"), rf"(?m)^theorem {name}\b")

    def test_every_image_for_a_pc_brings_the_sound_of_newer_laptops(self):
        """AMD's laptops need it as Intel's do, and two profiles had been built without it."""
        shared = (ROOT / "mkosi.conf.d/x86-64.conf").read_text(encoding="utf-8")
        self.assertIn("\n    sof-firmware\n", shared)

    def test_a_mac_with_a_t2_chip_gets_past_its_firmware(self):
        """A MacBook Air stayed black with the other value, and started with this one."""
        shared = (ROOT / "mkosi.conf.d/x86-64.conf").read_text(encoding="utf-8")
        self.assertEqual([word for word in shared.split() if word.endswith("early_pci_dma")][-1], "efi=no_disable_early_pci_dma")

    def test_first_boot_entry_has_the_name_updates_use(self):
        """mkosi expands %i in mkosi.conf before a profile sets its own ImageId.

        The entry was then beonux_<version>.efi, which neither an update nor a
        rollback counts as a copy of beonux-v3.
        """
        for profile in ("x86-64-v3", "x86-64-v4", "znver4"):
            with self.subTest(profile=profile):
                text = (ROOT / f"mkosi.profiles/{profile}/mkosi.conf").read_text(encoding="utf-8")
                self.assertRegex(text, r"(?ms)^ImageId=.*^UnifiedKernelImageFormat=%i_%v$")

    def test_efi_leads_to_the_mounted_partition(self):
        """systemd mounts the EFI partition at /boot; our tools look in /efi."""
        root = (ROOT / "mkosi.repart/40-root-rw.conf").read_text(encoding="utf-8")
        self.assertNotRegex(root, r"(?m)^MakeDirectories=.*/efi")
        links = (ROOT / "mkosi.extra/usr/lib/tmpfiles.d/beonux-efi.conf")
        self.assertTrue(links.is_file(), "nothing creates the /efi link")
        self.assertRegex(links.read_text(encoding="utf-8"), r"(?m)^L /efi - - - - boot$")

    def test_starts_from_every_kind_of_usb_drive(self):
        """Many USB 3 drives use uas, and usb-storage leaves those drives to it."""
        config = (ROOT / "mkosi.conf").read_text(encoding="utf-8")
        drivers = config.split("KernelModulesInitrdInclude=\n")[1].split("\n\n")[0].split()
        self.assertIn("uas", drivers)

    def test_no_model_server_starts_by_itself(self):
        """Its package enables a web server for every account, open to any web page.

        mkosi applies presets after mkosi.postinst, so only a preset can keep it off.
        """
        preset = ROOT / "mkosi.extra/usr/lib/systemd/user-preset/10-beonux.preset"
        self.assertTrue(preset.is_file(), "no preset for user services")
        self.assertRegex(preset.read_text(encoding="utf-8"), r"(?m)^disable llama-server\.service$")

    def test_root_is_checked_after_the_disk_has_grown(self):
        """systemd restarts the computer if it checks root while the partition table changes."""
        folder = "usr/lib/systemd/system/systemd-validatefs@sysroot.service.d"
        rule = ROOT / "mkosi.extra" / folder / "after-repart.conf"
        self.assertTrue(rule.is_file(), "nothing orders the check")
        self.assertRegex(rule.read_text(encoding="utf-8"), r"(?m)^After=systemd-repart\.service$")
        initrd = (ROOT / "mkosi.initrd.conf").read_text(encoding="utf-8")
        self.assertIn(f"mkosi.extra/{folder}:/{folder}", initrd)

    def test_the_initrd_asks_until_the_disk_opens(self):
        """Three wrong answers, or more than 90 seconds, ended in a screen that no person could leave (F225, F228)."""
        self.assertIn("\n    initrd\n", (ROOT / "mkosi.initrd.conf").read_text(encoding="utf-8"))
        units = ROOT / "initrd/usr/lib/systemd/system"
        for path, rule in (
            ("systemd-cryptsetup@root.service.d/50-ask-again.conf", "Restart=on-failure"),
            ("systemd-cryptsetup@root.service.d/50-ask-again.conf", "OnFailure=beonux-disk-closed.service"),
            (r"dev-gpt\x2dauto\x2droot.device.d/50-no-limit.conf", "JobRunningTimeoutSec=infinity"),
            ("emergency.service.d/50-say-what-to-do.conf", "ExecStart="),
            ("beonux-keyboard.service", "ExecStart=/usr/lib/beonux/keyboard"),
        ):
            self.assertIn(rule, (units / path).read_text(encoding="utf-8").splitlines(), path)
        wanted = units / "sysinit.target.wants/beonux-keyboard.service"
        self.assertEqual(wanted.resolve(), units.resolve() / "beonux-keyboard.service")

    def test_a_start_does_no_work_for_nothing(self):
        """It unpacked 59 MB of documentation and translated every rule of AppArmor, each time."""
        initrd = (ROOT / "mkosi.initrd.conf").read_text(encoding="utf-8")
        self.assertIn("\nRemoveFiles=\n    /usr/share/doc\n    /usr/share/man\n", initrd)
        parser = (ROOT / "mkosi.extra/etc/apparmor/parser.conf").read_text(encoding="utf-8")
        self.assertIn("write-cache", parser.splitlines())

    def test_mounts_do_not_wait_for_each_other_at_the_start(self):
        """systemd holds mounts back after five changes in a second, and a start has more than that."""
        config = configparser.ConfigParser(interpolation=None)
        config.optionxform = str
        config.read(ROOT / "mkosi.extra/usr/lib/systemd/system.conf.d/50-beonux-mounts.conf")
        name, _, limit = config["Manager"]["ManagerEnvironment"].partition("=")
        self.assertEqual(name, "SYSTEMD_DEFAULT_MOUNT_RATE_LIMIT_BURST")
        self.assertGreaterEqual(int(limit), 20)

    def test_only_a_keyboard_layout_passes(self):
        """Anybody with the disk can write that file, so nothing else of it may reach the system."""
        program = ROOT / "initrd/usr/lib/beonux/keyboard"
        self.assertTrue(program.stat().st_mode & 0o111)
        for text, kept in (
            ("XKBLAYOUT=de\n", "XKBLAYOUT=de\n"),
            ("XKBLAYOUT=de", "XKBLAYOUT=de\n"),
            ("KEYMAP=uk\nPATH=/x\nXKBLAYOUT=gb\n", "KEYMAP=uk\nXKBLAYOUT=gb\n"),
            ("XKBLAYOUT=$(reboot)\n", "old"), ("XKBLAYOUT=" + "a" * 65, "old"), ("KEYMAP=de\n", "old"), ("", "old"),
        ):
            with self.subTest(text), tempfile.TemporaryDirectory() as folder:
                given, result = Path(folder, "given"), Path(folder, "result")
                given.write_text(text, encoding="utf-8")
                result.write_text("old", encoding="utf-8")
                subprocess.run(["bash", program, given, result, Path(folder, "run/french.png")], check=True)
                self.assertEqual(result.read_text(encoding="utf-8"), kept)
                self.assertFalse(Path(folder, "run").exists())

    def test_the_question_for_the_passphrase_speaks_french_when_the_system_does(self):
        """The line comes from the same file, so it makes one link and nothing else."""
        for line, french in (("LANG=fr_FR.UTF-8", True), ("LANG=en_GB.UTF-8", False), ("LANG=$(reboot)", False)):
            with self.subTest(line), tempfile.TemporaryDirectory() as folder:
                given, result, link = Path(folder, "given"), Path(folder, "result"), Path(folder, "run/french.png")
                given.write_text(f"XKBLAYOUT=fr\n{line}\n", encoding="utf-8")
                subprocess.run(["bash", ROOT / "initrd/usr/lib/beonux/keyboard", given, result, link], check=True)
                self.assertEqual(result.read_text(encoding="utf-8"), "XKBLAYOUT=fr\n")
                self.assertEqual(link.is_symlink(), french)

    def test_the_initrd_has_no_message_bus(self):
        """Some starts waited 90 seconds there for a bus that had already ended (F214)."""
        initrd = (ROOT / "mkosi.initrd.conf").read_text(encoding="utf-8")
        for unit in ("dbus.socket", "dbus-broker.service"):
            folder = f"usr/lib/systemd/system/{unit}.d"
            rule = ROOT / "mkosi.extra" / folder / "no-initrd.conf"
            self.assertTrue(rule.is_file(), f"{unit} starts in the initrd")
            self.assertRegex(rule.read_text(encoding="utf-8"), r"(?m)^ConditionPathExists=!/etc/initrd-release$")
            self.assertIn(f"mkosi.extra/{folder}:/{folder}", initrd)

    def test_login_screen_uses_only_installed_qt_modules(self):
        """One import of a module the image lacks stops the whole login screen."""
        patch = (ROOT / "packages/dux-greeter/beonux-fonts.patch").read_text(encoding="utf-8")
        packages = (ROOT / "mkosi.conf").read_text(encoding="utf-8").split()
        if "qt6-5compat" not in packages:
            self.assertNotIn("+import Qt5Compat", patch)

    def test_boot_approval_waits_for_the_trial(self):
        """Approve a boot only through `beonux-upgrade health`, which may take a minute."""
        unit = (ROOT / "mkosi.extra/usr/lib/systemd/system/beonux-health.service").read_text(encoding="utf-8")
        settings = [line.split("=", 1) for line in unit.splitlines() if "=" in line and line[0] != "#"]
        self.assertEqual([v for k, v in settings if k == "ExecStart"], ["/usr/bin/beonux-upgrade health"])
        self.assertGreater(int(dict(settings)["TimeoutStartSec"]), 60)
        self.assertEqual(dict(settings)["RequiredBy"], "boot-complete.target")

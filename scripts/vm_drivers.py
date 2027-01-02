"""Whether an image has the drivers and the firmware that computers of today need.

A virtual machine has none of these devices, so this shows only that the files
are there. That a device works takes a real computer.
"""
import json

from vm_machine import Failure
from vm_times import SESSION

# For each part of a computer: the drivers it needs, and the files that the makers of the parts give for them.
PARTS = {
    "Wi-Fi": ("iwlwifi ath11k_pci ath12k mt7921e mt7925e rtw88_pci rtw89_pci brcmfmac",
              "regulatory.db iwlwifi- ath11k/ ath12k/ mediatek/mt7925/ rtw88/ rtw89/ brcm/"),
    "Bluetooth": ("btusb btintel_pcie hci_bcm4377", "intel/ibt- qca/ mediatek/BT_RAM rtl_bt/"),
    "network cable": ("r8169 r8152 e1000e igc", "rtl_nic/"),
    "graphics": ("amdgpu i915 xe", "amdgpu/ i915/ xe/"),
    "sound": ("snd-hda-intel snd-usb-audio t2bce_audio", "cirrus/ intel/sof/ intel/sof-ipc4/ amd/sof/"),
    "camera": ("uvcvideo", ""),
    "keyboard and trackpad": ("hid-apple hid-magicmouse hid-multitouch i2c-hid-acpi applespi usbhid t2bce_core t2bce_vhci", ""),
    "disks": ("nvme ahci uas usb-storage thunderbolt", ""),
}

# Use the disk's importer, coreutils and util-linux on two temporary folders with synthetic firmware.
MAC_REFRESH = """set -eu
work=$(mktemp -d /var/tmp/beonux-firmware.XXXXXXXX)
trap 'rm -rf "${work:?}"' EXIT
export BEONUX_ROOT="$work/root" BEONUX_START="$work/start"
vendor="$BEONUX_ROOT/sys/class/dmi/id"
source="$BEONUX_START/beonux/mac-files"
name=brcmfmac4355c1-pcie.apple,trial.bin
local_file="$BEONUX_ROOT/var/lib/beonux/firmware/brcm/$name"
mkdir -p "$vendor" "$source"
echo 'Apple Inc.' > "$vendor/sys_vendor"
echo first > "$source/$name"
/usr/libexec/beonux-mac-files
grep -qx first "$local_file"
echo second > "$source/$name"
/usr/libexec/beonux-mac-files
grep -qx first "$local_file"
/usr/libexec/beonux-mac-files --refresh
[[ $(sha256sum < "$source/$name") == "$(sha256sum < "$local_file")" ]]
mv "${source:?}/$name" "${source:?}/unrecognised"
if /usr/libexec/beonux-mac-files --refresh; then exit 1; fi
grep -qx second "$local_file"
"""


def missing(machine):
    """The parts with a driver or a firmware file that is not in the image, each with its name."""
    asks = [f"modinfo -k $(uname -r) {name} >/dev/null 2>&1 || echo '{part}: driver {name}'"
            for part, (names, _) in PARTS.items() for name in names.split()]
    asks += [f"compgen -G '/usr/lib/firmware/{name}*' >/dev/null || echo '{part}: firmware {name}'"
             for part, (_, names) in PARTS.items() for name in names.split()]
    return machine.run("; ".join(asks)).splitlines()


def expect_drivers(machine):
    """Fail with the whole list, not with the first gap."""
    gaps = missing(machine)
    if gaps:
        raise Failure("The image lacks parts that computers need:\n" + "\n".join(gaps))
    (machine.results / "mac-firmware-refresh.log").write_text(machine.run(MAC_REFRESH) + "\n", encoding="utf-8")


def expect_doctor(machine):
    """Keep the signed-in desktop's own report and require a clean result on the fresh image."""
    status, report = machine.try_run(f"{SESSION} dms doctor --json", 60)
    (machine.results / "desktop-doctor.json").write_text(report + "\n", encoding="utf-8")
    if status:
        raise Failure(f"The desktop checks failed ({status}): {report}")
    try:
        data = json.loads(report)
        summary = data["summary"]
    except (ValueError, KeyError, TypeError) as error:
        raise Failure(f"The desktop checks returned an unreadable report: {error}") from error
    if summary["errors"] or summary["warnings"] or not summary["ok"] or not data["results"]:
        raise Failure(f"The desktop checks found problems: {summary}")

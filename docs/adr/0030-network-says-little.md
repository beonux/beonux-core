# The network learns as little as possible

- Status: Accepted
- Date: 2026-12-28
- Plan: D46, D62, D63, D105

## Context

A computer that looks for printers, or asks an outside server for each name, tells others about itself.

## Decision

The server of the network looks up names, and nobody else. Cloudflare is a switch in System Settings and off at first. Printing works on paper and to a PDF, and the print service answers this computer alone. Beonux listens for printers only while the Printers page is open.

## Consequences

- The rule of the firewall for printers closes after five minutes at most.
- When the switch is on, the router is not asked, and nothing is asked in the clear.
- NetworkManager was to be compared with iwd and systemd-networkd. The image has iwd.

## Evidence

`mkosi.extra/etc/systemd/resolved.conf.d/10-beonux.conf`, `mkosi.extra/usr/lib/systemd/system/beonux-find-printers.service`, `mkosi.extra/usr/share/beonux/printing/`, `tests/test_printing.py` and `tests/test_boot_policy.py`.

# People add apps from Flathub, and the browser is Chrome

- Status: Accepted
- Date: 2026-12-28
- Plan: D9, D27, D38, D42, D57, D112, D114

## Context

The system itself is read-only, so apps need a way of their own. The dock needs a browser: "a browser is the minimum to display".

## Decision

Bazaar installs apps from Flathub. The browser in the dock and in the welcome is Chrome, which comes from Flathub when the person asks for it. The terminal is kitty. The dock has the order of Apple's: files, launcher, browser, terminal, store, settings. Saved passwords lie in `gnome-keyring`, which the login password opens.

## Consequences

- Bazaar and what came with it were estimated at 357 MB, of which its web engine takes 143 MB.
- Until a browser is installed, its place in the dock opens the welcome.
- Tools for developers leave the base image and become add-ons. claude-squad is gone.

## Evidence

`mkosi.conf`, `mkosi.extra/usr/share/applications/org.beonux.Browser.desktop` and `tests/test_default_apps.py`.

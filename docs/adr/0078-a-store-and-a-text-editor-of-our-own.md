# Beonux has a store and a text editor of its own, and apps are named by what people do

- Status: Accepted
- Date: 2027-01-01
- Plan: D346, D347, D348, D349, D350, D353

## Context

The owner used Beonux on a laptop for the first time. In System Settings no text editor was chosen. The page Apps showed names that say nothing to most people, with tools for programmers between office apps. Bazaar shows all of Flathub, with apps that nobody tried on Beonux. The owner wants a smaller store, mostly apps in Rust, and a place for people who write apps.

## Decision

- **Beonux gets a Text Editor of its own**, in Rust, in `beonux/beonux-text-editor`.
- **Apps are named by what a person does**, with the name of the app below: Documents, Spreadsheets, Presentations, Edit PDFs, Remote Desktop. Zed, Helix, Nushell, Zellij and Atuin leave the page. Apps are also offered in the launcher, when a file needs one, and on the first day.
- **Beonux gets a store of its own**, in `beonux/beonux-app-store`. It shows a signed list of about 25 apps, mostly in Rust, each tried on Beonux. Flathub keeps building and hosting them.
- **Bazaar leaves the image**, and the store shows only the apps of the list. This changes [record 0025](0025-apps-from-flathub.md). The advice was to show the rest of Flathub too, marked as not tried.
- **0.0.1 waits for both apps.** The advice for the store was 0.0.2. Asked again late on 1 January, the owner chose to wait for both, also when the day moves.
- **The store is called "Apps".** In 0.0.1 its list is only inside the image, which is signed as a whole. So there is no list from the internet and no second key.
- **Apps updates the installed apps once a day**, and asks when an update wants more rights. Nothing else would do it without Bazaar.
- **RustDesk and Signal are not on the list.** RustDesk speaks only X11, which Beonux does not have. Signal warned that it keeps its keys unencrypted.

## Consequences

- Bazaar stays until the new store works on an image. Then the background list of [record 0077](0077-what-the-owner-decided-for-the-night-to-2-january.md) goes too.
- An app that is not on the list needs the command `flatpak`. The handbook says how.
- Each app on the list is tried again for every release. That is work that Bazaar did not ask for.
- We host no apps, so we need no build servers for them. Flathub also decides when an app gets its update.
- No text says that the apps are safe. They were tried, not searched for faults in their security.

## Evidence

The owner's answers in three forms, 2027-01-01: "0.0.1, Codex starts now"; "By what you do", "Take out all five"; "Our list, Flathub's files", "In 0.0.1", "Out, only our apps", "Yes, create it". Later: "Wait for both". The name and the list inside the image are the owner's answers to the session beonux-a9 at 23:05. The owner's words on the store are in the message before the last form.

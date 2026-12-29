# ADR-018 — Desktop updates: Mozilla's updater, an OceanMail update server, and a separate extension channel

Status: ACCEPTED (owner, 2026-12-07 15:44 AKST: answered all four open questions; see "Owner answers"). Owner direction given 2026-12-07 (AKST).
Date: 2026-12-07
Authority requested: owner.
Builds on:
- Desktop decision 0005 (Thunderbird ESR plus the OceanMail extension; ESR only, because the extension uses Experiment APIs);
- ADR-010 (Desktop runs on crew laptops; boats are often offline);
- ADR-017 (PROPOSED: phones and tablets use a Station-served web app; its updates are changed files from the Station).

Related: Desktop issue #45 (built-in updates, rescoped by this ADR), Desktop PR #44 (branding, reworked so Mozilla's files stay untouched), Desktop PR #54 (153.8.0esr base), Desktop issue #33 (distribution and hosting), project PR #28 (owner direction on signed software updates).

## Context

The Desktop packages ship Thunderbird ESR with its updater removed and `DisableAppUpdate` set, and OceanMail has no updater of its own, so every new build is a manual reinstall of about 190 MB. Desktop #45 proposed an OceanMail updater that swaps the whole app folder, plus a Station grid channel for critical fixes. Desktop #44 additionally rebranded Thunderbird by editing files inside it (omni.ja, icons, application.ini) and hid the update UI.

Owner criteria (2026-12-07): small install, very small updates; an extension or a full fork are both acceptable.

Two facts decide the design:
1. Mozilla publishes signed partial updates (MAR files) for supported ESR upgrades. Sizes vary by source build, platform and locale. For example, Mozilla lists a 9 MB Linux x86-64 en-US partial from 153.7.0esr to 153.8.0esr and an 80 MB complete MAR for 153.8.0esr. Thunderbird's own updater verifies Mozilla's signature on each MAR with keys built into the program.
2. A partial patch applies only to files that are exactly as Mozilla shipped them. If a file was edited, the partial fails and the updater falls back to a full download, which also overwrites the edit.

Owner decision (2026-12-07): keep Mozilla's updater and leave the update button visible; point it at an OceanMail update server; updates happen only over real Internet.

## Decision

1. **Thunderbird updates use Mozilla's updater, unchanged.** The packages keep Mozilla's updater files. The enterprise policy `AppUpdateURL` in `distribution/policies.json` points the updater at an OceanMail update server instead of Mozilla's, replacing `DisableAppUpdate`.
2. **The OceanMail update server decides which version is offered.** It answers the updater's check with Mozilla's own update description, naming Mozilla's signed partial and complete MARs (relayed or mirrored, never rebuilt). It offers an ESR build only after the OceanMail extension has passed its tests on that build, and can hold one back. It cannot inject code: the updater rejects any MAR without Mozilla's signature.
3. **Mozilla's files stay untouched.** Packaging adds files only outside Mozilla's update payload (`distribution/`, the OceanMail launcher, the extension, the theme, installer art). No edits to omni.ja, `application.ini`, `chrome/icons` or binaries. Consequence: window titles and menus show Thunderbird's names; OceanMail branding lives in the theme, the extension, the launcher, the installer and the About-window distribution line.
4. **Update button stays visible. Internet only.** The HF path and the Station grid carry no IP route to the update server, so an update check made offline simply fails and nothing is offered. Thunderbird updates are not carried over the grid.
5. **The extension updates separately.** The OceanMail extension carries its own `update_url` pointing at the same OceanMail server. This channel is Internet-only, as decided in [Desktop issue #45](https://github.com/OceanMail/oceanmail-desktop/issues/45). An extension update is the extension package alone, kilobytes to low megabytes, and does not wait for a Thunderbird update.
6. **ESR channel only.** Release-channel Thunderbird is expected to stop allowing Experiment APIs; the update server offers ESR builds only.

## Consequences

- When a compatible partial is offered and applies, the Thunderbird download is smaller than a complete MAR or a full OceanMail reinstall. Extension fixes are distributed independently.
- OceanMail runs an update server (static files are enough: update descriptions plus extension manifests and packages).
- Desktop #44 drops its in-Thunderbird rebrand; Desktop #45 is rescoped to the update server, the policy change, restoring the updater files and the extension channel.
- Mozilla remains the only party able to sign Thunderbird code; OceanMail controls timing only.
- Phones and tablets are unaffected (ADR-017: Station-served web app).

## Open questions (owner) — answered 2026-12-07

1. **Update server name and host.** Depends on the domain decision (ADR-011 and Desktop #33). Static hosting on the Server VPS is the simplest.
2. **Release gate.** How long after a Mozilla ESR release OceanMail offers it, and who approves the release (proposal: offer after the extension test suite passes on the new build; security releases same day when tests pass).
3. **Extension signing.** The extension is loaded unsigned today. Project PR #28 asks for signed software updates. Options: sign extension packages with an OceanMail release key checked by the extension loader, or rely on HTTPS plus the hash in the update manifest until a key-custody decision exists (Server key custody is deferred).
4. **Linux install location.** The Linux package installs under `/opt`, which a user-run updater cannot write. Options: a user-owned install location, or Linux updates through the package manager only.

## Owner answers (2026-12-07 15:44 AKST)

1. **Host:** static files on the Hetzner Server VPS at `updates.oceanmail.fyi` (`oceanmail.fyi` is the website and server domain, owner 2026-12-29; movable later).
2. **Release gate:** offer a new Mozilla ESR build once the extension test suite passes on it; security releases the same day when tests pass; the owner approves each release by merging its release PR.
3. **Extension signing:** HTTPS plus a SHA-256 hash in the update manifest for now; add an OceanMail release-key signature once key custody is decided.
4. **Linux:** install into a user-owned folder so Mozilla's partial updates work, as on Windows and macOS. No apt repository at the start.


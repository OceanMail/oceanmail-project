# ADR-017 — Phone and tablet client: Station-served web UI

Status: PROPOSED (drafted 2026-12-07 at the owner's request; not accepted).
Date: 2026-12-07
Builds on: ADR-003 (Client/Station/Server boundaries), ADR-010 (mounted Station, Clients on crew devices), ADR-013 (Station LAN API authentication; webmail allowed during Station development), ADR-016 (notice → approve → transit).
Related: Desktop decision 0005 (Thunderbird foundation, unchanged), Desktop `docs/EXPERIMENT_API_INVENTORY.md`, Station `docs/STATION_STATUS_API.md`.

## Context

ADR-010 puts the OceanMail client on laptops, phones and tablets. Laptops are covered by OceanMail Desktop (Thunderbird ESR plus the OceanMail extension). Phones and tablets are not:

- Thunderbird for Android has no extension API; its K-9-based code is being rebuilt during 2026. Thunderbird for iOS is in TestFlight only.
- No open-source mobile mail client offers an extension API (review 2026-12-07). Forking one means owning a full mobile mail app on two platforms.
- OceanMail-specific behaviour cannot be skipped on phones: the Available view with per-message approval before grid transit (ADR-016), truthful delivery evidence (sent ≠ delivered ≠ read), and Station link/radio status.
- Owner criterion (2026-12-07): small install and very small updates. A native app's updates are full app-store packages; a Station-served page costs the device nothing to install, and an update is only the changed files, downloaded from the Station over the boat LAN.

Analogy: instead of printing and mailing a new rule book to every crew member's phone each time, the boat's post office keeps the one copy on its own notice board, and phones just read the board.

## Decision (proposed)

1. **OceanMail views live on the Station as a web app.** The Station serves an installable web app (PWA) with the OceanMail-specific views: Available with approve/decline and the ADR-016 auto-approve settings, Sent evidence for the user's own messages (ADR-013 account-scoped routes), and Station link/radio status. It uses the same Station API as Desktop; no separate back end.
2. **Same security as Desktop.** Served only on the ADR-013 TLS listener; the device enrolls with the ADR-013 pairing code and proves possession of a non-extractable browser-held WebCrypto key. Account-scoped views require the separate ADR-013 account grant. No plain HTTP on the LAN.
3. **Plain mail reading and writing on phones** (phase 1): any stock IMAP/SMTP app pointed at the Station. The OceanMail views stay in the web app. A full webmail on the Station is a separate choice (below), not part of this decision.
4. **Desktop is unchanged.** Thunderbird ESR plus extension stays the laptop client (decision 0005). Where a Desktop view and a web view show the same thing, both use the same Station API as their source.
5. **Small updates.** The web app ships inside the Station package. Devices fetch only changed files, cached by the browser. Over HF only Station-relayed, KB-sized OceanMail-code updates are realistic.

## Webmail base (open; decide separately)

| Option | For | Against |
|---|---|---|
| A. Own minimal UI on the Station API | Smallest attack surface and size; exactly our views | We build compose/read/search ourselves |
| B. Roundcube plus an OceanMail plugin | Mature, active team, plugin hooks, any browser | Frequent CVEs, two exploited in the wild (CVE-2025-49113, CVE-2026-48842); PHP and a database on the Station (~200 MB, 150–250 MB RAM) |
| C. SnappyMail plus a plugin | AGPL like OceanMail; ~50 MB, ~50 MB RAM, 138 KB JS | One maintainer; dormant 2024–2026, revived Nov 2026 |

Recommendation: phase 1 ships only the OceanMail views (no webmail). Revisit A vs B after the Station TLS listener exists.

## Open questions

- **Certificate trust on phones.** ADR-013 trusts a Station-local CA. Desktop installs it in its own profile; a phone browser needs the CA installed as a user certificate (iOS: configuration profile; Android: user CA, which some apps ignore). This is awkward for crew. Options: guided CA install during pairing; a native wrapper app that pins the CA; a public certificate for a Station name obtained while online (ADR-013 option F, rejected for offline renewal; certificate lifetimes are shrinking). Needs a decision before implementation.
- Push notifications for new Available items while the phone is on the boat LAN without Internet (web push needs a push service on the Internet).
- Whether the Station web app replaces some Desktop extension views later, which would shrink the Desktop Experiment surface.

## Consequences if accepted

- New Station component: static web app plus the existing API; Station packaging carries it.
- ADR-013 webmail-during-development clause stays; this ADR covers the permanent OceanMail views, not webmail.
- Desktop gains no new dependency.

# ADR-017 — Phone and tablet client: Station-served web UI

Status: ACCEPTED (owner, 2026-12-07 15:48 AKST), with webmail shipping for general use (see point 3).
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

## Decision

1. **OceanMail views live on the Station as a web app.** The Station serves an installable web app (PWA) with the OceanMail-specific views: Available with approve/decline and the ADR-016 auto-approve settings, Sent evidence for the user's own messages (ADR-013 account-scoped routes), and Station link/radio status. It uses the same Station API as Desktop; no separate back end.
2. **Same security as Desktop.** Served only on the ADR-013 TLS listener; the device enrolls with the ADR-013 pairing code and proves possession of a non-extractable browser-held WebCrypto key. Account-scoped views require the separate ADR-013 account grant. No plain HTTP on the LAN.
3. **Plain mail reading and writing on phones:** Station webmail ships for general use (owner, 2026-12-07 15:48 AKST; may be phased out later), alongside any stock IMAP/SMTP app pointed at the Station. The webmail base is chosen separately (below).
4. **Desktop is unchanged.** Thunderbird ESR plus extension stays the laptop client (decision 0005). Where a Desktop view and a web view show the same thing, both use the same Station API as their source.
5. **Small updates.** The web app ships inside the Station package. Devices fetch only changed files, cached by the browser. Over HF only Station-relayed, KB-sized OceanMail-code updates are realistic.

## Certificate trust on phones (owner agreed 2026-12-07)

- **No plain HTTP on the boat LAN.** Service workers (offline/installable app) and WebCrypto keys need a secure context, and HTTP exposes credentials and mail to anyone on the boat or marina Wi-Fi (ADR-009, ADR-013).
- **Primary for browsers: a public Let's Encrypt certificate.** Each Station gets a name under `oceangrid.fyi`; the Station answers that name on the boat LAN itself, so it resolves offline.
- **Renewal through the Server.** The Station sends its certificate request to the Server; the Server completes the DNS challenge and returns the certificate. The exchange is a few KB, so it can travel over Starlink, shore Internet, or HF via a gateway. Renew at one third of lifetime (90 days today; Let's Encrypt plans 45 days by 2028).
- **Fallback: the Station-local CA (ADR-013).** Used if a Station cannot renew before expiry. Desktop always uses the Station-local CA.
- Domain: Station names live under `oceangrid.fyi` (owner 2026-12-29, Q93, replacing `oceanmail.fyi` of 2026-12-08), e.g. `<callsign>.oceangrid.fyi`; exact label shape follows ADR-011 Station naming. The domain is configuration, not hard-coded. The Server needs API access to its DNS.

## Webmail base (decided 2026-12-07: A)

| Option | For | Against |
|---|---|---|
| A. Own minimal UI on the Station API | Smallest attack surface and size; exactly our views | We build compose/read/search ourselves |
| B. Roundcube plus an OceanMail plugin | Mature, active team, plugin hooks, any browser | Frequent CVEs, two exploited in the wild (CVE-2025-49113, CVE-2026-48842); PHP and a database on the Station (~200 MB, 150–250 MB RAM) |
| C. SnappyMail plus a plugin | AGPL like OceanMail; ~50 MB, ~50 MB RAM, 138 KB JS | One maintainer; dormant 2024–2026, revived Nov 2026 |

Webmail ships for general use (owner, 2026-12-07). Base: **A, our own minimal UI on the Station API, for now** (owner, 2026-12-07 15:52 AKST).

## Open questions

- Push notifications for new Available items while the phone is on the boat LAN without Internet (web push needs a push service on the Internet).
- Whether the Station web app replaces some Desktop extension views later, which would shrink the Desktop Experiment surface.

## Consequences if accepted

- New Station component: static web app plus the existing API; Station packaging carries it.
- ADR-013 webmail-during-development clause stays; this ADR covers the permanent OceanMail views, not webmail.
- Desktop gains no new dependency.

# Architecture Decision Records

Major organization-level architectural decisions live here. Smaller decisions belong in root `DECISIONS.md`.

Current ADRs:

- [`ADR-001-project-documentation-authority.md`](ADR-001-project-documentation-authority.md) — central project spine and authority boundary.
- [`ADR-002-hermes-mercury-upstream-first.md`](ADR-002-hermes-mercury-upstream-first.md) — HERMES/Mercury upstream-first communications foundation.
- [`ADR-003-client-station-server-boundaries.md`](ADR-003-client-station-server-boundaries.md) — Client/Station/Server/Infrastructure separation and external-mail boundary ownership.
- [`ADR-004-station-store-transport-grid-control.md`](ADR-004-station-store-transport-grid-control.md) — Station STORE/TRANSPORT versus GRID/CONTROL separation, including relay/gateway/OChat placement and superseded Priority-era details.
- [`ADR-005-delivery-evidence-and-repair.md`](ADR-005-delivery-evidence-and-repair.md) — authoritative delivery evidence, stable logical message identity, patient query-before-retry behavior, bounded reinjection, and future bounded relay-copy semantics.
- [`ADR-006-centralized-public-internet-mail-boundary.md`](ADR-006-centralized-public-internet-mail-boundary.md) — centralized public SMTP/MX authority while preserving decentralized native OMail.
- [`ADR-007-hf-link-capacity-tiers-and-survival-mode.md`](ADR-007-hf-link-capacity-tiers-and-survival-mode.md) — progressive HF capacity tiers, survival-mode suppression, and bounded high-value relay eligibility.
- [`ADR-008-four-band-scheduling-and-channel-use.md`](ADR-008-four-band-scheduling-and-channel-use.md) — Bands 0–3, capped control/route-establishment exception, remaining-time ordinary payload, unreserved shared broadcasts, Server promotion, and single-radio channel behavior.

- [`ADR-009-personal-traffic-and-encryption.md`](ADR-009-personal-traffic-and-encryption.md) — ordinary mail metadata/control in Band 2, public Bands 0/1/3, and mandatory encryption for personal Band 2 traffic, clear OCP framing, and authenticated public Station updates.
- [`ADR-010-station-deployment-model.md`](ADR-010-station-deployment-model.md) — permanently mounted ARM64 Station as the primary deployment, Clients on user devices, a standalone Station package as the alternative, no companion laptop Station.
- [`ADR-011-addressing-and-naming.md`](ADR-011-addressing-and-naming.md) — flat public addresses, call-sign Grid addresses, vessel accounts with Gmail-style `+tag` role filters, no source routing, separate mail and web domains.
- [`ADR-012-station-radio-profiles-and-shared-radio-use.md`](ADR-012-station-radio-profiles-and-shared-radio-use.md) — radio profiles (shared SSB, secondary receiver, dedicated transceiver, split transmit/receive), hosts including an intermittent laptop Station, network-wide deterministic rendezvous windows, rules for borrowing a shared radio, testing by platform profiles and hardware-edge fakes.
- [`ADR-013-station-lan-api-authentication.md`](ADR-013-station-lan-api-authentication.md) — ACCEPTED 2026-12-05: Station LAN API authentication for crew devices (Station-local CA, pairing code, device-key tokens, account-bound Sent evidence).
- [`ADR-014-thin-framing-custody-layer-on-mercury-arq.md`](ADR-014-thin-framing-custody-layer-on-mercury-arq.md) — ACCEPTED 2026-12-06: OCP (OceanMail Custody Protocol), the thin framing and custody layer on Mercury's ARQ, is OceanMail's chosen transport layer; C1 stays the running path until OCP is switched on.
- [`ADR-015-account-home-crew-join-leave-and-purge.md`](ADR-015-account-home-crew-join-leave-and-purge.md) — PROPOSED: the Server is the account home, the Station holds a bounded working copy, crew change boats by re-pairing, and a departure date plus grace period ends in a purge the admin can schedule but not read.
- [`ADR-016-station-keys-and-boat-to-boat-delivery.md`](ADR-016-station-keys-and-boat-to-boat-delivery.md) — ACCEPTED 2026-12-05: per-Station encryption keys in a Server-signed offline directory, one sealed object wrapped to each destination Station and the Server (no master key), notice/approve/transit with per-user auto-approve checkboxes.
- [`ADR-017-phone-and-tablet-client-station-web-ui.md`](ADR-017-phone-and-tablet-client-station-web-ui.md) — PROPOSED: phones and tablets get OceanMail views (Available/approve, Sent evidence, link status) from a Station-served web app over ADR-013 TLS; stock IMAP apps for plain mail; webmail base open.
- [`ADR-018-desktop-updates-mozilla-updater-and-oceanmail-update-server.md`](ADR-018-desktop-updates-mozilla-updater-and-oceanmail-update-server.md) — PROPOSED: Desktop keeps Mozilla's updater pointed at an OceanMail update server that relays Mozilla's signed partial patches; Mozilla's files stay untouched; Internet only; the extension updates on its own channel.
- [`ADR-019-server-implementation-stack.md`](ADR-019-server-implementation-stack.md) — ACCEPTED 2026-12-07: the Server is Rust + axum + PostgreSQL behind a Postfix mail edge, one deployable first; contract, key custody and at-rest encryption decided elsewhere.
- [`ADR-020-rust-ocp-crate-in-station-repository.md`](ADR-020-rust-ocp-crate-in-station-repository.md) — ACCEPTED 2026-12-07: the production Rust OCP is the `ocp/` workspace crate in the Station repository, re-exported by the Station and usable by the Server.
- [`ADR-021-versioning-and-compatibility.md`](ADR-021-versioning-and-compatibility.md) — ACCEPTED 2026-12-07: SemVer 2.0.0 per repository with `+BUILD`, protocol/format versions of their own, platform version mapping, and a compatibility table in `docs/compatibility/COMPATIBILITY.md`.

Historical accepted decisions currently preserved under `oceanmail-desktop/docs/decisions/` remain rationale sources until individually migrated or indexed here. Where they conflict with ADR-001 on documentation authority, ADR-001 supersedes that authority claim while preserving the underlying product decision unless separately superseded.

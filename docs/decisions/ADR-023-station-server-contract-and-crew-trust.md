# ADR-023 — Station–Server contract and crew sign-in through the Server

Status: ACCEPTED (owner answers on project issues #35, 2026-12-07 15:52 AKST, and #37, 2026-12-07 16:00 AKST).
Date: 2026-12-08
Authority: owner.
Builds on: ADR-009 (authenticated, encrypted links), ADR-013 (Station LAN authentication, account grants), ADR-014 (OCP is the item protocol), ADR-015 (Server is the account home), ADR-019 (Server stack).

Related: project issues #35 and #37 (the questions), Server issue #11 (holder confirmation, answered A), Server PR #10 (Station registry, CA, mTLS listener), Station PR #57 (mail packaging).

## Decision

### Station ↔ Server (issue #35, option A)

1. **Mutual TLS.** At registration the Server issues the Station a client certificate from the Server's Station CA. That certificate identifies the Station on every later connection and can be revoked at the Server.
2. **Two channels, one identity.** A standard Internet protocol over the mutual-TLS identity carries mail items; the Server never speaks OCP (amended by [ADR-025](ADR-025-ocp-scope-rf-only-and-encrypted-gateway-server-leg.md), 2026-12-08; originally "OCP over TLS"). A small HTTPS API carries control: key records and revocations (ADR-016/022), account sync (ADR-015 join, leave, purge), telemetry.
3. **Registration** is approved by hand by an OceanMail operator at the Server for now.

### Crew sign-in on a Station (issue #37, closest to option B, extended)

4. **Users authenticate against the Server**, not against a password typed on the Station. That sign-in establishes a trust relationship between the user and the Station that persists until the user or the Server cancels it. The trust may be rotating (renewed credentials) rather than permanent.
5. **More than one Station.** A user who registers at another Station chooses either to make it their only Station (the previous Station's trust is cancelled) or to stay connected on both, at a cost to their quota budget.
6. **No crew passwords typed on the Station as the normal path.** Whatever the Station needs to check a crew member locally (for example the IMAP credential behind ADR-013 account grants) is provisioned from the Server through that trust. A local-only account remains an offline fallback for lab and bootstrap use.
7. **The Server side** follows Server issue #11: a Station's join notice creates a pending grant that the user confirms with their own Server login; departures apply at once. Holder-signed joins with device keys are the later target.

## Consequences

- The Station registration client (generate key and CSR, register, show the CSR fingerprint, poll, store the certificate, pin the Server CA) is the next Station–Server job.
- Station mail packaging needs a provisioning path for crew credentials from the Server; until the contract exists the lab keeps local accounts.
- Open details for later ADRs or specs: the shape of the rotating trust (lifetime, renewal over HF), quota accounting for users on two Stations, and the control API schema.

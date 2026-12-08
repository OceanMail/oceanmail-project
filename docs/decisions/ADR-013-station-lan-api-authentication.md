# ADR-013 — Station LAN API authentication for crew devices

Status: ACCEPTED (owner decision 2026-12-05). Not yet implemented; the Station API stays loopback-only until the implementation lands.
Date: 2026-12-05
Authority: owner decision 2026-12-05 (accepted with the defaults below).
Builds on: ADR-003 (Client/Station/Server boundaries), ADR-009 (Client ↔ own ship Station is always application-connection encrypted and authenticated; local-network security alone is insufficient), ADR-010 (mounted Station, Clients on crew devices).
Related: [identity workstream](../../workstreams/identity-accounts.md), [Station/client implementation gates](../specifications/station-client-implementation-gates.md), Station `docs/PHASE4J_AUTH_FOUNDATION.md` and `docs/STATION_STATUS_API.md`.

## Context

The Station HTTP API binds loopback only. ADR-010 puts the Desktop on laptops, phones and tablets, so the API must be reachable on the boat network. ADR-009 already settles *that* the connection is encrypted and authenticated; it does not pick *how*. Phase 4J proved the permission model (explicit Station permissions, explicit per-account grants, role and device trust grant nothing) with operator-written runtime bearer tokens, which are lab-only: no enrollment, no device binding, no revocation without restart, and they would cross the LAN in plain HTTP.

Two concrete needs drive this now:

1. Crew devices need the read-only link/radio status and evidence views (Station PR "Read-only link/radio status and evidence-trail API").
2. Desktop's Sent view needs per-message evidence for *the user's own* mail. Today the only evidence permission is vessel-wide (`outbound_evidence_read`), because the Station records no binding between an observed message and the account that submitted it.

Constraints: boats are often offline, so no public certificate authority, no cloud identity provider and no Server round trip at enrollment. The Station must keep working with only its own hardware. The Station should not hold reusable secrets at rest while the storage/key-separation gate is open.

Analogy: the Station is the boat's post office. Today it only serves people standing inside the building (loopback). This ADR decides how crew get a key card for the front door (enrollment), how the door knows the card is real and not copied (device-bound proof), and which rooms each card opens (permissions and account grants).

## Decision

### 1. Transport: TLS with a Station-local certificate authority

- On first boot each Station generates its own small certificate authority and a server certificate for its LAN names and addresses. No public CA, no Internet needed.
- Clients trust only that Station's CA, learned during pairing (step 2). The CA is installed into the OceanMail Desktop profile's own certificate store, never machine-wide, so a stock Thunderbird on the same computer is unaffected (Desktop coexistence rule). Native mobile apps pin it.
- Plain HTTP is never served on a non-loopback address. Loopback keeps working for on-Station tools.

### 2. Enrollment: one-time pairing code, device-generated key

- Someone holding `station_admin` starts pairing on the Station (local console, the Station's own web page on loopback/AP, or an already paired admin device). The Station shows a short one-time code and the CA fingerprint, valid for a few minutes, single use. A QR code carries both.
- The new device generates an Ed25519 key pair; the private key never leaves the device. It sends the public key and the code over TLS, and checks the CA fingerprint it was shown.
- The Station records `device_id`, public key, enrolling admin, time, and the permissions the admin chose. Only public material is stored, so this record holds no secret at rest.

### 3. Requests: short-lived tokens from device-key challenge

- A device obtains an access token by signing a fresh Station challenge with its device key. Tokens are short-lived (proposed default 1 hour), bound to `device_id`, and accepted only over TLS in the `Authorization: Bearer` header, as in Phase 4J.
- Tokens are kept only in Station memory; a Station restart forces devices to re-prove possession, which is automatic and costs one round trip.
- Revocation: removing a device or a grant takes effect on the next request (the Station checks its device record on every request), not at token expiry.

### 4. Permissions and account grants

- Station permissions stay explicit and per device: `station_status_read`, `outbound_evidence_read` (vessel-wide), `station_admin`, and future write permissions. Role labels (Captain, Admin, Operator, User) stay descriptive and grant nothing by themselves.
- Account grants need the account holder, not the Captain. A device gets a grant for an account only when the account's own mail credential (the same one used for IMAP/SMTP) is presented once during pairing, over TLS, to the Station that owns that mailbox. The Station verifies it and does not store it. Captain/Admin authority still does not grant another person's mail (identity workstream baseline).
- New account permission `sent_evidence_read`: per-message evidence for messages that account submitted.

### 5. Binding outbound messages to accounts

- The Station records which authenticated SMTP submission account sent each message, at submission time (Postfix SASL authenticated user, captured by the Station rather than inferred from the From header, recipient or timing).
- Account-scoped evidence routes (proposed `GET /api/v1/accounts/{account_id}/messages/{observation_id}/evidence`) check the `sent_evidence_read` grant, then the recorded binding, before any lookup result is returned. An unbound message is invisible to account routes, with the same denial as a nonexistent one.
- Desktop Sent uses only the account-scoped routes. The vessel-wide route stays an operator tool.

## Options considered

| Option | Verdict |
| --- | --- |
| A. Proposed: Station-local CA + pairing code + device-key challenge tokens | Works offline; no secret at rest; per-device revocation; fits Thunderbird and native apps. Cost: CA install in the Desktop profile; mobile browsers without an app are awkward. |
| B. Mutual TLS (client certificates) instead of challenge tokens | Strong, but client certificates are poorly supported in WebExtension `fetch` and mobile browsers. Possible later for native apps. |
| C. Long-lived bearer tokens over TLS (Phase 4J format on the LAN) | Simple, but a copied token works anywhere until removed, and the Station must store token hashes. Rejected as the default. |
| D. Reuse mailbox passwords for every API call | Spreads a reusable secret to every request and every device; mixes account auth with Station authority. Rejected (identity workstream). |
| E. Rely on the boat Wi-Fi password / LAN isolation | Contradicts ADR-009 ("local-network security alone is insufficient"). Rejected. |
| F. Public certificates via a domain (ACME) | Needs Internet and DNS at issue/renew time; boats are offline for weeks. Rejected for the LAN API. |

## Consequences

- The Station API can leave loopback once this is implemented and accepted, but only over TLS, and only with these checks; `parse_loopback_bind` becomes "loopback, or TLS-only LAN with ADR-013 auth".
- The Phase 4J lab credential file stays as a test fixture; it is never accepted on a LAN listener.
- Desktop gains a pairing flow and a per-profile CA store entry. The lab adapter's permission allow-list must follow the Station's permission list.
- The storage/key-separation gate is unaffected: this design stores public keys and grant records only.
- Server/hosted (Station-less) operation needs an equivalent; it is out of scope here and must keep the same grant semantics.

## Owner answers (2026-12-05)

1. **Access token lifetime:** 1 hour, renewed automatically by re-proving the device key; removing a device or grant takes effect on the next request. May be tuned later without a new ADR.
2. **Default permissions for a newly paired device:** none until an admin grants them. This applies the existing rule that role and device trust grant nothing by themselves (identity workstream, Station Phase 4J); it is not a new policy.
3. **Phones and tablets:** proper native apps, both as Station manager and as mail/OMail client. No web interface as the OceanMail mail client. On computers that client is OceanMail Desktop (Thunderbird-based).
4. **Pairing entry point:** pairing runs over whichever network reaches the Station: the Station's own Wi-Fi AP, or the vessel Wi-Fi/LAN when the Station is joined to it and crew devices are on the same network. An admin always starts pairing and the one-time code is shown on a surface the admin already controls (Station console/AP page or an already paired admin device), so another device on a shared vessel network cannot pair unnoticed.

### Owner follow-up notes (2026-12-05, not decided here)

- First-boot setup must force secure management: no default admin credential, no default SSID/Wi-Fi password, no weak passwords left in place.
- A recovery path is still needed for a lost admin device, for example a QR code on the Station that allows a configuration reset from an app or phone that authenticates against the Server. To be designed later.
- Web mail versus a native Desktop client is open for later reconsideration; native apps remain the current direction. Mailbox storage size on the Station is a factor to measure, not a blocker.

### Owner decisions (2026-12-06)

- **Station TLS CA key at rest: accepted exception.** The Context constraint says the Station should not hold reusable secrets at rest while the storage/key-separation gate is open. The Station CA private key (`ca.key`) is such a secret. Any TLS server needs its private key at rest unless every restart forces every device to re-pair. The owner accepted it as an exception (decision card, 2026-12-05 22:32 AKST) under these conditions:
  - the file is owner-only (mode 0600), and the Station checks this on every start and refuses a loosened file;
  - the server certificate and key are regenerated in memory at each start and never written to disk;
  - host-volume encryption remains a separate deployment requirement (Station `PHASE4_STORAGE_SECURITY.md`).
  No other reusable secret is covered by this exception.
- **Webmail during Station development.** This amends answer 3 for the development period. A Station webmail interface may exist while the Station is being developed; the owner (2026-12-05 22:41 AKST): "webmail needs to exist at least during development of the station". Once the native clients are good, webmail is removed or turned off by default. Native apps and OceanMail Desktop remain the product direction. Any webmail is served only through the authenticated TLS listener of this ADR, never in plain HTTP on the vessel network.

## Not decided here

Server/hosted account identity, account recovery, Available holder trust, encryption at rest, and any HF/constrained-link authentication. Those remain in the identity workstream and the implementation-gates document.

## Owner amendments (2026-12-08 22:47Z)

**Q16** (owner, 2026-12-08 22:47Z): "loopback diagnostic routes require StationStatusRead; health public".

So the loopback listener does not make diagnostic routes open: they need the `StationStatusRead` permission, while the health route stays unauthenticated.

Source: the owner's exact wording is not in the repository or in [issue #77](https://github.com/OceanMail/oceanmail-project/issues/77); the quote above is the issue's own statement of the answer. Related Station issues: [station #116](https://github.com/OceanMail/oceanmail-station/issues/116), [station #117](https://github.com/OceanMail/oceanmail-station/issues/117), [station #118](https://github.com/OceanMail/oceanmail-station/issues/118). This note does not change this ADR's status, and nothing in it is implemented.

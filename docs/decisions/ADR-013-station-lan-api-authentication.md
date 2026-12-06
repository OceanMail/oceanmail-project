# ADR-013 — Station LAN API authentication for crew devices

Status: PROPOSED (draft for owner decision). Nothing here is implemented; the Station API stays loopback-only until this or a replacement is accepted.
Date: 2026-12-05
Authority requested: owner.
Builds on: ADR-003 (Client/Station/Server boundaries), ADR-009 (Client ↔ own ship Station is always application-connection encrypted and authenticated; local-network security alone is insufficient), ADR-010 (mounted Station, Clients on crew devices).
Related: [identity workstream](../../workstreams/identity-accounts.md), [Station/client implementation gates](../specifications/station-client-implementation-gates.md), Station `docs/PHASE4J_AUTH_FOUNDATION.md` and `docs/STATION_STATUS_API.md`.

## Context

The Station HTTP API binds loopback only. ADR-010 puts the Desktop on laptops, phones and tablets, so the API must be reachable on the boat network. ADR-009 already settles *that* the connection is encrypted and authenticated; it does not pick *how*. Phase 4J proved the permission model (explicit Station permissions, explicit per-account grants, role and device trust grant nothing) with operator-written runtime bearer tokens, which are lab-only: no enrollment, no device binding, no revocation without restart, and they would cross the LAN in plain HTTP.

Two concrete needs drive this now:

1. Crew devices need the read-only link/radio status and evidence views (Station PR "Read-only link/radio status and evidence-trail API").
2. Desktop's Sent view needs per-message evidence for *the user's own* mail. Today the only evidence permission is vessel-wide (`outbound_evidence_read`), because the Station records no binding between an observed message and the account that submitted it.

Constraints: boats are often offline, so no public certificate authority, no cloud identity provider and no Server round trip at enrollment. The Station must keep working with only its own hardware. The Station should not hold reusable secrets at rest while the storage/key-separation gate is open.

Analogy: the Station is the boat's post office. Today it only serves people standing inside the building (loopback). This ADR decides how crew get a key card for the front door (enrollment), how the door knows the card is real and not copied (device-bound proof), and which rooms each card opens (permissions and account grants).

## Proposed decision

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

## Open questions for the owner

1. Is a 1-hour access token and immediate revocation the right balance, or should tokens be shorter?
2. Which permissions does a newly paired crew device get by default: none (admin ticks boxes), or `station_status_read` only?
3. Phones and tablets: native app with pinning first, or a browser page that requires installing the Station CA on the phone?
4. Pairing entry point on a headless mounted Station: Station Wi-Fi AP captive page, a physical button, or SSH console only.

## Not decided here

Server/hosted account identity, account recovery, Available holder trust, encryption at rest, and any HF/constrained-link authentication. Those remain in the identity workstream and the implementation-gates document.

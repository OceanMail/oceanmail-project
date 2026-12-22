# ADR-013 — Station LAN API authentication for crew devices

Status: ACCEPTED (owner decision 2026-12-05; pairing and default permissions amended 2026-12-22, see the last section). The 2026-12-05 design is implemented in Station (`docs/DEVICE_PAIRING.md`); the 2026-12-22 amendment is not.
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
2. **Default permissions for a newly paired device** (superseded 2026-12-22, see "Owner amendments" below)**:** none until an admin grants them. This applies the existing rule that role and device trust grant nothing by themselves (identity workstream, Station Phase 4J); it is not a new policy.
3. **Phones and tablets:** proper native apps, both as Station manager and as mail/OMail client. No web interface as the OceanMail mail client. On computers that client is OceanMail Desktop (Thunderbird-based).
4. **Pairing entry point** (the "admin always starts pairing" part is superseded 2026-12-22)**:** pairing runs over whichever network reaches the Station: the Station's own Wi-Fi AP, or the vessel Wi-Fi/LAN when the Station is joined to it and crew devices are on the same network. An admin always starts pairing and the one-time code is shown on a surface the admin already controls (Station console/AP page or an already paired admin device), so another device on a shared vessel network cannot pair unnoticed.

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

**Q15** (owner, 2026-12-08 22:47Z): "loopback diagnostic routes require StationStatusRead; health public".

So the loopback listener does not make diagnostic routes open: they need the `StationStatusRead` permission, while the health route stays unauthenticated.

Source: the owner's exact wording is not in the repository or in [issue #77](https://github.com/OceanMail/oceanmail-project/issues/77); the quote above is the issue's own statement of the answer. Station issue: [station #116](https://github.com/OceanMail/oceanmail-station/issues/116). This note does not change this ADR's status, and nothing in it is implemented.

## Owner amendments (2026-12-22 19:15Z): open pairing, guests and per-person permissions

Owner's words: "Station admin has the ability to set whether their station allows open pairing from anyone onboard or if pairing attempts need approval. and can adjust each pair permissions, but by default any pairing gets email and only dashboard views related to their accounts. user accounts still need to be authenticated [...] Station admin needs to approve a users ability to send emergency notices or any kind of traffic beyond personal omail/email".

His example: the captain is throwing a party with Starlink on. The captain allows open pairing while the Station is connected to the Internet ("this option should time out in 24 hours"). Guests open their clients, join the Wi-Fi, pair, sign in to their own accounts and send email.

Analogy: approval mode is a locked front door with a doorbell. Open pairing props the door open for a party. Either way, a guest inside can open only their own mailbox.

Points marked *(reading)* are not in the owner's words. They follow from rules already accepted, or are proposed here to make the ruling safe to build.

### A. Two ways in

1. The admin chooses the pairing mode: **approval** (the default *(reading)*) or **open**.
2. **Approval.** The client finds the Station and asks to pair. The admin sees the request, with the device's name and a short check number that the device also shows, and approves or refuses it. The admin-started one-time code of section 2 stays as a second route and counts as approval. The first admin device still needs a code from the Station console. *(reading: the check number and keeping the code)*
3. **Open.** Any device on the boat's network pairs without a code or an approval.
   - It works only while the Station has Internet. If the Internet drops, new pairings stop. They resume if it returns before the time limit *(reading)*.
   - It ends 24 hours after it is turned on and the Station returns to approval mode. The admin can end it sooner or turn it on again. A restart does not extend it *(reading)*.
   - It covers only the Station's own Wi-Fi or the boat network the admin picks, never the marina or Internet side *(reading)*.
   - Each open pairing is listed for the admin and logged, and the number of open pairings and the rate of attempts are capped by tunable named defaults *(reading)*.
4. **No mode gives `station_admin`.** That permission is always a separate admin grant *(reading)*.

### B. The device must know it is the right Station *(reading)*

With a code, the user compares the Station's CA fingerprint. Open pairing and approval requests have no such step, so a fake Station on the same Wi-Fi could collect sign-ins. Before any account sign-in, the client therefore checks that the Station's identity is certified by the Wharf (ADR-023 certificate, ADR-029 decision 14 directory) and shows the Station's name. If the check fails, the client does not pair without a code. The client needs an OceanMail trust root for this. How it gets one is an open detail.

### C. Pairing connects the device; accounts still sign in

1. Pairing gives no access to any mail account. Each account in the client signs in on its own.
2. The check goes **Station, then Wharf, then Harbormaster**. Harbormaster holds the accounts, and Stations and clients never contact it directly (ADR-029 decision 13). The client still talks only to the Station (ADR-029 decision 1).
3. This amends ADR-029 decision 13, "Boat Stations check logins locally". An account's **first** sign-in on a boat Station goes through the Wharf. After that the Station checks it locally and offline until the user or Harbormaster revokes it (owner answer Q66). Guests are the exception in section E.
4. Without Internet, a device can pair in approval mode, but an account new to that Station shows "waiting to sign in" until the Wharf can be reached *(reading)*.
5. The Station must not receive a reusable password or second-factor secret (ADR-023 decision 6). The exact exchange belongs in the Station-Wharf and Wharf-Harbormaster API specifications (server #2). The local IMAP password check in Station `main` remains for lab and bootstrap use only.

### D. What a new pairing gets

This replaces owner answer 2 of 2026-12-05 ("none until an admin grants them").

| | By default | Needs the Station admin's approval |
| --- | --- | --- |
| Mail | Read and send personal OMail and email on the user's own signed-in accounts | Sending as the vessel or a role address |
| Dashboard | Views about the user's own accounts: own queue, own budget, own Sent evidence | Vessel-wide views (`station_status_read`, `outbound_evidence_read`) |
| Other traffic | None | Emergency notices, and every other kind of non-personal traffic, present or future |
| Administration | None | `station_admin` |

1. The admin can change the permissions of each pairing at any time, including removing a default. Changes apply on the next request (section 3).
2. Sending rights beyond personal mail belong to the **person's account on this Station**, not to the device. The Station checks them at submission, whichever device is used *(reading: submission authenticates the account, not the device)*.
3. A new kind of traffic is refused until the admin grants it: the Station denies any kind it has no grant for *(reading)*.
4. The admin still cannot read anyone's mail or sign in for them (section 4, ADR-015 section 6).
5. What the Station does when someone without approval has a real emergency is a separate owner question (Q77). It is not settled here.

### E. Guests: pairings made while open pairing is on

**PENDING OWNER ANSWER (Q79):** whether guest pairings end with the window. The text below assumes yes.

1. A pairing made in open mode is a **guest** pairing. It ends when open pairing ends, with its tokens and account sign-ins. The admin can keep a guest by approving the device as an ordinary pairing.
2. Guest mail uses the Internet only, in the online mode of ADR-029 decision 3: messages are fetched when asked for, with only a small cache, which is deleted when the pairing ends. Nothing goes by radio for a guest *(reading)*.
3. If the Internet drops, the Station does not accept new mail from a guest, and the client keeps it as unsent. The Station never holds guest mail it cannot send *(reading)*.
4. The boat does not become one of the guest's Stations. The Wharf adds no directory entry and no delivery queue for it, so ADR-015 answer 4 (deliver to every Station with an active grant) and the departure hold of ADR-015 section 5 do not apply *(reading)*.

### What this needs built

- **Station:** pairing mode with its Internet and 24-hour limits, pairing requests, the default permission set, per-account sending rights, own-account dashboard routes (today's status summary is vessel-wide), guest expiry, first sign-in through the Wharf.
- **Wharf and Harbormaster:** the sign-in check for boat Stations, and guest grants with an end time that create no delivery queue.
- **Desktop and phone clients:** find a Station, ask to pair, check its identity, show "waiting for approval" and "waiting to sign in".

Station `main` today has only the admin-started code and gives a new device no permissions unless the code names them.

# ADR-013 — Station LAN API authentication for crew devices

Status: ACCEPTED (owner decision 2026-12-05; pairing and default permissions amended 2026-12-22 and 2026-12-23, see the last section). The 2026-12-05 design is implemented in Station (`docs/DEVICE_PAIRING.md`); the 2026-12-22/23 amendment is not.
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
4. **Pairing entry point** (the "admin always starts pairing" part is amended 2026-12-22 and 2026-12-23)**:** pairing runs over whichever network reaches the Station: the Station's own Wi-Fi AP, or the vessel Wi-Fi/LAN when the Station is joined to it and crew devices are on the same network. An admin always starts pairing and the one-time code is shown on a surface the admin already controls (Station console/AP page or an already paired admin device), so another device on a shared vessel network cannot pair unnoticed.

### Owner follow-up notes (2026-12-05, not decided here)

- First-boot setup must force secure management: no default admin credential, no default SSID/Wi-Fi password, no weak passwords left in place.
- A recovery path is still needed for a lost admin device, for example a QR code on the Station that allows a configuration reset from an app or phone that authenticates against the Server. To be designed later.
- Web mail versus a native Desktop client is open for later reconsideration; native apps remain the current direction. Mailbox storage size on the Station is a factor to measure, not a blocker.

### Owner decisions (2026-12-06)

- **Station TLS CA key at rest: accepted exception.** The Context constraint says the Station should not hold reusable secrets at rest while the storage/key-separation gate is open. The Station CA private key (`ca.key`) is such a secret. Any TLS server needs its private key at rest unless every restart forces every device to re-pair. The owner accepted it as an exception (decision card, 2026-12-05 22:32 AKST) under these conditions:
  - the file is owner-only (mode 0600), and the Station checks this on every start and refuses a loosened file;
  - the server certificate and key are regenerated in memory at each start and never written to disk;
  - host-volume encryption remains a separate deployment requirement (Station `PHASE4_STORAGE_SECURITY.md`).
  No other reusable secret is covered by this exception. It ends when [ADR-033](ADR-033-station-storage-and-keys.md) is built, because the key then moves onto the encrypted drive.
- **Webmail during Station development.** This amends answer 3 for the development period. A Station webmail interface may exist while the Station is being developed; the owner (2026-12-05 22:41 AKST): "webmail needs to exist at least during development of the station". Once the native clients are good, webmail is removed or turned off by default. Native apps and OceanMail Desktop remain the product direction. Any webmail is served only through the authenticated TLS listener of this ADR, never in plain HTTP on the vessel network.

## Not decided here

Server/hosted account identity, account recovery, Available holder trust, encryption at rest, and any HF/constrained-link authentication. Those remain in the identity workstream and the implementation-gates document.

## Owner amendments (2026-12-08 22:47Z)

**Q15** (owner, 2026-12-08 22:47Z): "loopback diagnostic routes require StationStatusRead; health public".

So the loopback listener does not make diagnostic routes open: they need the `StationStatusRead` permission, while the health route stays unauthenticated.

Source: the owner's exact wording is not in the repository or in [issue #77](https://github.com/OceanMail/oceanmail-project/issues/77); the quote above is the issue's own statement of the answer. Station issue: [station #116](https://github.com/OceanMail/oceanmail-station/issues/116). This note does not change this ADR's status, and nothing in it is implemented.

## Owner amendments (2026-12-22 19:15Z, 2026-12-23 17:52Z and 21:12Z): code pairing, guest mode and per-person permissions

Owner's words: "Station admin has the ability to set whether their station allows open pairing from anyone onboard or if pairing attempts need approval. and can adjust each pair permissions, but by default any pairing gets email and only dashboard views related to their accounts. user accounts still need to be authenticated [...] Station admin needs to approve a users ability to send emergency notices or any kind of traffic beyond personal omail/email".

His example: the captain is throwing a party with Starlink on. The captain allows open pairing while the Station is connected to the Internet ("this option should time out in 24 hours"). Guests open their clients, join the Wi-Fi, pair, sign in to their own accounts and send email.

On 2026-12-23 he ruled out pairing without a code: "no code-free pairing. code entry still needed even for guests". The Station's tablet or screen shows the code and the name of the device that is trying to pair "until pairing completes, then code vanishes". Two devices pairing at once show two codes. Open pairing is the admin turning on "available for pairing", on Wi-Fi or Bluetooth, as **guest mode**, "which keeps the pairing window open". Turning it off freezes new pairings and makes the admin decide on each guest (section E).

On 2026-12-23 21:12Z he set the order, correcting an earlier version of this section that put the approval first: "a user should be able to walk over to the helm tablet or wherever, tap pair device/s and then a code pops up. they enter it in their client device is now paired with station but then an admin needs to approve and set permissions and access levels." The device "has requested all the user wants access to and then the admin can just log in once to check boxes."

Analogy: you collect a key card at the front desk by reading a number off the board behind it, and fill in a form with the rooms you want. The card opens nothing until the manager ticks the form. Guest mode means the desk stays open. Closing it means going through the guest list first. A guest inside can open only their own mailbox.

**Guest mode is tabled for version 2.0** (owner, 2026-12-23 18:05Z). Section E and every guest rule below are kept as the design to start from then. They are not to be built before 2.0. Until then every pairing needs a code and then the admin's approval, and there is no time-limited or guest pairing. Sections A to D otherwise apply now.

Points marked *(reading)* are not in the owner's words. They follow from rules already accepted, or are proposed here to make the ruling safe to build.

### A. Every pairing uses a code

1. **Ask at the Station.** Anyone aboard taps "Pair device" on the Station's tablet or screen. A one-time code appears. No admin is needed for this step.
2. **Type it on the device.** The user enters the code in their client, and the device is paired. The screen shows the device's name with its code from the moment the device connects *(reading: the Station can't know the name before that)*. The code vanishes when pairing completes.
3. **The device asks for access.** The client sends one request listing everything the user wants, such as their mail accounts, vessel-wide views or vessel sending.
4. **The admin approves afterward.** The admin sees the waiting devices with their names and requests, ticks what each one may have, and approves or refuses it. One sign-in can handle every waiting device. The section D defaults are ticked in advance *(reading)*.
5. **Until approval, a paired device can do nothing** except see that it is waiting, change its request or cancel. It reaches no mail, no dashboard and no account sign-in *(reading)*. Refusing it removes the pairing. A device still waiting after 7 days (tunable) is removed *(reading)*.
6. Each tap makes its own code. Two devices pairing at once show two codes, and each code pairs one device. A code also vanishes if it is cancelled, times out (5 minutes, the present code lifetime, tunable) or is entered wrongly too often *(reading)*. The number of codes shown, the number of waiting devices and the rate of attempts are capped by tunable named defaults *(reading)*.
7. The device chooses its own name, so the name helps the admin but proves nothing. The Station shows it as plain text, shortened if long *(reading)*.
8. **A Station with no screen** shows "Pair device" and its codes on a paired admin device or on the Station console *(reading, from owner answer 4)*. A tablet becomes the Station's display only when the admin sets it as one. The Station never sends a code to the device that is trying to pair *(reading)*.
9. **The first admin device** has no admin to approve it, so it is set up and approved from the Station console. After that, `station_admin` is given only when an admin ticks it, and it is never ticked in advance *(reading)*.
10. **Guest mode (version 2.0):** the code works the same way, and no approval is needed for each device.

### B. The code must protect both sides *(reading)*

A short code sent as plain data proves the device to the Station, but not the Station to the device. A fake Station on the same Wi-Fi could pass the code along and then collect sign-ins. The pairing exchange therefore uses the code to prove both sides to each other and ties the result to the Station's certificate authority, without sending the code itself. This is a password-authenticated key exchange, the method used for pairing codes in general. A wrong or relayed code fails, and it works with no Internet. The specific method is chosen when it is built. A QR code may still carry the code and the certificate fingerprint together (section 2).

### C. Pairing connects the device; accounts still sign in

1. Neither pairing nor the admin's approval opens a mail account. Once the device is approved, each account in the client signs in on its own.
2. The check goes **Station, then Wharf, then Harbormaster**. Harbormaster holds the accounts, and Stations and clients never contact it directly (ADR-029 decision 13). The client still talks only to the Station (ADR-029 decision 1).
3. This amends ADR-029 decision 13, "Boat Stations check logins locally". An account's **first** sign-in on a boat Station goes through the Wharf. After that the Station checks it locally and offline until the user or Harbormaster revokes it (owner answer Q66). Guests (version 2.0) are the exception in section E.
4. Without Internet, a device can still pair and be approved, but an account new to that Station shows "waiting to sign in" until the Wharf can be reached *(reading)*.
5. The Station must not receive a reusable password or second-factor secret (ADR-023 decision 6). The exact exchange belongs in the Station-Wharf and Wharf-Harbormaster API specifications (server #2). The local IMAP password check in Station `main` remains for lab and bootstrap use only.

### D. What an approved pairing gets

This replaces owner answer 2 of 2026-12-05 ("none until an admin grants them"). A device gets these when the admin approves it, not when it pairs.

| | Ticked by default at approval | Only if the admin ticks it |
| --- | --- | --- |
| Mail | Read and send personal OMail and email on the user's own signed-in accounts | Sending as the vessel or a role address |
| Dashboard | Views about the user's own accounts: own queue, own budget, own Sent evidence | Vessel-wide views (`station_status_read`, `outbound_evidence_read`) |
| Other traffic | None | Every kind of non-personal traffic, present or future |
| Emergency (version 2.0) | None | The Emergency checkbox on that device's pairing (ADR-030) |
| Administration | None | `station_admin` |

1. The admin can untick a default at approval, and can change the permissions of each pairing at any time. Changes apply on the next request (section 3).
2. Mail and other sending rights beyond personal mail belong to the **person's account on this Station**, not to the device. Emergency is the exception: it is set per device (point 5). The Station checks them at submission, whichever device is used *(reading: submission authenticates the account, not the device)*.
3. A new kind of traffic is refused until the admin grants it: the Station denies any kind it has no grant for *(reading)*.
4. The admin still cannot read anyone's mail or sign in for them (section 4, ADR-015 section 6).
   - **Admin sign-in from another device** (owner, 2026-12-29, Q73): a paired device that holds `station_admin` signs in with its device key, "yes, with a pin". The Station asks for the PIN before risky actions, such as removing a person, changing a pairing's permissions or changing the drive unlock setting. *(reading)* The PIN is set on the Station, wrong entries are limited, and it can be reset only from the Station console.
5. **Emergency follows [ADR-030](ADR-030-oceanmail-emergency-separate-app.md)** (owner, 2026-12-23), which replaces the owner's 2026-12-22 words above on approving each person. Emergency is a separate app in version 2.0. The admin enables it per device, through its own pairing or a checkbox on an existing pairing, and there is no "person overboard" exception for other devices.

### E. Guest mode (tabled for version 2.0, not to be built before then)

**Turning it on**

1. The admin turns on "available for pairing" on Wi-Fi, Bluetooth or both. Every pairing made while it is on is a **guest** pairing.
2. It works only while the Station has Internet, and new pairings stop after 24 hours (owner, 2026-12-22). If the Internet drops, new pairings pause and resume if it returns in time. A restart does not extend the 24 hours *(reading)*.
3. On Wi-Fi it covers only the Station's own Wi-Fi or the boat network the admin picks, never the marina or Internet side *(reading)*.
4. Bluetooth carries the pairing only. Mail still uses the encrypted connection of section 1 over the boat network. The code rules are the same on both, and Bluetooth's own pairing is not trusted as proof *(reading)*.

**Turning it off**

5. New pairings freeze at once. The Station lists every guest account with its device names, and the admin chooses for each one. Guest mode is off only when every guest has a choice.

   | Button | Effect |
   | --- | --- |
   | **Add to crew** | The guest becomes an ordinary pairing with the section D defaults and no end time. |
   | **Extend pairing** | The guest stays a guest for 4 hours, 24 hours, 7 days or a custom time. |
   | **Disconnect user** | The pairing, its tokens and its account sign-ins end at once. |

6. When an extension ends, the admin can extend it again, add the guest to crew, or let it expire. Expiry has the same effect as Disconnect user. The admin gets a notice before it ends *(reading)*.
7. A device that paired but never signed in to an account is listed by its device name. A device with several guest accounts stays paired until the last one ends *(reading)*.
8. If the 24 hours run out and no admin is there, new pairings freeze and the list waits for the admin. A guest with no choice after another 24 hours (tunable) expires, so a forgotten party does not leave guests connected for good *(reading)*.
9. The freeze, the list and the choices already made survive a restart *(reading)*.

**What a guest is, compared with crew** *(reading)*

10. Guest mail uses the Internet only, in the online mode of ADR-029 decision 3: messages are fetched when asked for, with only a small cache, which is deleted when the pairing ends. Nothing goes by radio for a guest, extended or not. Someone who needs mail by radio is added to crew.
11. If the Internet drops, the Station does not accept new mail from a guest, and the client keeps it as unsent. The Station never holds guest mail it cannot send.
12. The boat does not become one of the guest's Stations. The Wharf adds no directory entry and no delivery queue for it, so ADR-015 answer 4 (deliver to every Station with an active grant) and the departure hold of ADR-015 section 5 do not apply.
13. Add to crew changes that: the boat becomes one of the person's Stations, so the account holder confirms it with their own login (ADR-023 decision 7). Until then they stay a guest under the terms they had, with 24 more hours if those have run out (tunable).

### What this needs built

- **Station:** "Pair device" and its codes on a Station display, the two-way code exchange, access requests, the waiting list and the admin approval screen, the default permission set, per-account sending rights, own-account dashboard routes (today's status summary is vessel-wide), first sign-in through the Wharf.
- **Wharf and Harbormaster:** the sign-in check for boat Stations.
- **Desktop and phone clients:** find a Station, enter the code, choose what access to request, show "waiting for approval" and "waiting to sign in".
- **Version 2.0 only:** guest mode with its limits, the turn-off list and extensions, Bluetooth pairing, and guest grants at the Wharf with an end time and no delivery queue.

Station `main` today has only the admin-started code, sent as plain data over TLS, and gives a new device no permissions unless the code names them.

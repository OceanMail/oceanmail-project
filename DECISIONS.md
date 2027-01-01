# OceanMail Decisions

## 2027-01-01 — Station storage and keys (ADR-033)

**Decision:** Everything a Station stores goes on one encrypted drive, which unlocks by itself (default) or with a passphrase, as the Station admin chooses. Each person's filed mail also has its own key, which opens only when that person signs in. Mail still arrives and leaves with nobody signed in. A Station with no security chip may unlock by itself, with a plain warning. There is no master key: someone who loses every device and the recovery code loses mail held only on that Station. The admin's queue view does not show who the crew write to.

**Affected components:** Station (packaging, key service, mail filing, database), Desktop and the web app (device secret, recovery code, unlock screen).

**Status:** ACCEPTED by the owner. Not built. See [ADR-033](docs/decisions/ADR-033-station-storage-and-keys.md).

## 2026-12-29 — Unattended relaying is the goal, with a lock until it is cleared (ADR-031)

**Decision:** Stations are designed to operate completely unattended. Until permission is given, a relay lock is on: a Station set to Attended relays by radio automatically, and one set to Unattended asks for a tap, which unlocks the radio for a few hours. This covers normal mail, Emergency, and the Station's own calls and answers. An Emergency from a boat whose key is unknown always needs its own tap. Internet hand-offs never wait.

**Status:** ACCEPTED by the owner, except the points marked proposed. See [ADR-031](docs/decisions/ADR-031-unattended-relaying-and-the-relay-lock.md).

## 2026-12-29 — Domains, Mac on hold, admin PIN, releases and other owner answers (Q73, Q92, Q93, Q95 to Q99)

**Decision:** Owner (2026-12-29 19:09Z):

- **Domains (Q93):** `omail.fyi` is for people's and vessels' addresses, `oceanmail.fyi` is for the website and servers, and `oceangrid.fyi` is for Stations. So `bob@omail.fyi`, `updates.oceanmail.fyi` and `wkrp.oceangrid.fyi`.
- **Mac (Q96):** development for the Mac stops now. It resumes only after the product is adopted and in use, and users ask for a Mac version. This replaces bringing the macOS checks back at 0.9 (2026-12-23). Native iPhone, iPad and Android apps are a separate, later decision; phones and tablets keep using the Station web app (ADR-017).
- **Windows Station (Q95):** built after the Linux Station has run on a real boat.
- **Station admin sign-in (Q73):** a paired device with the admin permission signs in with its device key, plus a PIN. See [ADR-013](docs/decisions/ADR-013-station-lan-api-authentication.md), section D.
- **Server split (Q92):** [ADR-027](docs/decisions/ADR-027-server-split-mailcow-wharf-web-database.md) is accepted as a whole.
- **Releases (Q97):** a release is one the owner declares: a version tag in each repository, the compatibility table and checksums.
- **New repositories (Q98)** are private until the owner approves publishing them. No separate Code of Conduct for now; the conduct rules in `CONTRIBUTING.md` stand.
- **Station web 1.0 (Q99)** has an address book and no calendar.

**Replaces:** `oceanmail.fyi` as the domain for mail addresses (ADR-011, ADR-027) and for Station names (ADR-017, ADR-024).

**Affected components:** Station (default domain, admin sign-in), Server (mail domain), Desktop (Mac work stops), Project (release definition).

**Status:** ACCEPTED.

## 2026-12-29 — Station drive unlock, helm alarm limits and same-boat mail (owner Q90, Q91, Q76)

**Decision:** Owner (2026-12-29 17:06Z):

- **Drive unlock after a power cut (Q90)** is a setting for the Station admin: the Station unlocks its encrypted drive by itself, or waits for a passphrase.
- **Helm alarm limits (Q91):** the starting values in [ADR-030](docs/decisions/ADR-030-oceanmail-emergency-separate-app.md), decision 16, are accepted. They can be tuned.
- **Same-boat mail (Q76)** is free when everyone it is addressed to is aboard. If any `To`, `Cc` or `Bcc` recipient is elsewhere, it uses the sender's budget as usual. A copy still goes ashore, even from a boat that never has Internet again. By radio it has the lowest priority of all: the Station sends it only when it is at most two hops (one relay) from a gateway and has nothing else to send. See decision D5 in the [OMail object specification](docs/specifications/omail-object.md).

**Meaning:**

- Unlocking by itself is the proposed default, because Stations are meant to run unattended. The passphrase choice means a Station stays down after a power cut until someone types it.
- In both cases each person's stored mail has its own key and opens only when they sign in (accepted 2027-01-01 with [ADR-033](docs/decisions/ADR-033-station-storage-and-keys.md)).

**Affected components:** Station (storage, submission, scheduler, helm notice), Wharf (accepts the late copy), Desktop and phone clients (cost shown while composing).

**Status:** ACCEPTED for the owner's words. Points marked proposed take effect when the owner merges this change.

## 2026-12-22 — Crew leave date: mail held 7 days, no new mail aboard (owner Q75, amends ADR-015)

**Decision:** Owner (2026-12-22 18:04Z): after an account's leave date the Station holds the mail it already has for 7 days and takes no new mail aboard for that account, so the leave can be reversed. Then it purges.

**Replaces:** the 30-day default grace period, and accepting straggling inbound mail during grace to forward it to the Server (ADR-015 section 5).

**Meaning:** Mail that arrives during the 7 days goes to the account's Server mailbox, which is never emptied by a departure. That includes mail from someone aboard the same Station (owner, 2026-12-23 20:33Z: "if a person leaves the boat, the mail goes to the server"). Who may reverse a leave is unchanged (owner answer Q21, 2026-12-09 entry below). The grace period stays configurable per Station, and less than 7 days still needs the departing user's own confirmation.

**Affected components:** Station (`src/account_grants.rs`, inbound delivery). No Server change: it already cancels a departed account's queue and refills it when a grant is confirmed.

**Status:** ACCEPTED. See [ADR-015](docs/decisions/ADR-015-account-home-crew-join-leave-and-purge.md) section 5 and its 2026-12-22 amendment.

## 2026-12-22 — Code pairing, guest mode and per-person permissions (amends ADR-013 and ADR-029)

**Decision:** Owner (2026-12-22 19:15Z, 2026-12-23 17:52Z, 18:05Z and 21:12Z):

- **The code comes first, the admin approves after.** Anyone aboard taps "Pair device" on the Station's tablet or screen, and a code pops up. They enter it on their device, which is then paired and sends a request for the access the user wants. It can do nothing until the admin approves it and sets its permissions. (Corrected 21:12Z; the first version of this entry put the approval before the code.)
- **Guest mode is tabled for version 2.0.** The next two points record its design and are not to be built before then.
- **Guest mode (2.0)** keeps pairing open on Wi-Fi or Bluetooth while the Station has Internet, for up to 24 hours, with no approval for each device. Guests still enter a code.
- **Turning guest mode off (2.0)** freezes new pairings. The admin then picks Add to crew, Extend pairing (4 hours, 24 hours, 7 days, custom) or Disconnect user for each guest.
- **Permissions:** every approved pairing gets email and the dashboard views of its own accounts by default, and the admin can adjust each one. Accounts still sign in themselves. The admin must approve a person before they can send any traffic beyond personal OMail and email. Emergency is enabled per device instead (ADR-030, version 2.0).

**Replaces:** "none until an admin grants them" and "an admin always starts pairing" (ADR-013 owner answers 2 and 4), and "boat Stations check logins locally" for an account's first sign-in (ADR-029 decision 13). That sign-in goes through the Wharf, which asks Harbormaster.

**Affected components:** Station, Server (Wharf, Harbormaster), Desktop and phone clients.

**Status:** ACCEPTED for the owner's words. Points marked *(reading)* in the ADR are proposed and take effect when the owner merges this change. See [ADR-013](docs/decisions/ADR-013-station-lan-api-authentication.md), "Owner amendments (2026-12-22 19:15Z, 2026-12-23 17:52Z and 21:12Z)".

## 2026-12-23 — OceanMail Emergency is a separate app (ADR-030)

**Decision:** Emergency leaves Desktop, webmail and the phone clients. It returns in 2.0 as the separate OceanMail Emergency app or web link, which the Station admin enables per device. 1.0 Stations already carry the message format and forwarding, and show a notice at the helm, so they can take part once 2.0 boats send emergencies. That notice appears on the Station, a helm tablet or a connected NMEA device, never in Desktop (owner, 2026-12-24).

**Affected components:** Station, Server (Wharf), Desktop and phone clients.

**Status:** ACCEPTED by the owner. See [ADR-030](docs/decisions/ADR-030-oceanmail-emergency-separate-app.md).

## 2026-12-20 — Internet Station and Wharf translator (ADR-029)

**Decision:** Owner decisions in the project thread "Discuss the Wharf design" (2026-12-20 21:05Z to 2026-12-21 05:22Z): clients only talk to Stations; an Internet Station (always online, no radio, online mode, small cache) serves users ashore; the Wharf is the middle man to mailcow and translates email to and from OMail; each message has an Original and an OMail version, each its own item, and the Station picks one by item ID: through the encrypted gateway API on the Wharf leg (never OCP, ADR-025), by an OCP want on the radio leg between Stations. Further points cover the conflict rule, the full-mailbox rule (amends Q50), Harbormaster, billing, keys and Station provisioning.

**Affected components:** Station, Server (Wharf, Harbormaster), Desktop and native apps.

**Status:** PROPOSED; each point is an owner decision, the ADR as a whole is accepted when the owner accepts it. See [ADR-029](docs/decisions/ADR-029-internet-station-and-wharf-translator.md).

## 2026-12-18 — Sender mail status

**Decision:** Owner requirement (2026-12-16) with labels set 2026-12-18 09:55 AKST. Senders see a per-message status.

- **Grid recipients** (OceanMail accounts): Queued (waiting on my local Station for airtime), Transmitting (to the next hop or gateway), In Transit (left my Station, en route to the Server), Delivered to Outbox (the Server has it), Left Outbox (the Server filed it in the recipient's mailbox), Received (the recipient's Station has it).
- **Internet recipients** (addresses outside the grid): the same labels up to Left Outbox, which here means it left our mail server for the Internet. No status claims the recipient's server accepted it.
- These labels are for outbound mail only; "Outbox" is a status, not a Desktop folder. Inbound mail: the user gets a manifest, chooses what to download and in what order, and sees Queued, Downloading, Received.
- Desktop Sent folder is dual purpose (owner 2026-12-20): a reorderable queue section for mail not yet off the Station (own queue only), then a sent section from In Transit onward; both show status.
- Recipient mailbox full (owner 2026-12-20, Q50, amended by ADR-029 decision 10): no Wharf hold; grid mail waits in mailcow's queue and retries (about 5 days, tunable), then 5.2.2; sender can cancel, recipient gets one notice and 80/95% warnings; Internet mail to a full box gets temporary 4.2.2 so the sending server holds it.
- Desktop Inbox mirrors Sent (owner 2026-12-20): an Available section on top (download, choose version, reorder, defer, hide, refuse, block; condensed when empty or long), received mail below. Replaces the separate Available Mail view. Desktop 1.0 views: Inbox, Sent, Trash.
- Trash (owner 2026-12-20): users cannot empty it; deleted mail is restorable until its delete notice leaves the Station, then locked (gray, lock mark), and vanishes when the Server confirms. Amends the 2026-09-11 "normal IMAP Trash" clarification.
- No separate Rejected status. Problems are a status amendment shown on hover, for example "no confirmation of transmission to recipient" on Delivered to Outbox.
- The Wharf confirms Delivered to Outbox to the sender by any route, not necessarily the gateway that carried the mail. The gateway logs its own work but does not notify the sender. The recipient's Station notifies the Server it received the mail, and the Server tells the sender in its next manifest delivery.
- Read receipts: sender may request one, off by default, warned of the budget cost, sender pays all transit. Recipients can set "reject all read receipts" in Desktop or Station settings.
- No notice to the sender when the recipient refuses a message.
- Budgets: users have byte budgets. Each Station manages its own airtime as a separate budget (legal voice and distress listening limits), plus a Station byte budget. Relays earn no extra airtime. Dedicated OceanMail radios along the path are not calculated.

**Spec:** [`docs/specifications/sender-mail-status.md`](docs/specifications/sender-mail-status.md).

**Affected components:** Station (labels, receipts, airtime budget), Wharf (outbox confirmation, manifest notices), Desktop and phone clients (Sent status).

**Status:** ACCEPTED (labels, receipts, budgets direction); amendment wording and receipt format open.

## 2026-12-17 — New mail reaches the Wharf over IMAP after mailcow files it (SYNC.md open question 3)

**Decision:** Commodore product ruling (OceanMail Primary, under the owner's 2026-12-16 delegation of product rulings). Answers `oceanmail-server` `docs/SYNC.md` open question 3 ("LMTP intake, IMAP, or both").

- **IMAP only, after filing.** New user mail reaches the Wharf only by reading the user's mailcow mailbox over IMAP (master user, ADR-027 decision 6) after Dovecot has filed it. The Wharf fills `station_delivery_queue` only from what it reads there.
- **The LMTP intake is not a path for user mail.** Production mailcow config does not BCC or transport user mail to the Wharf intake. The BCC map in `oceanmail-server` `examples/mailcow/` is lab-only and must say so; the intake code may stay until a separate issue retires or repurposes it, but nothing fills the delivery queue from it.
- **No reconciliation needed.** With one path there are no two copies to keep in agreement, which is the second half of question 3.
- **Queue rows from IMAP pickup carry the mailcow reference** (account, folder, `UIDVALIDITY`, UID) so a row can be re-read from mailcow. Whether `mailbox_messages` stays as the transient copy is still open question 7.
- **Trigger:** open question 1 stays open. IMAP pickup may start with a per-account poll whose interval is a named, tunable default; IDLE/NOTIFY can replace it later without changing this ruling.

**Reason:** ADR-027 decision 5 requires the mailbox copy to exist for every message. The intake path cannot guarantee that: mailcow's BCC is sent by Rspamd during the milter scan, independent of Dovecot delivery, so a full quota, a Sieve discard or a later failure leaves the intake copy as the only one. Reading after filing makes "in the mailbox" a precondition of "queued for a Station". Analogy: the harbour office only loads cargo that has already been logged in the warehouse ledger, so nothing ships that the ledger does not show. mailcow's strict filtering (ADR-027 decision 4) still happens before filing, so it still happens before the Wharf.

**Cost accepted:** pickup latency depends on the IMAP trigger (question 1) instead of being immediate on intake. Mail to boats waits for radio windows measured in minutes to hours, so a poll delay of seconds to a minute does not matter.

**Deployment (owner, 2026-12-20 19:54Z):** the Wharf and mailcow start on the same server. The design keeps them separable: the Wharf reaches mailcow only over IMAP (TLS whenever the connection leaves the host, decision 6), so the Wharf can later move to its own hardware or VPS without a design change. Nothing may assume a shared host, filesystem or socket.

**Rejected:** intake only (breaks decision 5); intake and IMAP both (two copies to reconcile and deduplicate for no gain).

**Amends:** ADR-027's working design line "mailcow → Wharf (grid-bound mail) by a Postfix transport to the Wharf mail intake" for user mail. Decision 4 and decision 5 are unchanged.

**Affected components:** Server (Wharf IMAP pickup, delivery queue keys, mailcow example config), `oceanmail-server` `docs/SYNC.md`.

**Unblocks:** Server IMAP pickup into the delivery queue (Forgejo server #14) and the items waiting on it (Forgejo server #15, #23). Raised on SevenSeasWindward/fleet#14.

**Status:** ACCEPTED (Commodore product ruling). The owner can overrule.

## 2026-12-11 — Dependency and third-party code policy (ADR-028)

**Decision:** Owner answer Q39: AGPL-3.0-compatible licences only (also allowing `Unicode-3.0` and `CDLA-Permissive-2.0`), exact pins and committed lockfiles, patent screening for codec, crypto and FEC code, the HERMES ban list (`broadcast_daemon`, `bcast_aead`, `uuxcomp`), required `cargo-deny`, vendoring rules with `THIRD_PARTY`, approval routes and an open-source preference.

**Affected components:** all code repositories.

**Status:** ACCEPTED. See [ADR-028](docs/decisions/ADR-028-dependency-policy.md).

## 2026-12-11 — OCP item size tiers (owner answer Q38)

**Decision:** Owner answer Q38 (2026-12-11 17:57Z, station #344): the default operational limit for an OCP item is **64 KiB after compression**. Items of **64 to 256 KiB** may go over radio, with a warning to the user that delivery may take several days. **256 KiB is the absolute radio maximum.** Anything larger stays Internet-only.

**Alternative to design, not ordered to build:** the Server compresses large files and splits them into 64 KiB chunks, and the user is told this uses a large share of their budget and that completion is not guaranteed.

**Relation to other limits:** every defined size is a tunable default, revised from practice (owner, 2026-12-11 18:37Z). The Band 0 broadcast cap of 16 KiB (`ocp-draft` §10.5) is a separate, smaller limit for broadcast items. The ADR-016 auto-approve size limits are also separate.

**Affected components:** Station (`OCEANMAIL_OCP_MAX_ITEM_BYTES` has no default yet; station #344 implements the tiers), Station web and Desktop (the warning).

**Status:** ACCEPTED. Record: [`docs/history/squad-ops-record.md`](docs/history/squad-ops-record.md), first posted on squad-ops #2.

## 2026-12-11 — OCP OFFER metadata: notice reference only (owner answer Q37)

**Decision:** Owner answer Q37 (2026-12-11 17:58Z, station #343): option C. Each OFFER entry carries an **8-byte notice reference**. No cleartext sender or subject goes on air. The sealed notice (ADR-016) stays the carrier of message metadata.

**Rejected:** sender, subject or notice class in cleartext in the OFFER (`ocp-draft` §7.5 listed this as open).

**Affected components:** Station `ocp/` (OFFER entry format, station #343), `ocp-draft` §7.

**Status:** ACCEPTED. Record: [`docs/history/squad-ops-record.md`](docs/history/squad-ops-record.md), first posted on squad-ops #2.

## 2026-12-09 — Server split: mailcow, Wharf, web server, database (ADR-027)

**Decision:** Owner decisions 1 to 6 (2026-12-09) and 7 to 10 (2026-12-20): mailcow is the Internet mailbox for `oceanmail.fyi`, with strict filtering before the Wharf; the Wharf talks to the gateway Stations; Server keys on disk are lab only (Q25); the never-deleted copy lives in the mailcow mailbox; the Wharf reads mailcow over IMAP as a Dovecot master user and mailcow stays unmodified (Q26c); client access ashore uses OceanMail's own apps only (Q30; ADR-029 decision 1 now routes it through a Station, not the Wharf); the Wharf submits Internet-bound mail to mailcow by authenticated SMTP; HSM custody is deferred to Server 0.5; the Dovecot master user stays.

**Affected components:** Server, Station (gateway leg).

**Status:** PROPOSED; the listed points are owner decisions, the ADR as a whole is accepted when the owner accepts it. See [ADR-027](docs/decisions/ADR-027-server-split-mailcow-wharf-web-database.md).

## 2026-12-09 — OCP peer Station authentication (ADR-026)

**Decision:** Owner Q23 = option B: OCP peers prove their Station link key in a Noise-KK-style handshake; every frame carries a 16-byte integrity tag and frames stay readable; `peer_auth=require` before any non-lab mail. Owner-confirmed Q40 (2026-12-12): under `prefer`, a Station holding the peer's link key refuses a fallback below 0.3.

**Affected components:** Station (`ocp/` crate), `docs/specifications/ocp-draft.md`.

**Status:** ACCEPTED. See [ADR-026](docs/decisions/ADR-026-ocp-peer-station-authentication.md).

## 2026-12-09 — Restoring a departed account before purge (owner answer Q21, station #173)

**Decision:** Owner answer Q21 (2026-12-09 04:33Z, relayed by Primary on [station #173](https://github.com/OceanMail/oceanmail-station/issues/173#issuecomment-7540459100)): options **(b) and (c)**. The account holder, with their mail credential, and the Station admin may restore an account's access **any time before purge**. Every restore is logged in `device_events`. There is no minimum lead time on setting a departure.

**Context:** ADR-015 §5 lets a departure be changed or cancelled only before it passes, and says nothing about undoing one that has passed (a wrong date, or a crew member who stays after all). The options were: (a) nobody, so the account waits for purge and is granted again; (b) the account holder, with their mail credential; (c) the admin, within an undo window.

**Meaning:** "Before purge" means before the end of grace (`grace_ends_at_unix`), when the purge is due. A restore removes the departure, so the account's grants, which stay until purge, authorize again. The holder needs the mail credential, not a grant, because a departed account's grants authorize nothing (ADR-013 §4: the credential is the authority).

**Affected components:** Station (`src/account_grants.rs`, station #173).

**Status:** ACCEPTED. In ADR-015 section 5 ("Reversal") since 2026-12-22.

## 2026-12-08 — OCP scope: Station-to-Station over any RF link; encrypted gateway-to-Server leg (ADR-025)

**Decision:** Owner (project chat, 2026-12-08 16:33–16:34 UTC): OCP is Station-to-Station over any RF link, not HF only; it stops at the gateway Station, and the Server never speaks OCP or depends on the `ocp/` crate; every gateway-to-Server connection is encrypted and uses a standard Internet protocol. Amends ADR-014 (scope), ADR-020 (Server use of the crate) and ADR-023 decision 2 (item channel to the Server).

**Affected components:** Station, Server, `docs/specifications/ocp-draft.md`.

**Status:** ACCEPTED. See [ADR-025](docs/decisions/ADR-025-ocp-scope-rf-only-and-encrypted-gateway-server-leg.md).

## 2026-12-08 — Station hardware UID and name lock (ADR-024)

**Decision:** Owner (2026-12-07 20:01–20:08 AKST): a hardware-bound Station UID; the Station name is locked after registration; renames need a 16-character, phone-readable, single-use unlock code that the Station checks offline; an operator issues it only after identity proof. The hardware root requirement (TPM or secure element) stays open until the ARM Station hardware is chosen.

**Affected components:** Station, Server.

**Status:** ACCEPTED. See [ADR-024](docs/decisions/ADR-024-station-hardware-uid-and-name-lock.md).

## 2026-12-07 — OCP custody hand-off to mail delivery: full OMail object, staged through a lab item

**Decision:** Owner accepted the recommendation on [#38](https://github.com/OceanMail/oceanmail-project/issues/38#issuecomment-7501362998) (2026-12-07 16:00 AKST): **option B is the target**, staged through **option C in the lab**.

**Meaning:**

- **Target (B):** an OCP item is a full OMail object (ADR-005 identity; receipts travel as items). A Station OMail object store owns unpacking and delivery to the mailbox. Postfix is used only for local submission.
- **Lab staging (C):** until the object store exists, the lab path may carry a mail-shaped item (the kind S0 measured) and hand it to local mail delivery on the Station, so that OCP could replace UUCP in the two-Station test. The Station's present `OCEANMAIL-MAIL 1` item handed to Postfix (`oceanmail-station` `docs/OCP_RUST.md`) is this staging step. It is not the target design and not production readiness.
- OCP custody keeps its meaning (ADR-005, ADR-014): the next hop holds a verified durable copy. A hand-off to local mail delivery is separate evidence and is never a claim of mailbox receipt or reading.

**Rejected/Previous behavior:** option A (compressed RFC 5322 message plus a small OMail header, delivered over LMTP, with a Postfix pipe transport feeding the queue) as the target.

**Not decided here:** the OMail object format and the object store's design. Sealing follows ADR-016 and ADR-022.

**Affected components:** Station (item format, a delivery/object-store module, packaging), `docs/specifications/ocp-draft.md`, ADR-014.

**Status:** ACCEPTED. See [ADR-014](docs/decisions/ADR-014-thin-framing-custody-layer-on-mercury-arq.md), "Open questions for the owner", item 6.

## 2026-12-07 — Sealed-object cryptography (ADR-022)

**Decision:** Owner chose option A on #36: HPKE X25519/HKDF-SHA256/ChaCha20-Poly1305 per recipient, ChaCha20-Poly1305 payload, Ed25519 sender signature, CBOR, written as an ADR-016 follow-up before code.

**Affected components:** Station, Server.

**Status:** ACCEPTED. See [ADR-022](docs/decisions/ADR-022-sealed-object-cryptography-and-format.md).

## 2026-12-07 — Station–Server contract and crew sign-in (ADR-023)

**Decision:** Owner chose A on #35 (mutual TLS, Server-issued Station certificate, OCP for items (amended by ADR-025: items go over a standard Internet protocol, not OCP), HTTPS control API, operator-approved registration) and, on #37, crew authenticate against the Server, which sets up a persistent, cancellable (possibly rotating) trust on the Station; a user on a second Station makes it their only Station or keeps both at a quota cost; no crew passwords typed on the Station as the normal path.

**Affected components:** Station, Server, Desktop and native apps.

**Status:** ACCEPTED. See [ADR-023](docs/decisions/ADR-023-station-server-contract-and-crew-trust.md).

## 2026-12-07 — Versioning: SemVer per repository, build numbers, compatibility table

**Decision:** Owner: "each repo has its own versioning and build a compatibility table. adopt compatible formats of SemVer for each repo." Format `MAJOR.MINOR.PATCH+BUILD` (SemVer 2.0.0; `-` only for real pre-releases), protocols and data formats versioned separately, compatibility table in `docs/compatibility/COMPATIBILITY.md`.

**Status:** ACTIVE. See ADR-021.

## 2026-12-07 — UUCP and NNCP dropped; OCP is the transport

**Decision:** Owner: "we are dropping UUCP and NNCP and we are going forward with OCP."

**Meaning:** No further development, measurement or pin work on Taylor UUCP (with HERMES uucpd/uuxcomp) or NNCP as OceanMail transports. The existing HERMES/UUCP lab path stays in the code only until the Station's OCP implementation replaces it, then it is removed. Mercury remains the HF modem.

**Affected components:** Station STORE/TRANSPORT, boat packaging, measurement plan (C1/NNCP arms become historical baselines only).

**Status:** ACTIVE. See ADR-014.

## 2026-12-06 — Station keys and boat-to-boat delivery (ADR-016)

**Decision:** Each Station has its own encryption key pair, published in Server-signed public key records that work offline. Each boat-to-boat message is sealed once and its content key wrapped to every destination Station and to the Server; there is no Server master key. Delivery is notice, then approval, then transit. Users have four auto-approve checkboxes (address book, auto-approve flag on address-book entries, message under a fixed size, attachments under a fixed size). Auto-approve only pre-selects the download: the notice is never skipped, quotas still apply, and the user sees scheduled and download status.

**Rejected/Previous behavior:** a Server master key able to decrypt mail sent to any Station.

**Affected components:** Station, Server, Desktop and native apps.

**Status:** ACCEPTED. See [ADR-016](docs/decisions/ADR-016-station-keys-and-boat-to-boat-delivery.md).

## 2026-12-06 — Station CA key at rest accepted; webmail allowed during Station development (ADR-013)

**Decision:** The Station TLS CA private key may be stored at rest as an owner-only file checked on every start. This is the only exception to ADR-013's no-reusable-secrets-at-rest constraint. A Station webmail interface may exist during Station development, served only over the authenticated TLS listener, and is removed or off by default once the native clients are good.

**Affected components:** Station (TLS listener, packaging), Desktop/native apps (unchanged direction).

**Status:** ACTIVE (owner decisions). See [ADR-013](docs/decisions/ADR-013-station-lan-api-authentication.md), "Owner decisions (2026-12-06)".

## 2026-12-06 — OCP chosen as the transport layer on Mercury

**Decision:** OceanMail goes with OCP (OceanMail Custody Protocol), the thin framing and custody layer on Mercury's ARQ, as its transport. Owner: "we are going with OCP, we can re-evaluate options later if OCP doesn't work."

**Reason:** OCP runs natively on every platform, carries all four bands, has no second reliability layer above Mercury, gives per-hop custody records, and runs over HF and plain TCP alike (gateway mode). S0 simulator interim results favour it over UUCP+HERMES on good and moderate channels.

**Rejected/Previous behavior:** UUCP+HERMES as the long-term transport (stays the running path until OCP is switched on); NNCP (no plaintext mode, failed over simulated HF); BEMPIC as a separate protocol (its requirements become later OCP versions).

**Affected components:** Station STORE/TRANSPORT, measurement plan, BEMPIC.

**Status:** ACTIVE. See ADR-014. The 25% airtime bar is now a measurement target, not an adoption gate.

## 2026-12-06 — Station radio profiles, shared-radio rules and network rendezvous windows

**Decision:** Accept ADR-012. The Station computer is always on. Stations declare a radio profile: R1 shared SSB, R2 shared SSB plus receive-only receiver, R3 dedicated transceiver, R4 split dedicated transmitter and receiver (optionally at separate sites linked by IP). Shared radios are borrowed only under the voice-busy, crew-override, quiet-calendar, listen-before-transmit and restore rules. Rendezvous windows follow one network-wide deterministic UTC schedule; owners choose how many windows to attend, not when. R1 may be Eager. A laptop Station, running only while its app runs, is allowed as a boat's only Station. Boat and shore gateway Stations are one product, and a boat with an internet link may switch into gateway mode.

**Clarification:** Relay (Eager/Reluctant) and gateway (Full/Minimal/Off) semantics are unchanged. No hardware product is selected. Numeric values (intervals, window length, guard time) remain tuning.

**Affected components:** Station, Desktop (laptop Station), Grid/scheduling, hardware qualification.

**Status:** ACCEPTED. See [ADR-012](docs/decisions/ADR-012-station-radio-profiles-and-shared-radio-use.md).

## 2026-12-05 — Crew devices log in to the Station over the boat network (ADR-013)

**Decision:** The Station API may serve crew devices on the vessel network only over TLS with a Station-local certificate authority, after one-time pairing. An admin starts pairing; the device generates its own key; the Station stores public material only. Requests use 1-hour access tokens obtained by device-key challenge; removal of a device or grant is effective on the next request. New devices get no permissions until an admin grants them. Account grants need the account holder's own mail credential, never Captain authority. The Station records the authenticated SMTP submission account per message so Sent evidence can be account-scoped.

**Clarification:** Pairing works over the Station's own Wi-Fi or the vessel Wi-Fi/LAN when the Station is joined to it. Phones and tablets get native apps (Station manager and mail client); no web mail client.

**Affected components:** Station, Desktop, future mobile apps, Station packaging (Postfix submission must require SMTP AUTH).

**Status:** ACCEPTED. See [ADR-013](docs/decisions/ADR-013-station-lan-api-authentication.md).

## 2026-12-04 — Multi-hop capability required; Station transport must not stay Linux-only

**Decision:** The Grid must be able to carry traffic over as many pairwise hops as are needed to reach the right Station; the shortest usable route is always preferred. Station rendezvous windows follow one network-wide deterministic schedule so multi-hop paths can form (ADR-012). Separately, the Station transport must gain a native Windows/macOS path for laptop Stations; native cross-platform support is a requirement for the transport decision.

**Clarification:** Multi-hop implementation is still proven stepwise, direct gateway operation first. The current Postfix + Taylor UUCP + HERMES path remains the working baseline until a replacement is measured and accepted. No hop limit is set; long paths are a capability, not a goal.

**Rejected/Previous behavior:** `PROJECT.md` principle 9's evidence gate on multi-hop capability; ADR-010's treatment of native portability as a scored input only.

**Affected components:** Station, Desktop (laptop Station packaging), transport measurement plan, Grid/route design.

**Status:** ACTIVE (owner decision). Details in [ADR-012](docs/decisions/ADR-012-station-radio-profiles-and-shared-radio-use.md), ACCEPTED 2026-12-06.

## 2026-12-04 — Mail addressing and Station naming

**Decision:** Users get flat public addresses `<name>@<maildomain>`. Stations are named by the ship's call sign, which doubles as UUCP node name; the internal Grid address is `<mailbox>@<callsign>` and is never in public DNS. Vessel public address is the call sign (boat-name alias optional); its Grid mailbox is `ship@<callsign>`. `+tag` works as at Gmail; crew roles (`WKRP+bosun@`) are filters/forwards the captain assigns on the vessel mailbox. No source routes in addresses; paths are dynamic routing-table hints. Working domain is `oceanmail.fyi` for web and, provisionally, mail; the domain is configuration, and a separate mail domain is recommended before public launch.

**Status:** ACCEPTED. See [ADR-011](docs/decisions/ADR-011-addressing-and-naming.md).

## 2026-12-04 — Station deployment model: mounted ARM Station, standalone alternative, no companion Station

**Decision:** The primary deployment (roughly 90% of boats) is a permanently mounted ARM64 Station attached to the radio, with the Client/Desktop on the crew's own laptops, phones, and tablets. Owners who cannot or will not mount hardware install the same Station software as a standalone package on a dedicated Linux, Windows, or macOS machine or a spare x86-64 box. There is no companion laptop Station beside a mounted one; a boat has one Station.

**Clarification:** The standalone package waits until the hardware Station, Desktop, gateway, and Server work end to end as a usable product. When it is picked up, Linux comes first; the current mail path (Postfix, Taylor UUCP, HERMES glue) is Linux-only, so Windows/macOS depends on the transport decision (VM wrapper vs native transport).

**Affected components:** Station, Desktop, Infrastructure (packaging), hardware qualification.

**Status:** ACCEPTED. See [ADR-010](docs/decisions/ADR-010-station-deployment-model.md).

## 2026-10-27 — Station clippy and dependency advisories gate at zero

**Decision:** Station CI fails on any `cargo clippy` warning (all targets, locked dependencies, pinned toolchain) and on any `cargo audit` advisory against `Cargo.lock`. Existing findings are fixed first, so the gate starts at zero. This replaces the S3b baseline and S4 ratchet phases of the CI retrofit for these two tools only.

**Clarification:** An unavoidable advisory or lint, such as one with no fixed upstream release, is allowed only through an explicit, reviewed exception in the repository. Each exception names the advisory or lint, gives a reason and, for advisories, an expiry date. No blanket suppression is allowed. The other retrofit tools and phases (Python, shell, Semgrep, coverage, characterization, audits) are unchanged. Making the job a required check is an owner branch-protection action.

**Reason:** The last measurement found 4 clippy diagnostics and no product advisories. A baseline and ratchet add machinery without benefit when the count can simply be brought to zero, and the gap is tracked as [Station #23](https://github.com/OceanMail/oceanmail-station/issues/23).

**Rejected/Previous behavior:** freezing current clippy and advisory findings as a baseline (S3b) and enforcing them through a separate ratchet PR (S4).

**Affected components:** Station. Desktop and other components keep their planned retrofit phases.

**Status:** ACTIVE. Decided by the owner and Claude.

## 2026-10-27 — Claude becomes primary programmer; architecture is foundational

**Decision:** The owner remains final decision-maker. Claude replaces Codex as primary implementation agent and owns code development, maintenance, troubleshooting, tests, CI repair and PR preparation across the OceanMail repositories. ChatGPT keeps an optional big-picture architecture/decision role for when the owner wants it. When the owner asks, it also reviews Claude's work as an independent bug-finder. Codex has no standing role. Git/GitHub remains the durable convergence point.

**Clarification:** OceanMail's purpose, plan and mission are now foundational. The accepted architecture in this repository changes only when needed, especially to meet law/regulation or verified technical limits such as code, upstream, platform or hardware constraints. Claude has architectural latitude: when it sees the need for an architecture change, it proposes the change to the owner through the escalation gate. The owner and Claude may decide without ChatGPT, and the owner may involve ChatGPT when wanted. The resulting decision is recorded here before implementation. Inside the settled architecture, Claude plans and carries out bounded work from tracked issues and owner direction without a separate planner. Claude merges a PR only when the owner explicitly instructs it to merge that PR. Claude does not count its own review as independent evidence. Independent review comes from ChatGPT at the owner's request or from a separate fresh-context Claude review session.

**Reason:** The project goals are set. Most of the remaining work is implementation and maintenance against those goals, so the owner has moved primary programming to Claude and narrowed ChatGPT to big-picture decisions and occasional independent review.

**Rejected/Previous behavior:** ChatGPT as standing day-to-day planner/director and Codex as primary implementer (2026-09-11 role convergence). Also rejected: treating the architecture as open to change for implementation convenience.

**Affected components:** all.

**Status:** ACTIVE. Supersedes the 2026-09-11 role convergence. Detailed workflow: `docs/specifications/ai-development-workflow.md`.

## 2026-09-26 — Public source and contributor documentation

**Decision:** Project, Station, Desktop, Server and Infrastructure are public.
Code uses AGPL-3.0-only and documentation CC-BY-SA-4.0, with third-party terms
preserved. No DCO or additional inbound agreement is adopted. Contributors use
forks/topic branches and PRs; maintainers merge with protected main and required
checks. Zero required approving reviews is the approved setting.

**Documentation:** Public readers must be able to understand the project from the
five public repositories alone. Remove unavailable historical repository links,
inventories and access instructions; retain technical rationale in accessible docs.
Supersedes the earlier three-component publication proposal and pending-license wording.

**Privacy:** Keep personal and operational information out of public source and
metadata; preserve third-party attribution. No patents by default; prefer meaningful
open disclosures. Source publication does not approve production services, binary
redistribution or RF operation. External-fork acceptance remains unverified.

See [PUBLICATION.md](PUBLICATION.md) and [public collaboration](docs/specifications/public-collaboration.md).

## 2026-09-22 — Personal mail control in Band 2 and encryption boundaries

**Superseded in part on 2026-12-05:** the pending confidentiality choice became mandatory encryption for personal Band 2 content and metadata, with public OCP framing and no plaintext fallback. [ADR-009](docs/decisions/ADR-009-personal-traffic-and-encryption.md) records that direction and signed public Station updates. [ADR-016](docs/decisions/ADR-016-station-keys-and-boat-to-boat-delivery.md) defines native delivery endpoints. The original decision is retained below.

**Decision:** Band 1 is public discovery/route/access coordination plus authorized urgent public updates. Band 2 includes ordinary manifests, requests, receipts, custody/repair/stop-flow/tombstones, account reconciliation, and payload, with expedited mail control within its fairness shares. Bands 0/1/3 are public over HF. Client–own Station, direct Client–Server Internet, and gateway–Server connections are always authenticated and encrypted. Personal HF encryption, if adopted, terminates at Station and Server through untrusted relays/gateways; the deployed path has no plaintext capability or fallback. A single deployment choice remains pending feasibility, not a user or per-message option. External SMTP is a separate boundary without a universal encryption guarantee.

**Status:** ACCEPTED DESIGN; implementation/security validation remains outstanding. Native direct-delivery key boundaries remain unresolved without changing decentralized availability or permitting a plaintext exception. See [ADR-009](docs/decisions/ADR-009-personal-traffic-and-encryption.md).

## 2026-09-21 — Four bands, capped control, and shared broadcasts

**Placement amended by ADR-009 on 2026-09-22:** the following records the original classification; ordinary mail metadata/control now belongs in Band 2.

**Original decision:** Band 0 is Emergency and its own control/propagation; Band 1 is control/manifests/Grid coordination and authenticated Server-designated urgent updates; Band 2 combines local-account and third-party relay payload; Band 3 is shared background broadcast data.

**Lease:** Duration and normal Band 1 allowance are independent tuning inputs. The owner's 2026-09-21 clarification makes ten/four minutes arithmetic examples, not defaults or a fixed 40% ratio. Operating values await measured transport and responsiveness evidence. Band 1 may use the full lease for necessary route establishment, yields at expiry, and returns to its configured normal cap once a route exists. Band 2 uses remaining time. Band 3 has no reserved lease share; use idle opportunities or announced broadcasts when updates exist. Release unused leases early. Emergency preempts ordinary work/budgets while preserving existing authorization gates.

**Fairness and channels:** Band 2 retains local-account and per-Station relay fairness and bounded acceptance against forwarding backlog. Use rendezvous announcements, negotiated addressed Band 1 then Band 2 on the same exchange channel, and time/channel/dataset/version/duration announcements for shared broadcasts. Single-radio listening/check-in and Emergency preemption require bounded validated mechanisms. Passive reception does not grant custody or private-account access.

**Supersession:** Replaces the earlier six-band draft, the 2/6/2 reserved-slot proposal, and the blanket no-full-lease-ordinary-band rule, all preserved in PR/commit history. Also supersedes Decision 0009's old five-band hierarchy. User/ship byte budgets and Station airtime budgets remain capacity controls; initial durations/caps and fairness weights remain tunable.

**Status:** ACTIVE DESIGN; implementation outstanding. See [ADR-008](docs/decisions/ADR-008-four-band-scheduling-and-channel-use.md).

## 2026-09-14 — HF link-capacity tiers and survival mode

**Decision:** OceanMail schedules constrained-link work using progressive delivered-throughput tiers across an initial design range of approximately 0.1–3 kbps. Links below 0.1 kbps enter survival mode, where payload-size and relay costs rise sharply, deferrable/background traffic is normally suppressed, and the Station minimizes airtime while preserving safety, delivery progress, repair, and recovery traffic.

**Clarification:** Survival mode is not local-only and does not absolutely prohibit relay. High-value relay work may remain eligible when withholding it would materially reduce delivery probability, but Emergency eligibility never bypasses the existing technical-capability and legal/operational-permission gates. Capacity tiers and an Emergency label do not independently authorize transmission, unattended operation, or store-and-forward relay.

**Reason:** A binary usable/unusable model either wastes scarce airtime or strands small, valuable traffic when propagation is poor. Progressive cost and eligibility preserve useful delivery behavior without turning a degraded Station into a bulk transit carrier.

**Affected components:** Station scheduler; GRID / CONTROL relay and route selection; STORE / TRANSPORT execution/accounting; compact control, manifest, receipt, tombstone, and reconciliation formats.

**Status:** ACTIVE. See ADR-007.

## 2026-09-11 — Dedicated OceanMail GitHub organization and explicit repository names

**Decision:** OceanMail repositories live under the dedicated `OceanMail` GitHub organization rather than using another project organization as an umbrella merely to share infrastructure. Active component repositories use descriptive names such as `oceanmail-desktop`, `oceanmail-station`, `oceanmail-server`, and `oceanmail-infrastructure`.

**Clarification:** `OceanMail/oceanmail-desktop` is intentionally named for the Desktop component. A generic active repository named `OceanMail/oceanmail` would be ambiguous with the overall project/organization and is not the current naming model.

**Reason:** OceanMail is an independent multi-repository product/ecosystem with its own collaboration, permissions, publication, Actions, secrets, and contributor boundaries. Clear component names reduce ambiguity as the organization grows.

**Rejected/Previous behavior:** placing OceanMail under another project organization solely to share runners, or retaining the active Desktop repository as generic `oceanmail`.

**Affected components:** all OceanMail repositories and organization administration.

**Status:** ACTIVE.

## 2026-09-11 — Self-hosted CI runners are organization-scoped shared infrastructure

**Decision:** OceanMail self-hosted GitHub Actions runners should normally be registered at the `OceanMail` organization scope and shared with authorized active repositories, rather than being owned by one repository and repeatedly reconfigured as work moves between repositories.

**Clarification:** Runner-group and repository access controls must exclude public repositories and untrusted fork code from trusted self-hosted execution. Workflow conditions and VM snapshots are not substitutes for this boundary. Public validation now uses GitHub-hosted runners.

**Status:** Policy retained; private operational identities/configuration removed from this publication-facing record by owner direction. Administrative exclusion still requires verification. See `OceanMail/oceanmail-infrastructure/docs/CI-RUNNERS.md` for public security requirements.

## 2026-09-11 — Organization-level project spine

**Decision:** `OceanMail/oceanmail-project` is the authoritative home for organization-level definition, architecture, terminology, repository inventory, cross-repository decisions, current project state, workstream orientation, and AI/contributor operating rules.

**Clarification:** Component repositories remain authoritative for their source code and component-specific implementation documentation.

**Reason:** Long-running AI/chat context is disposable and cannot be the durable source of project truth.

**Rejected/Previous behavior:** `oceanmail-desktop/docs` previously claimed program-level cross-repository authority.

**Affected components:** all OceanMail repositories.

**Status:** ACTIVE. See ADR-001.

## 2026-09-11 — AI/contributor role convergence

**Decision:** Owner remains final decision-maker. ChatGPT is primary architecture/system-design/planning/coordination lead. Codex is primary implementation/coding agent. Claude is a supporting architecture/review agent and independent critic. Git/GitHub is the durable convergence point.

**Clarification:** Codex is the default agent for actual repository implementation work and normally operates from the Linux client/bash environment. Claude may provide proactive advisory critique when useful, including when ChatGPT asks it to review an architectural decision for risks, alternatives, missing considerations, or improvements. Claude is not a competing architecture authority or mandatory approval layer; ChatGPT remains the primary designer and decides which Claude suggestions, if any, are incorporated into project direction or implementation instructions.

**Reason:** Multiple agents are useful only if decisions converge into one durable source of truth and architecture ownership remains unambiguous.

**Rejected/Previous behavior:** agent-specific project truth, chat-only architectural continuity, or treating Claude/Codex output as an independent architecture authority.

**Affected components:** all.

**Status:** SUPERSEDED 2026-10-27 by "Claude becomes primary programmer; architecture is foundational". Retained as history.

## 2026-09-11 — Desktop Mail hierarchy and queue ownership

**Decision:** Each OceanMail Desktop account presents the Mail hierarchy `Inbox / Available / Saved / Drafts / Sent / Trash`. There is no user-facing OceanMail Outbox.

**Clarification:** `Available` is an account-scoped remote-manifest/pseudo-folder view, not IMAP. `Saved` is a real mailbox/folder where supported. `Sent` is native Sent augmented only with truthful authorized Station evidence when securely correlated. `Trash` is the account's normal IMAP `\Trash` special-use folder and is expected; it is not an Outbox substitute. After ordinary mail is durably handed to the accepted Station/mail-submission boundary, persistent queueing, retry, constrained-link execution, and transport/receipt evidence belong to Station/store-transport state rather than to a Desktop-owned Outbox queue.

**Reason:** Thunderbird's native Local Folders/Outbox artifact and older OceanMail prototype terminology can falsely imply that Desktop owns constrained-link queue state or that a local queue state proves remote progress. The accepted model keeps familiar mailbox concepts while preserving truthful Station evidence semantics.

**Rejected/Previous behavior:** a user-facing OceanMail Outbox and any UI model that treats Thunderbird/local queue state as the authoritative constrained-link transport queue.

**Affected components:** Desktop; Desktop↔Station evidence/status boundary; future account-scoped Station APIs.

**Status:** ACTIVE. Detailed Desktop implementation truth remains in `OceanMail/oceanmail-desktop`.

## 2026-09-11 — Station deployment, local WLAN, and hard-power-loss requirements

**Decision:** OceanMail-operated permanent gateways use the same Station software as vessel Stations. Station hardware may use different reference profiles: low-power passive ARM64 for owner/vessel appliances and fanless x86-64/thin-client/N100-class hardware for permanent institutional gateways. A Station-provided Wi-Fi network is an OMail/OChat/management service network only, not a NAT/general Internet router. Routine abrupt power removal must be supported as normal marine operation, with automatic crash-safe recovery and resume on power restoration.

**Clarification:** Wi-Fi may operate as local AP, upstream client, or proven concurrent AP+STA where hardware permits; a second USB Wi-Fi adapter is acceptable. Do not assume concurrent AP+STA from a specific SBC without qualification. Durable storage quality matters more than large capacity; permanent Internet-connected gateways are transit nodes with bounded queues/logs/cache.

**Reason:** Vessel installations may have only switched DC power and Wi-Fi-only Starlink/marina connectivity, while permanent shore gateways favor serviceability and durability over minimum watts.

**Affected components:** Station, Infrastructure, hardware qualification, client discovery/management.

**Status:** ACTIVE design requirement. See `docs/specifications/station-deployment-power-networking.md`.

## 2026-09-11 — Hosted backend is logically decomposed but initially co-deployable

**Decision:** Hosted OceanMail functions are independent logical services with explicit APIs/data ownership, but may initially run together on one VPS or a small number of VPSs. Service domains include Internet-mail conversion, account/identity/auth, encrypted telemetry/log analytics and reputation/abuse processing, Grid coordination/data publishing, software health/update/config/data distribution, and internal administration.

**Clarification:** Native OMail transport/store-and-forward remains Station-owned and decentralized. Hosted Grid services aggregate/coordinate/publish selected authoritative data; they are not a mandatory real-time transport/routing engine. Telemetry is structured operational evidence used for reputation, contribution, abuse/AUP, reliability, network health, and statistics, not merely debug logging.

**Reason:** Preserve autonomous Station behavior while allowing hosted functions to scale independently without redesign.

**Affected components:** Server, Station, Infrastructure, Grid/control.

**Status:** ACTIVE architectural direction. See `docs/architecture/backend-service-decomposition.md`.

## 2026-09-04 — Public Internet mail is centralized; native OMail is not

**Decision:** OceanMail-operated Server/infrastructure is the sole public Internet SMTP/MX boundary. Internet-connected Stations and gateway Stations do not deliver directly to arbitrary public SMTP systems and are not independent public Internet MTAs.

**Clarification:** This centralization applies only when traffic crosses between native OMail and conventional public Internet mail/services. Native boat-to-boat/store-carry-forward OMail remains decentralized and must continue without Internet or central Server availability. A central outage may delay and queue/retry Internet-boundary work but must not disable viable native OMail paths.

**Reason:** Centralizing reputation, DKIM/SPF/DMARC, destination retries, bounce handling, abuse controls, and public-mail operations reduces Station complexity and trust surface without sacrificing native OMail capability.

**Rejected/Previous behavior:** direct public SMTP delivery from gateway Stations or privileged per-Station access to a central public-mail smarthost.

**Affected components:** Server, Infrastructure, Station gateway behavior, Desktop delivery semantics.

**Status:** ACTIVE. See ADR-006.

## 2026-09-11 — Station STORE/TRANSPORT and GRID/CONTROL separation

**Decision:** OceanMail Station has a logical **STORE / TRANSPORT Plane** and **GRID / CONTROL Plane** joined through Station-owned core identity/configuration/API/event/state boundaries. GRID / CONTROL decides network behavior and policy; STORE / TRANSPORT coordinates authoritative stores/transports, executes accepted work, and reports measurable evidence.

**Clarification:** Relay and gateway policy, peer/topology observations, reputation/telemetry inputs, map/network state, and OChat Grid behavior belong to GRID / CONTROL. HERMES, Mercury, Taylor UUCP, Postfix, Dovecot/mailbox storage, ordinary IP, and later accepted adapters remain STORE / TRANSPORT responsibilities and must not absorb OceanMail Grid policy merely because they hold or move bytes. The split is logical and does not require separate processes or machines.

**OChat:** OChat is ephemeral GRID / CONTROL behavior using shared STORE / TRANSPORT resources; it is not durable OMail store-and-forward traffic. OMail may preempt OChat, eager/reluctant relay modes do not govern ordinary OChat forwarding, and OChat airtime/resource policy remains separate.

**Reason:** Keep OceanMail network intelligence/policy independent from upstream transport/store implementations and allow transport evolution without changing Grid semantics.

**Rejected/Previous behavior:** embedding OceanMail relay/gateway/OChat/routing policy into lower-layer transport components, or treating OChat as durable mail because it shares radio/IP resources.

**Terminology:** the original September 4 name `Mail / Transport Plane` was broadened to `STORE / TRANSPORT Plane` to include authoritative durable store/queue coordination and evidence.

**Affected components:** Station, Desktop/management surfaces that expose Station state, Server/gateway policy, future Grid services.

**Status:** ACTIVE. See ADR-004 and `OceanMail/oceanmail-station/docs/OCEANMAIL_0_2_PRODUCT_STATION_DECISIONS.md`.

## 2026-09-11 — Relay and gateway mode semantics retained from current Station authority

**Decision:** While a Station is running there is no relay `Off` mode. Relay behavior is **Eager** or **Reluctant**. Eager relays advertise availability and may be selected normally, subject to Station resource controls. Reluctant relays do **not** advertise; they listen and may intervene as fallback for Emergency or stranded/stalled Ordinary traffic when accepted Grid policy determines help is warranted.

Gateway policy is independent of relay willingness and uses **Full**, **Minimal**, and **Off** for ordinary third-party gateway service:

- **Full** normally offers ordinary third-party gateway service.
- **Minimal** normally does not, but may provide fallback for stranded/stalled Ordinary traffic when no suitable Full Gateway/route exists or excessive delay has accumulated.
- **Off** offers no ordinary third-party gateway service.
- **Emergency** remains eligible in all gateway modes when the Station is technically capable and legally/operationally permitted to assist.

**Clarification:** Reluctant is silent fallback behavior, not an advertised low-preference relay. Minimal is fallback-oriented, not equivalent to Off. `Important` metadata and credits do not affect relay precedence or gateway/path selection.

**Superseded detail:** the September 4 `Minimal/Priority Gateway` idea depended on an ordinary sender-selectable Priority class. The later Emergency/Ordinary decision removed that class, so current Minimal behavior uses route failure/stall/accumulated delay for Ordinary traffic rather than Priority labeling.

**Reason:** Preserve current Station/Grid semantics, keep relay and gateway willingness orthogonal, and prevent old 0.1/early-0.2 mode names or Priority-era assumptions from being reintroduced.

**Rejected/Previous behavior:** relay `Off` while the Station is running; advertising Reluctant relays as merely lower-priority relays; Priority-only Minimal Gateway semantics.

**Affected components:** Station, Desktop status/controls, Grid/control, Server/gateway policy.

**Status:** ACTIVE; implementation remains incomplete. See ADR-004 and Station component documentation for detailed current semantics and legal/operational qualifications.

## 2026-09-06 — Emergency/Ordinary replaces ordinary transport Priority

**Decision:** Emergency is the only user-originated mail class that changes transport precedence. Ordinary mail may be marked `Important`, but that is metadata only. Recipient ordering of Available mail is retrieval intent within ordinary work, not a new RF priority class.

**Reason:** Sender-selectable ordinary Priority predictably collapses into overuse and can crowd shared constrained capacity.

**Rejected/Previous behavior:** 0.1 Normal/Priority ordinary transport classes where they conflict.

**Affected components:** Desktop, Station scheduler, accounting/policy, Available.

**Status:** ACTIVE. Original rationale remains in Desktop Decision 0009 pending historical decision migration/indexing.

## 2026-09-04 — Visual identity direction: integrated `O` mark and wordmark

**Decision:** The current OceanMail visual-identity direction is a simple integrated wordmark using the deep-navy plus cyan/teal palette. The standalone symbol also replaces the initial `O` in `OceanMail`: a simple `O`/globe/ocean form crossed by one letter/envelope/sail-like swoosh. The `M` in `Mail` is intended to become an envelope-derived glyph occupying the same typographic footprint as the normal `M`.

**Clarification:** Final artwork is not approved. For the envelope-derived `M`, the envelope itself must form the letter: its left/right outer edges are the `M` stems and the bottom edge of the envelope flap supplies the inward diagonals/central valley. An ordinary `M` with a chevron, notch, or envelope decoration does not satisfy the requirement.

**Reason:** The brand should be immediately recognizable, memorable at small sizes, simple enough to work in one color, and maritime/mail-oriented without becoming a literal multi-icon illustration.

**Rejected/Previous behavior:** complex globe/sail/wave/network illustrations; face/lips-like wave compositions; literal globe grids; exaggerated retro display type; and treating the earlier 1970s/1980s, Art Deco, or Streamline/Loewy explorations as final direction.

**Affected components:** organization branding, Desktop packaging/UI, web/public identity, documentation, and future brand assets.

**Status:** ACTIVE DESIGN DIRECTION; final geometry, type, exact colors, vector masters, and trademark/similarity review remain unresolved. See `docs/specifications/visual-identity.md`.

## 2026-09-03 — HERMES/Mercury upstream-first communications foundation

**Decision:** OceanMail 0.2 uses HERMES-derived store/transport behavior with Mercury as the preferred open HF modem baseline. Additional transports remain behind the Station boundary.

**Reason:** Avoid rebuilding lower-layer communications work already maintained upstream and reach real testing sooner.

**Rejected/Previous behavior:** mandatory clean-sheet OceanMail -> BEMPIC -> M4P -> DataLink stack.

**Affected components:** all communications architecture.

**Status:** ACTIVE. See ADR-002.

## 2026-09-02 — BEMPIC frozen; M4P tabled for OceanMail 0.2

**Decision:** BEMPIC development is frozen and M4P integration is tabled for the active OceanMail path.

**Clarification:** BEMPIC is preserved as independent research and may resume only if comparative evidence justifies the added protocol/maintenance burden. M4P remains an external reference design, not an OceanMail dependency or a layer beneath/alongside HERMES/Mercury.

**Boundary:** HERMES/Mercury/Taylor UUCP owns the active STORE / TRANSPORT baseline. It does not itself provide OceanMail's future public-network identity, federation, service/gateway discovery, relay selection, reputation, or opportunistic-routing policy; those concerns remain evidence-gated GRID / CONTROL work above the transport boundary.

**Evaluation rule:** Later M4P specification improvements do not automatically reopen this decision. Reconsider integration only through a deliberate architecture decision backed by an accessible implementation, a workable answer for the required interoperability/federation scope, and comparative RF/field evidence showing a missing capability or material advantage over the HERMES/Mercury baseline.

**Reason:** HERMES/Mercury provides a functioning baseline that must be measured before another store-forward, fragmentation, receipt, or scheduling layer is added. Parallel lower-layer machinery would duplicate responsibility and evidence semantics.

**Affected components:** BEMPIC, historical 0.1 stack, Station STORE / TRANSPORT, future GRID / CONTROL.

**Superseded in part (2026-12-06):** BEMPIC no longer resumes as an independent protocol. The owner chose OCP (ADR-014, entry "OCP chosen as the transport layer on Mercury" above); BEMPIC's requirements are carried forward as candidate later OCP versions, built only where measurement justifies them. The authorized OCP 0.1 prototype is lab code in the S0 simulator; the production OCP implementation and its repository remain a separate decision (ADR-014). The M4P part of this entry is unchanged.

**Status:** SUPERSEDED IN PART by the 2026-12-06 OCP decision (BEMPIC as an independent track). M4P tabling remains ACTIVE; the archived BEMPIC repositories stay frozen and read-only.

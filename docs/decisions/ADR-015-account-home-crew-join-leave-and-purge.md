# ADR-015 — Account home, crew join/leave, and Station purge

Status: ACCEPTED (owner, 2026-12-07 15:45 AKST). Points 1–4 were agreed by the owner on 2026-12-05, and the five open questions were answered the same day (see "Owner answers"). The ADR-009 encryption boundary stands unchanged (owner, 2026-12-05 20:46 AKST); see section 6. Nothing here is implemented.
Date: 2026-12-06
Authority requested: owner.
Builds on: ADR-003 (the Server owns hosted accounts and mailboxes; the Station owns onboard state), ADR-009 (encryption boundaries; the client, own ship Station and Server may process plaintext), ADR-013 (device pairing, account grants need the account holder's own mail credential).
Related: [identity workstream](../../workstreams/identity-accounts.md) (lists "final purge" as an open decision), [Station/client implementation gates](../specifications/station-client-implementation-gates.md) (storage/key-separation gate), ADR-011 (addressing and naming).

## Context

ADR-013 decides how a crew device gets onto a Station and how an account is granted there. It does not decide where a person's mail lives, or what happens when that person leaves the boat. Crew change boats. A delivery skipper may be aboard for three weeks. A charter guest may be aboard for a week. If the Station were the mailbox's home, every crew change would need a mailbox migration between Stations over HF or a dock connection, and the old Station would keep a stranger's mail indefinitely.

Owner statements, 2026-12-05:

- Users should hold their mail on their own devices and be able to read it off the boat.
- A user's mail cannot be read by others. It is encrypted and authenticated.
- A user who leaves one crew and joins another should not need a mailbox migration.
- The Station admin may set an expiry for when a departed user is purged from the Station.

Analogy: the Server is the person's home address. The Station is the post office at the marina where they are staying. The post office holds mail while they are in town and forwards what they send. When they leave town, the post office keeps what is already in their box for a week in case they come back, puts nothing new in it, then empties it. New letters wait at the home address. The postmaster can set the closing date but cannot open the letters.

## Proposed decision

### 1. The account belongs to the person; its home is the OceanMail Server (agreed)

- An account is a person's, not a boat's. The Server mailbox is the account's authoritative copy (ADR-003).
- The account exists before and after any Station grant. Losing, replacing or leaving a Station never deletes the account.
- **The Server copy is never deleted by delivery** (owner, 2026-12-07 15:46 AKST). Mail stays on the Server even when it has landed on one or more Stations (for example two Stations at once) and on devices. Nothing is removed from the Server mailbox until the user flags that item for deletion. Station purge, Station delivery and device sync never delete Server copies.

### 2. The Station holds a working copy (agreed)

- For each account granted on it, the Station holds what it needs to be the boat's post office:
  - outbound mail not yet confirmed to have left the boat;
  - inbound mail received over HF and not yet confirmed on a device or at the Server;
  - a bounded recent-mail window so devices on the boat can sync without the Internet.
- The Station copy is not authoritative. Its size grows with crew count times window length, not with mailbox history. This keeps Station storage bounded and answers part of the webmail/IMAP storage concern: a full IMAP history lives at the Server, not on the boat.
- The window length is configurable per Station. The default is tuning, not part of this decision.

### 3. Devices keep their own copies (agreed)

- Native apps (ADR-013) keep the user's mail on the device, so the user can read it after leaving the boat.
- A device copy is the user's own. Station purge never reaches into a device.

### 4. Changing boats means re-pairing, not migrating (agreed)

- Joining a boat: the user pairs a device with the new Station (ADR-013) and grants their account there with their own mail credential.
- The new Station fills its working copy from the Server when it has an Internet or gateway path. Otherwise it starts empty for that account and fills as mail arrives.
- There is no Station-to-Station mailbox migration, over HF or otherwise.

### 5. Leaving: departure date, grace period, purge

- **Departure date.** The admin sets a departure date for an account on their Station. The user can also set their own. Either can change or cancel it before it passes.
- **At departure**, the account's grants on that Station end:
  - the user's devices lose access to that account through this Station;
  - the user keeps access through the Server and their own device copies;
  - the Station stops accepting new outbound mail for the account.
- **Grace period.** The default is 7 days, configurable per Station (owner, 2026-12-22; it was 30 days). Its purpose is a reversal window. During grace, the Station:
  - keeps the working copy it already has;
  - keeps draining unsent outbound mail and unsynced inbound mail toward the Server, as ordinary traffic;
  - takes no new inbound mail aboard for the account, from a gateway, the Internet, another boat or someone aboard the same boat. An item whose transfer had not finished at departure counts as new. That mail waits in the account's Server mailbox (section 1), and the Station does not forward it.
- **Relay traffic is not affected.** Mail this Station carries onward for other Stations follows relay rules, even when it is addressed to a departed account.
- **Reversal.** Until the purge is due, the account holder (with their mail credential) or the Station admin can restore the account (owner answer Q21, `DECISIONS.md` 2026-12-09). The held mail and the device grants work again at once. The Station reports the return as a new join, which the account holder confirms with their Server login (ADR-023 decision 7). The Server then queues the mail that waited, within that Station's fill window.
- **Purge.** At the end of grace, the Station deletes the account's working copy, its content keys, its account grants, and its device-to-account links. The admin may schedule the purge; the admin may not read anything in order to do it. Purge is idempotent and resumable, so a power cut mid-purge finishes on restart.
- **Purge record.** The Station keeps one non-content audit event: an account reference, departure date, purge time, item counts, and how many items were still unsynced. Evidence stays truthful: a purge record says the copy was deleted, not that the mail was delivered.

### 6. "The admin can never read" — what that means, precisely

- **Permissions.** No Station permission or role, including `station_admin` and Captain, grants reading another account's mail, folders or headers. This matches the identity workstream rule and ADR-013: roles grant nothing, and account grants need the account holder's own credential.
- **At rest.** Each account's working copy is encrypted with a per-account content key. That key is wrapped so the Station can do unattended transport work, but no admin action unwraps it for reading. The exact key-availability design is the open storage/key-separation gate. *(Settled 2027-01-01 by [ADR-033](ADR-033-station-storage-and-keys.md): the Station files mail with the person's public key and can't unwrap the private half at all.)* This ADR adds the requirement that purge destroys the wrapped key first, so leftover ciphertext is unreadable even if deletion of the data is incomplete.
- **Limit under current ADR-009, stated honestly.** ADR-009 lets the own ship Station process plaintext while it transports mail. Someone with root access to the running Station hardware could in principle read mail during processing. "The admin can never read" is therefore a product and permission guarantee plus encryption at rest. It is not a guarantee against a person who takes over the hardware's operating system. Product text must not claim more.

## Owner answers (2026-12-05 17:39 AKST)

1. **Grace length and floor.** Agreed: 30 days default (changed to 7 days on 2026-12-22, see "Owner amendments"). The admin may shorten grace, but not below 7 days without the departing user's own confirmation.
2. **Mail still unsynced at the end of grace.** Purge anyway. The user can still get the items from the Server. Warn the user's devices and the admin from 7 days before purge (with the 7-day default, from the departure itself), and record the unsynced count in the purge record.
3. **Transport evidence after purge.** Agreed: keep vessel-level transport evidence and strip the account binding at purge. The owner adds a wider requirement. Stations need long-retention logs that outlive the data they describe:
   - a transport log;
   - a transaction log;
   - records of contacts;
   - details on other Stations, including a history of where another Station was over time, so the record can help if a ship goes missing.

   These logs are out of scope here and need their own decision on retention, privacy and who may read them.
4. **Inbound routing after departure.** Agreed, and a priority: routing changes as soon as a user registers with a new Station or departs one. The Station sends the registration or departure notice on its next Server contact. The Server delivers inbound mail to every Station where the user holds an active grant (not departed), consistent with answer 5. A new registration is added to that set immediately; it does not remove the others.
5. **Two Stations at once.** Yes. A user's mail may exist on dozens of boats: on their own Stations, and on relays (including Reluctant relays holding packets as backups until they expire). Purge on the user's own Station does not reach relay-held copies. Relay copies expire under relay rules and never hold keys for traffic that does not terminate there (ADR-009).

**Root access, considered and kept at ADR-009.** The owner asked whether root on a Station could be kept out of user mail entirely. Sealing content to the user's own devices was briefly chosen (2026-12-05 20:23 AKST), then withdrawn the same evening: "revert to the plan prior to adr-016". The ADR-009 boundary stands. The own ship Station and the Server may process plaintext; mail at rest is encrypted, and the admin holds no user content keys. Section 6 states the remaining limit.

## Consequences

- The Station never becomes a long-term mail archive, which bounds disk needs and privacy exposure.
- A Station failure or replacement loses only what had not yet reached the Server or a device.
- The Server needs per-account Station routing state and a departure notice. The Station needs a per-account lifecycle: granted, departed (grace), purged.
- The Desktop and native apps need a "you are leaving this boat" view: the departure date, the grace end, and the unsynced count.
- The identity workstream's open "final purge" item is settled once this ADR is accepted.

## Owner amendments (2026-12-08 22:47Z)

**Q16** (owner, 2026-12-08 22:47Z): "relay copy deleted 7 days after onward custody; undeliverable items expire after 30 days with failure notice to sender's Station".

This adds relay retention rules to answer 5 above, which left relay copies to "relay rules".

Source: the owner's exact wording is not in the repository or in [issue #77](https://github.com/OceanMail/oceanmail-project/issues/77); the quote above is the issue's own statement of the answer. Station issue: [station #117](https://github.com/OceanMail/oceanmail-station/issues/117). This note does not change this ADR's status, and nothing in it is implemented.

## Owner amendments (2026-12-22 18:04Z)

**Q75** (owner, 2026-12-22 18:04Z): after the leave date, existing mail is held for 7 days and no new email is received, "just so there is a reversal window".

What this changes in section 5:

- The default grace period is 7 days instead of 30. It stays configurable per Station. The floor in answer 1 is unchanged: less than 7 days needs the departing user's own confirmation.
- The Station no longer accepts straggling inbound mail during grace and forwards it to the Server. It takes none aboard.

**Same-boat mail** (owner, 2026-12-23 20:33Z): "if a person leaves the boat, the mail goes to the server". After the leave date, new mail for that person goes to their Server mailbox, including mail written by someone aboard the same Station. It is not delivered on the Station. It travels as the full copy that every Station-originated message sends to the Wharf (OMail object spec D2), and the sender's status must not claim local delivery.

What the owner's words of 2026-12-22 did not say, and how this ADR reads it from rules already accepted:

- **Mail that arrives during the 7 days** waits in the Server mailbox. The Server never deletes a user's mail until the user flags it (section 1), and it delivers only to Stations where the user has an active grant (answer 4). Nothing is lost or bounced because of the departure.
- **Unsent outbound mail** keeps draining, as section 5 already said.

Station `main` still has the 30-day default. It has no rule yet for inbound mail to a departed account.

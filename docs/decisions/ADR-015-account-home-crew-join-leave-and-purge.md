# ADR-015 — Account home, crew join/leave, and Station purge

Status: PROPOSED. The core points (1–4 below) were agreed by the owner on 2026-12-05. The details and open questions still need an owner decision. Nothing here is implemented.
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

Analogy: the Server is the person's home address. The Station is the post office at the marina where they are staying. The post office holds mail while they are in town and forwards what they send. When they leave town, the post office keeps their box for a month in case something straggles in, then empties it. The postmaster can set the closing date but cannot open the letters.

## Proposed decision

### 1. The account belongs to the person; its home is the OceanMail Server (agreed)

- An account is a person's, not a boat's. The Server mailbox is the account's authoritative copy (ADR-003).
- The account exists before and after any Station grant. Losing, replacing or leaving a Station never deletes the account.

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
- **Grace period.** The default is 30 days, configurable per Station. During grace, the Station:
  - keeps the working copy;
  - keeps draining unsent outbound mail and unsynced inbound mail toward the Server, as ordinary traffic;
  - accepts straggling inbound mail for the account and forwards it toward the Server instead of holding it for local devices.
- **Purge.** At the end of grace, the Station deletes the account's working copy, its content keys, its account grants, and its device-to-account links. The admin may schedule the purge; the admin may not read anything in order to do it. Purge is idempotent and resumable, so a power cut mid-purge finishes on restart.
- **Purge record.** The Station keeps one non-content audit event: an account reference, departure date, purge time, item counts, and how many items were still unsynced. Evidence stays truthful: a purge record says the copy was deleted, not that the mail was delivered.

### 6. "The admin can never read" — what that means, precisely

- **Permissions.** No Station permission or role, including `station_admin` and Captain, grants reading another account's mail, folders or headers. This matches the identity workstream rule and ADR-013: roles grant nothing, and account grants need the account holder's own credential.
- **At rest.** Each account's working copy is encrypted with a per-account content key. That key is wrapped so the Station can do unattended transport work, but no admin action unwraps it for reading. The exact key-availability design is the open storage/key-separation gate. This ADR adds the requirement that purge destroys the wrapped key first, so leftover ciphertext is unreadable even if deletion of the data is incomplete.
- **Limit, stated honestly.** ADR-009 lets the own ship Station process plaintext while it transports mail. Someone with root access to the running Station hardware could in principle read mail during processing. "The admin can never read" is therefore a product and permission guarantee plus encryption at rest. It is not a guarantee against a person who takes over the hardware's operating system. Product text must not claim more.

## Open questions for the owner

1. **Grace length and floor.** 30 days default (agreed in principle). Recommendation: let the admin shorten grace, but not below 7 days without the user's own confirmation. That way an admin cannot wipe mail that exists only on the Station by setting the date to today.
2. **Mail still unsynced at the end of grace.** Recommendation: purge anyway, because privacy and the departed user's rights win. Warn the user's devices and the admin from 7 days before purge, and record the unsynced count in the purge record. Alternative: hold the unsynced items, still encrypted, until they drain.
3. **Vessel-wide transport evidence after purge.** Recommendation: keep vessel-level transport evidence for its normal retention, because it contains addresses and message identifiers, not content. Strip it of the account binding (ADR-013 submission account) at purge.
4. **Inbound routing after departure.** The Server must stop routing the account's mail to the old Station once departure is known. That needs a Station-to-Server departure notice, and it ties into ADR-011 addressing. Recommendation: the departure notice rides the next Server contact, and the Server treats the newest granted Station as the delivery target.
5. **Two Stations at once.** Can one person be granted on two Stations simultaneously, for example an owner with two boats, or a gateway plus a boat? Recommendation: yes. Each Station holds its own working copy and the Server routes to the most recently active one. Re-pairing elsewhere does not by itself trigger a departure.

## Consequences

- The Station never becomes a long-term mail archive, which bounds disk needs and privacy exposure.
- A Station failure or replacement loses only what had not yet reached the Server or a device.
- The Server needs per-account Station routing state and a departure notice. The Station needs a per-account lifecycle: granted, departed (grace), purged.
- The Desktop and native apps need a "you are leaving this boat" view: the departure date, the grace end, and the unsynced count.
- The identity workstream's open "final purge" item is settled once this ADR is accepted.

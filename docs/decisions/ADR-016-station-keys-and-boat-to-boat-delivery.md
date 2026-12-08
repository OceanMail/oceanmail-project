# ADR-016 — Station keys and boat-to-boat delivery

Status: ACCEPTED (owner approved the PR 2026-12-05 22:07 AKST; answers to its two questions below). It records owner requirements from 2026-12-05 (AKST), listed in Context. Nothing here is implemented, and no cryptographic library or format is selected.
Date: 2026-12-06
Authority requested: owner.
Builds on:
- ADR-009 (Band 2 personal traffic encrypted; the own ship Station and the Server may decrypt; relays and gateways carry ciphertext);
- ADR-011 (public and Grid addresses; a cached, signed public-to-Grid directory);
- ADR-014 (OCP; sealed items identified by content fingerprint);
- ADR-015 (account home on the Server; a user may be active on several Stations).

Related: ADR-009 requires encryption for personal Band 2 traffic. This ADR resolves the native Station-to-Station encryption endpoints; the Available logical contract (Station `docs/AVAILABLE_MANIFEST_ACCOUNT_CONTRACT.md`).

## Context

ADR-009 encrypts personal Band 2 traffic between the ship Station and the Server, and leaves direct Station-to-Station delivery as an explicit open boundary: "Its exact encryption/key boundary must be reconciled before implementation." Boat-to-boat mail is core: Bob on one boat writes to Joe and Frank on two other boats, maybe over several hops, possibly with no boat online. If everything were sealed only to the Server, Joe's and Frank's Stations could not open it until it went ashore and came back, and offline mesh delivery would be lost.

Owner requirements (2026-12-05, AKST):
1. **Pull model.** Delivery is notice, then approval, then transit. Content moves only after the recipient approves it.
2. **Auto-approve checkboxes per user:**
   - the sender is in my address book;
   - the sender is in my auto-approve group;
   - the whole message is under a fixed size;
   - its attachments are under a fixed size.

   The sizes are hard-set, not user-chosen.
3. **Notices go to both** the recipient's Station and the Server.
4. **The Server keeps a copy of everything** under the retention rules.
5. **No Server master key.** An earlier idea of one Server key that decrypts anything sent to any Station is dropped (owner, 2026-12-05 21:53 AKST).

Analogy: each boat's post office has its own padlock, and anyone can get an open copy of it from a phone book signed by OceanMail. Bob's post office puts the letter in one strongbox and hangs on it a small lockbox for each addressee's post office and one for the Server. Relays carry the strongbox without being able to open it. Joe's and Frank's post offices each open their own small lockbox to get the strongbox key, and so does the Server.

## Proposed decision

### 1. Every Station has its own encryption key pair

- Each Station generates a long-term encryption key pair at setup. The private key stays on that Station.
- It is separate from the Station's TLS CA key (ADR-013) and from device keys: one key, one job.
- The Server has its own encryption key pair for receiving copies. It is a normal recipient key, not a master key, and it cannot open anything that was not also sealed to it.

### 2. A signed key directory that works offline

- The Server signs a **Station key record** for each Station: Grid name (call sign, ADR-011), public encryption key, validity period, and a serial number.
- Records are public: they contain no personal data and no secret. They travel in Band 1 alongside other public Grid state, and every Station caches the set it has seen.
- A Station trusts a record only if the Server's signature checks out against the directory signing key provisioned at setup. A record can therefore arrive from any neighbour, including over a relay, and still be trusted.
- The public-to-Grid mapping (which Stations a person is active on) follows ADR-011's signed directory. It is personal data, so it does not go public in Band 1; how it is distributed is ADR-011's open directory item.

### 3. One sealed object, several recipients

- The sending Station encrypts each message once, with a fresh random content key. It then wraps that content key separately to each destination Station key and to the Server key.
- Bob to Joe and Frank is therefore one sealed object with three small wrapped keys. Relays carry one copy, not three, which saves airtime.
- If the recipient is active on several Stations (ADR-015), the content key is wrapped to each of those Stations that the sender's directory shows.
- If the sender has no valid key record for a destination, the message is sealed to the Server only. The Server delivers it once the recipient's Station is reachable. Mail is delayed, never sent in plaintext or to an unverified key.
- Sealed objects keep ADR-014's rules: one fingerprint, immutable across hops and retries, resumable by byte range.

### 4. Notice, approval, transit (pull model)

This is the existing Band 2 "Available metadata, then recipient selection" model (ADR-009), made concrete for boat-to-boat delivery.

1. **Notice.** The sending Station sends a small notice: sender, size, attachment sizes and the item fingerprint, sealed the same way to the destination Stations and the Server. Notices go to both the recipient's Station and the Server (requirement 3).
2. **Approval.** The recipient's Station checks the user's auto-approve rules (section 5). If they match, it requests the item at once. If not, the notice waits in the user's Available list until the user approves or declines it on a device.
3. **Transit.** Only approved items move in full. A declined item is not transferred to that Station, and its notice records the decline as evidence. Declining does not delete the Server copy (requirement 4).

Evidence stays truthful. Notice delivered, approved, transferred, and read are separate steps; none is inferred from a later one.

### 5. Auto-approve rules

- Each user has four checkboxes, all off by default:
  - **sender in my address book**;
  - **sender in my auto-approve group**;
  - **message under the size limit**;
  - **attachments under the size limit**.
- A message is auto-approved if any checked rule matches. A size rule matches only if the whole message, or every attachment, is under the limit.
- The two size limits are hard-set network values, the same for every user. Users only turn the checkboxes on or off. The values are tuning, set later from measurement, and are not part of this decision.
- The rules are evaluated on the recipient's own Station, so approval works offline. The user's address book and auto-approve group are synced to their Station as part of the ADR-015 working copy.
- Auto-approval is a recipient-side choice. A sender cannot mark their own message as approved.

### 6. Server copy and retention

- Every boat-to-boat message is also sealed to the Server key (section 3), and its notice goes to the Server.
- The Server gets the sealed object over its next contact with any Station on the path, or with a gateway. It stores the object as the account-home copy under the retention rules (ADR-015). The long-retention transport and contact logs remain a separate ADR.
- The Server copy is how a user gets mail that their Station purged (ADR-015) or that was sealed only to the Server.

### 7. Rotation, replacement, compromise

- A Station rotates its key on a schedule, and the Server signs a new record with a higher serial number. Senders use the newest valid record they hold.
- A Station keeps old private keys only until mail sealed to them has drained, up to a bounded period, and then destroys them.
- If a Station is replaced or lost, the Server signs a revocation record that travels in Band 1 like any key record. Mail still sealed to the old key is recovered from the Server copy.
- If a Station key is compromised, revoke it at once. Mail already sealed to that key must be treated as exposed. Product text must not claim otherwise.

## Owner answers (2026-12-05 22:11 AKST)

1. **Auto-approve group** is a per-user flag on address-book entries, not a separate list.
2. **The notice is never skipped.** Auto-approve only means the user has already ticked the box that triggers the download. Approved items still obey the user's own quota and the Station's quota (ADR-009 accounting; Station `docs/GRID_ACCOUNTING_METERING.md`). When either quota is used up, the user still gets the notice and sees each item's state:
   - **notice received**;
   - **approved** (manually or by a rule) and **scheduled for download**, with the reason it waits, such as user quota, Station quota or no link;
   - **download in progress**, with bytes received;
   - **downloaded**.

   These states are evidence. Each is shown only once its own recorder observed it, never inferred from a later state.

## Consequences

- Boat-to-boat mail works with no boat online and no Server reachable, as long as the sender holds a valid key record for each destination Station.
- Relays and gateways never hold keys and carry one copy per message.
- The Server holds a copy of every message without any master key. A Server compromise exposes only what was sealed to the Server key, which is the same set the Server holds anyway.
- New work:
  - Station: key generation, a key-record cache, multi-recipient sealing, notice and auto-approve evaluation;
  - Server: record signing and revocation, ingest of sealed copies;
  - Desktop and apps: approve/decline UI and the four checkboxes.
- Open for the ADR-011 directory work: distribution of the person-to-Station map, its size, and refresh.

## Owner amendments (2026-12-08 22:47Z)

**Q18** (owner, 2026-12-08 22:47Z): "Station-side approval engine and API now, UI later".

This sets the order of the approval work listed under Consequences: the Station engine and its API come first; the Desktop and app approval UI follows later.

Source: the owner's exact wording is not in the repository or in [issue #77](https://github.com/OceanMail/oceanmail-project/issues/77); the quote above is the issue's own statement of the answer. Related Station issues: [station #116](https://github.com/OceanMail/oceanmail-station/issues/116), [station #117](https://github.com/OceanMail/oceanmail-station/issues/117), [station #118](https://github.com/OceanMail/oceanmail-station/issues/118). This note does not change this ADR's status, and nothing in it is implemented.

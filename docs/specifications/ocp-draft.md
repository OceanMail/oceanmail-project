# OCP 0.1 / 0.2 — OceanMail Custody Protocol, wire format (prototype)

Status: DRAFT FOR PROTOTYPE (ADR-014). This is the **0.1 prototype**, not a finished version (owner, 2026-12-05). Versions are major.minor; 0.x versions are prototypes, and 1.0 is reserved for the first version the owner declares finished. This document will change while the prototype is measured. Nothing here is a production commitment.

OCP is the thin framing and custody layer that runs inside one Mercury ARQ session (ADR-014). Scope (ADR-025): OCP is Station-to-Station over any RF link, HF through Mercury today; the Server never speaks OCP, and gateway Stations reach the Server over standard, always-encrypted Internet protocols. Mercury delivers the bytes in order and without errors within a session; OCP adds only: who is talking and which version, what items are on offer, which bytes the receiver still wants, the items themselves, and a custody record per item.

Analogy: Mercury is the courier van that signs for every box. OCP is the packing list, the "send me these" note, and the receipt slip.

## 1. Rules carried from ADR-014 (these hold for every version)

1. No retransmission, fragmentation, windowing or per-message acknowledgement. In-session reliability is Mercury's.
2. Version negotiation in the hello: the session runs at the highest version both sides list.
3. Items are identified on the wire by a content fingerprint. The OMail logical identity (ADR-005) travels inside the item, sealed where Band 2 sealing applies. The item is opaque to OCP. The accepted target is a full OMail object, unpacked and delivered by a Station OMail object store; the lab staging item is mail-shaped and handed to local mail delivery (owner 2026-12-07, project #38; see `DECISIONS.md`). Neither changes the wire format.
4. Wants are byte ranges. 0.1 uses only "whole item" and "from offset to end"; later versions can ask for any ranges in the same message shape.
5. The hello carries the session's band (0–3) in the clear (owner 2026-12-06, ADR-014 Q3).
6. Band 2 sealing is a fixed deployment setting. The hello states it; a mismatch ends the session. No version or capability can change it, and there is no fallback to clear.
7. Custody means "the next hop holds a verified durable copy". OCP never claims delivery to a mailbox or a reader (ADR-005).

## 2. Encoding

- `varint`: unsigned LEB128 (7 bits per byte, low group first, high bit = more).
- `bytes(n)`: n raw bytes.
- `str`: varint length, then UTF-8 bytes.
- Every message: `type: u8`, `len: varint`, `body: bytes(len)`. A receiver skips a message type it does not know only if the negotiated version says it may; in 0.1 an unknown type is an error.

Fingerprint (`fp`): the first 16 bytes of SHA-256 over the item's bytes exactly as sent (after compression and, for Band 2 in a sealing deployment, after sealing).

## 3. Messages (0.1)

| Type | Name | Body |
|---|---|---|
| 0x01 | HELLO | `magic bytes(3)="OCP"`, `nver: u8`, `versions: (major u8, minor u8) × nver`, `ncap: varint`, `caps: varint × ncap`, `station: str`, `band: u8` (0–3), `sealing: u8` (0 = deployment does not seal Band 2, 1 = it does) |
| 0x02 | OFFER | `n: varint`, then per item: `fp: bytes(16)`, `size: varint`, `band: u8`, `flags: u8` (bit 0 = sealed) |
| 0x03 | WANT | `n: varint`, then per wanted item: `index: varint` (position in the OFFER), `nr: varint`, then `nr` × (`start: varint`, `length: varint`, where length 0 means "to the end") |
| 0x04 | ITEM | `index: varint`, `offset: varint`, then the item bytes `[offset, offset + rest)` as the rest of the body. An item may be split over several ITEM messages, in order. |
| 0x05 | END | empty: the sender has nothing more to send in this session |
| 0x06 | CUSTODY | `n: varint`, then per item: `index: varint`, `status: u8` (0 = stored and fingerprint verified, 1 = fingerprint mismatch, discarded, 2 = refused) |
| 0x07 | BYE | empty |
| 0x0F | ERROR | `code: u8`, `reason: str` (1 = no common version, 2 = sealing mismatch, 3 = band refused, 4 = malformed) |

Capabilities: none are defined in 0.1 (`ncap = 0`). Future difference discovery is planned as a later version or capability, never as a change to sealing.

## 4. Session (0.1)

One Mercury session, caller to responder. Each arrow is one radio turnaround.

```text
caller    → HELLO, OFFER
responder → HELLO, [CUSTODY for items it already holds], WANT
caller    → ITEM ... ITEM, END
responder → CUSTODY
caller    → BYE, then Mercury DISCONNECT
```

- Both sides compute the highest common version (compared as major, then minor) from the two HELLOs. If there is none, or the sealing flags differ, the side that sees it sends ERROR and closes.
- The responder lists in WANT only bytes it does not already hold durably. For a partial item it asks from the first byte it has not stored. For an item it already holds complete, it returns CUSTODY 0 straight away (this repairs a custody slip lost in a broken session) and does not ask for it.
- The responder writes item bytes to durable storage as they arrive, verifies the fingerprint when an item is complete, and only then reports CUSTODY 0. A partial item survives a broken session and is resumed from its stored length next time.
- The caller records custody per item as received. An item without CUSTODY 0 stays queued and is offered again next session.
- Guard timers only end a stuck session; they never cause a resend inside the session.
- Mail in the other direction (responder to caller) is not carried in 0.1. OCP 0.2 adds it (§7).

### 4.1 Receiver rules (0.1 and later)

Both implementations (Python prototype, Rust Station) follow these rules (project #43). A third implementation must too.

1. A HELLO band outside 0–3 is ERROR 4 (malformed), not ERROR 3.
2. HELLO checks run in this order: version (ERROR 1), sealing (ERROR 2), band (ERROR 3).
3. An OFFER entry whose band differs from the HELLO band, or that the responder does not accept, refuses the whole session with ERROR 3. It is not answered per item with CUSTODY 2.
4. The same fingerprint twice in one OFFER is wanted once, and every index that carries it gets the same custody record. Two entries with the same fingerprint but different size, band or flags: the later one gets CUSTODY 2 (Rust; not checked against the prototype).
5. A zero-length item is never wanted. It is settled in the receiver's first reply: CUSTODY 0 only if its fingerprint is that of the empty byte string (`e3b0c44298fc1c149afbf4c8996fb924`), stored durably like any item; otherwise CUSTODY 1.
6. Each of these is ERROR 4 and closes the session: an ITEM with no bytes; an ITEM for an index that was not wanted or is already complete; an ITEM at an offset other than the next expected byte, or running past the item size; trailing bytes after any OFFER, WANT, CUSTODY or PROGRESS body; a message type the negotiated version does not define.
7. A WANT range with start equal to the item size (an empty tail) is allowed. A WANT index outside the OFFER, the same index twice, a range past the item size, or overlapping ranges is ERROR 4 before any ITEM is sent.
8. In a sealing deployment an unsealed Band 2 entry gets CUSTODY 2 and is not wanted (ADR-009; Rust only, the Python prototype has no per-item sealing check). A sender in a sealing deployment never offers one.

## 5. Multi-hop

OCP has no routing and no per-hop wrapper. A relay that took custody becomes the caller toward its next hop (GRID/CONTROL chooses which); the item and its fingerprint are unchanged end to end. End-to-end delivery evidence is an ordinary OMail receipt object travelling back the same way (ADR-005), not an OCP message.

## 6. What the S0 prototype implements

Caller-to-responder transfer, version negotiation, whole-item and from-offset wants, durable partial storage and resume, custody records, and relays for the multi-hop chain. Python, over Mercury's TCP TNC interface, in `oceanmail-station` `lab/s0-sim/`. A production implementation would be Rust in the Station and must be measured again.

## 7. OCP 0.2 (two-way exchange, PROGRESS)

Status: prototype, Rust only (`oceanmail-station` `ocp/`, station PR #84). Negotiated in HELLO like any version: a peer that lists only 0.1 gets a 0.1 session. The Python S0 prototype stays at 0.1.

Owner decision (2026-12-08, project issue #42): every established connection exchanges a manifest and a request for selected mail in both directions; inbound manifests are always pulled during a connection; roles swap inside the same call, with no callback. Which items a Station offers to which peer (for example, a boat Station's outbound mail goes toward a gateway Station) is GRID/CONTROL routing, not OCP. Per ADR-025 the exchange is Station-to-Station only; the gateway hands mail to the Server over an encrypted standard Internet protocol, not OCP.

Analogy: in 0.1 the van delivers and drives off. In 0.2 the same van also loads the return boxes before it leaves, and the warehouse calls out "still unloading" now and then so the driver does not give up on a slow unload.

### 7.1 New message

| Type | Name | Body |
|---|---|---|
| 0x08 | PROGRESS | `n: varint`, then per item: `index: varint` (position in the OFFER being received), `have: varint` (bytes of that item now held durably) |

PROGRESS is defined only at 0.2 and later; at 0.1 it is an unknown type and an error. `have` must not exceed the item size. PROGRESS is a liveness and diagnostics signal: it refreshes the sender's guard and may be logged. It is **never** custody and never causes a resend.

All 0.1 messages keep their 0.1 encoding.

### 7.2 Session (0.2)

```text
caller    → HELLO, OFFER(c)
responder → HELLO, [CUSTODY(c) held], WANT(c), OFFER(r)
caller    → [CUSTODY(r) held], WANT(r), ITEM(c) ... ITEM(c), END     (responder may send PROGRESS)
responder → CUSTODY(c), ITEM(r) ... ITEM(r), END                    (caller may send PROGRESS)
caller    → CUSTODY(r), BYE, then Mercury DISCONNECT
```

- Same five radio turnarounds as 0.1; the return direction rides in turns the 0.1 session already had.
- The responder's OFFER(r) is always sent, possibly empty, so every call pulls the inbound manifest. The caller's WANT(r) is always sent, possibly empty. ITEM/END and the final CUSTODY are always sent, possibly empty, for both directions.
- OFFER(r) carries only items in the session band (the caller's HELLO band) that may travel under the deployment's sealing rule; other items wait for a call in their band. A caller refuses an OFFER(r) entry outside the session band with ERROR 3.
- Every CUSTODY and every WANT a side receives refers to its own OFFER (indices into the OFFER it sent); every CUSTODY and WANT a side sends refers to the peer's OFFER. There is no ambiguity about direction.
- Wanting is selective on both sides. An item the receiver does not want now (for example, not yet approved by the user, ADR-016) gets no WANT and no CUSTODY record and stays offered for a later call. Items already held complete still get CUSTODY 0 (repairing a lost custody slip, no bytes moved).
- All §4 rules hold in both directions: durable writes as bytes arrive, fingerprint check before CUSTODY 0, partial items resumed from their stored length, guards end a stuck session and never resend.

### 7.3 PROGRESS timing

A receiver sends PROGRESS for the item it is receiving when a progress interval has passed since it last sent anything. Prototype default: 300 s, one third of the 900 s guard, so a healthy slow transfer refreshes the sender's guard at least twice per guard period. On Mercury each PROGRESS costs a short reverse turn; measured cost is part of the 0.2 S0 runs.

### 7.4 Receiver-side streaming (not a wire change)

Implementations should write ITEM bytes to durable storage as they arrive rather than per whole ITEM message, so a link that drops mid-ITEM keeps every byte that arrived and the next WANT starts from there. The Rust implementation does this for 0.1 and 0.2 sessions.

### 7.5 Open for later versions

- Item metadata in the manifest (sender, subject, notice class) so a user can approve from the OFFER alone: today the OFFER carries only fingerprint, size, band and flags, and notices are their own OMail objects (ADR-016).
- Speculative resume (sending from a remembered offset without waiting for WANT) to save a turnaround after a drop: not done, needs measurement.

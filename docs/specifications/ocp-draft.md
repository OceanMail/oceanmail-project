# OCP 0.1 — OceanMail Custody Protocol, wire format (prototype)

Status: DRAFT FOR PROTOTYPE (ADR-014). This is the **0.1 prototype**, not a finished version (owner, 2026-12-05). Versions are major.minor; 0.x versions are prototypes, and 1.0 is reserved for the first version the owner declares finished. This document will change while the prototype is measured. Nothing here is a production commitment.

OCP is the thin framing and custody layer that runs inside one Mercury ARQ session (ADR-014). Mercury delivers the bytes in order and without errors within a session; OCP adds only: who is talking and which version, what items are on offer, which bytes the receiver still wants, the items themselves, and a custody record per item.

Analogy: Mercury is the courier van that signs for every box. OCP is the packing list, the "send me these" note, and the receipt slip.

## 1. Rules carried from ADR-014 (these hold for every version)

1. No retransmission, fragmentation, windowing or per-message acknowledgement. In-session reliability is Mercury's.
2. Version negotiation in the hello: the session runs at the highest version both sides list.
3. Items are identified on the wire by a content fingerprint. The OMail logical identity (ADR-005) travels inside the item, sealed where Band 2 sealing applies.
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
- Mail in the other direction (responder to caller) is out of scope for the prototype; the planned rule is that the responder may follow its CUSTODY with its own OFFER and the roles swap for the rest of the session.

## 5. Multi-hop

OCP has no routing and no per-hop wrapper. A relay that took custody becomes the caller toward its next hop (GRID/CONTROL chooses which); the item and its fingerprint are unchanged end to end. End-to-end delivery evidence is an ordinary OMail receipt object travelling back the same way (ADR-005), not an OCP message.

## 6. What the S0 prototype implements

Caller-to-responder transfer, version negotiation, whole-item and from-offset wants, durable partial storage and resume, custody records, and relays for the multi-hop chain. Python, over Mercury's TCP TNC interface, in `oceanmail-station` `lab/s0-sim/`. A production implementation would be Rust in the Station and must be measured again.

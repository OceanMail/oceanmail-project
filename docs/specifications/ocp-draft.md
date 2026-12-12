# OCP 0.1 / 0.2 / 0.3 — OceanMail Custody Protocol, wire format (prototype)

Status: DRAFT FOR PROTOTYPE (ADR-014). OCP is a **prototype**: versions are major.minor, 0.x versions are prototypes, and 1.0 is reserved for the first version the owner declares finished (ADR-014, ADR-020). This document will change while the prototype is measured. Nothing here is a production commitment.

How to read this document: a statement about what the Station does **today** cites `oceanmail-station` `main` at commit `039c74c` (file:line links, listed at the end). Text marked **Future** is decided or planned but not built; text marked **Open** is not decided.

OCP is the thin framing and custody layer that runs inside one link session. Scope (ADR-025): OCP is **Station-to-Station over any RF link**, HF through Mercury's ARQ today; the Server never speaks OCP, and gateway Stations reach the Server over standard, always-encrypted Internet protocols. The link delivers the bytes in order and without errors within a session; OCP adds only: who is talking and which version, what items are on offer, which bytes the receiver still wants, the items themselves, and a custody record per item.

Analogy: Mercury is the courier van that signs for every box. OCP is the packing list, the "send me these" note, and the receipt slip.

## 0. Versions

Per ADR-014 (versioning) and ADR-020 (decision 4: OCP stays a 0.x prototype until the owner declares 1.0):

| Version | Status | What it adds | Implementations on station `main` |
|---|---|---|---|
| 0.1 | Prototype | One-way caller-to-responder exchange (§3, §4) | Rust ([wire.rs:281-293][wire-versions]); Python S0 prototype, 0.1 only ([ocp.py:36][py-versions]) |
| 0.2 | Prototype | Two-way exchange in one session, PROGRESS (§7) | Rust only ([wire.rs:281-293][wire-versions]) |
| 0.3 | Prototype, **normative layout below; not on station `main` yet** | Peer Station authentication: KK handshake in the HELLOs, a tag after every later message (§9, ADR-026) | Rust, station PR for #310 (not merged) |
| 1.0 | Reserved | First version the owner declares finished | None |

- A session runs at the highest version both HELLOs list; a 0.2 side meeting a 0.1-only peer runs a 0.1 session ([wire.rs:290-293][wire-versions], [session.rs:457-469][sess-hello]).
- The Rust crate's package version (`oceanmail-ocp` `0.1.0`, [ocp/Cargo.toml:1-6][cargo-ocp]) is a build version, not the protocol version.
- Implementation home (ADR-020): the workspace crate `ocp/` in the Station repository, a default workspace member ([Cargo.toml:8-10][cargo-ws]), re-exported as `oceanmail_station::ocp` ([src/lib.rs:33][reexport]). Per ADR-025 the Server does not depend on it.

## 1. Rules carried from ADR-014 (these hold for every version)

1. No retransmission, fragmentation, windowing or per-message acknowledgement. In-session reliability is the link's (Mercury ARQ today) ([session.rs:33-34][sess-bearer]).
2. Version negotiation in the hello: the session runs at the highest version both sides list ([wire.rs:290-293][wire-versions]).
3. Items are identified on the wire by a content fingerprint ([wire.rs:43-49][wire-fp]). The OMail logical identity (ADR-005) travels inside the item, sealed where Band 2 sealing applies. The item is opaque to OCP. The accepted target is a full OMail object, unpacked and delivered by a Station OMail object store (**Future**); today the Station mail path carries a mail-shaped item (`OCEANMAIL-MAIL 1` header plus the RFC 5322 message) and hands it to local Postfix ([oceanmail-ocp.rs:41-61][bin-mailpath]) (owner 2026-12-07, project #38; see `DECISIONS.md`). Neither changes the wire format.
4. Wants are byte ranges. The Rust receiver asks only "from offset to end" (whole item = from 0) ([session.rs:558-575][sess-plan]); later versions can ask for any ranges in the same message shape.
5. The hello carries the session's band (0–3) in the clear (owner 2026-12-06, ADR-014 Q3) ([wire.rs:304-360][wire-hello]).
6. Band 2 sealing is a fixed deployment setting. The hello states it; a mismatch ends the session ([session.rs:457-469][sess-hello]). No version or capability can change it, and there is no fallback to clear. Producing sealed Band 2 items is **Future** (see §8).
7. Custody means "the next hop holds a verified durable copy". OCP never claims delivery to a mailbox or a reader (ADR-005) ([lib.rs:20-21][lib-head], [oceanmail-ocp.rs:59-61][bin-mailpath]).

## 2. Encoding

- `varint`: unsigned LEB128 (7 bits per byte, low group first, high bit = more) ([wire.rs:96-107][wire-varint]).
- `bytes(n)`: n raw bytes.
- `str`: varint length, then UTF-8 bytes.
- Every message: `type: u8`, `len: varint`, `body: bytes(len)` ([wire.rs:196-202][wire-frame]). A receiver skips a message type it does not know only if the negotiated version says it may; in 0.1 and 0.2 an unknown type is an error.
- Local resource limits, not wire rules: the Rust implementation accepts message bodies up to 1 MiB and sends item data in ITEM messages of at most 8 KiB, as the prototype does ([wire.rs:31-39][wire-limits]).

Fingerprint (`fp`): the first 16 bytes of SHA-256 over the item's bytes exactly as sent (after compression and, for Band 2 in a sealing deployment, after sealing) ([wire.rs:43-49][wire-fp]).

## 3. Messages (0.1)

Type codes and ERROR codes: [wire.rs:13-29][wire-types].

| Type | Name | Body |
|---|---|---|
| 0x01 | HELLO | `magic bytes(3)="OCP"`, `nver: u8`, `versions: (major u8, minor u8) × nver`, `ncap: varint`, `caps: varint × ncap`, `station: str`, `band: u8` (0–3), `sealing: u8` (0 = deployment does not seal Band 2, 1 = it does) |
| 0x02 | OFFER | `n: varint`, then per item: `fp: bytes(16)`, `size: varint`, `band: u8`, `flags: u8` (bit 0 = sealed) |
| 0x03 | WANT | `n: varint`, then per wanted item: `index: varint` (position in the OFFER), `nr: varint`, then `nr` × (`start: varint`, `length: varint`, where length 0 means "to the end") |
| 0x04 | ITEM | `index: varint`, `offset: varint`, then the item bytes `[offset, offset + rest)` as the rest of the body. An item may be split over several ITEM messages, in order. |
| 0x05 | END | empty: the sender has nothing more to send in this session |
| 0x06 | CUSTODY | `n: varint`, then per item: `index: varint`, `status: u8` (0 = stored and fingerprint verified, 1 = fingerprint mismatch, discarded, 2 = refused) |
| 0x07 | BYE | empty |
| 0x0F | ERROR | `code: u8`, `reason: str` (1 = no common version, 2 = sealing mismatch, 3 = band refused, 4 = malformed; 0.3 adds 5 = authentication failed, 6 = unknown peer key, §9.4) |

HELLO layout: [wire.rs:304-360][wire-hello]. A HELLO decoder ignores bytes after `sealing`, so a later version may extend the HELLO ([wire.rs:323-324][wire-hello-trailing]); every other message with trailing bytes is malformed ([wire.rs:187-193][wire-trailing]).

Capabilities: none are defined in 0.1 or 0.2 (`ncap = 0`). Future difference discovery is planned as a later version or capability, never as a change to sealing.

## 4. Session (0.1)

One link session, caller to responder. Each arrow is one radio turnaround ([session.rs:3-12][sess-0.1]).

```text
caller    → HELLO, OFFER
responder → HELLO, [CUSTODY for items it already holds], WANT
caller    → ITEM ... ITEM, END
responder → CUSTODY
caller    → BYE, then Mercury DISCONNECT
```

- Both sides compute the highest common version (compared as major, then minor) from the two HELLOs. If there is none, or the sealing flags differ, the side that sees it sends ERROR and closes ([session.rs:457-469][sess-hello]).
- The responder lists in WANT only bytes it does not already hold durably. For a partial item it asks from the first byte it has not stored. For an item it already holds complete, it returns CUSTODY 0 straight away (this repairs a custody slip lost in a broken session) and does not ask for it ([session.rs:558-575][sess-plan]).
- The responder writes item bytes to durable storage as they arrive (each write fsynced), verifies the fingerprint when an item is complete, renames it into place and fsyncs the directory, and only then reports CUSTODY 0. A partial item survives a broken session and is resumed from its stored length next time ([store.rs:5-10][store-durable], [store.rs:147-165][store-write], [store.rs:168-207][store-finish]).
- The caller records custody per item as received. An item without CUSTODY 0 stays queued and is offered again next session ([oceanmail-ocp.rs:11-13][bin-send-custody]).
- Guard timers only end a stuck session; they never cause a resend inside the session. Default guard: 900 s ([session.rs:61-62][sess-guard]).
- Mail in the other direction (responder to caller) is not carried in 0.1. OCP 0.2 adds it (§7).

### 4.1 Receiver rules (0.1 and later)

Both implementations (Python prototype, Rust Station) follow these rules (project #43). A third implementation must too. Citations are to the Rust implementation.

1. A HELLO band outside 0–3 is ERROR 4 (malformed), not ERROR 3 ([wire.rs:345-347][wire-hello-band]).
2. HELLO checks run in this order: version (ERROR 1), sealing (ERROR 2) ([session.rs:457-469][sess-hello]), band (ERROR 3) ([session.rs:1002-1003][sess-band-hello]).
3. An OFFER entry whose band differs from the HELLO band, or that the responder does not accept, refuses the whole session with ERROR 3. It is not answered per item with CUSTODY 2 ([session.rs:1016-1022][sess-band-offer]).
4. The same fingerprint twice in one OFFER is wanted once, and every index that carries it gets the same custody record. Two entries with the same fingerprint but different size, band or flags: the later one gets CUSTODY 2 ([session.rs:532-539][sess-dup]; Rust; not checked against the prototype).
5. A zero-length item is never wanted. It is settled in the receiver's first reply: CUSTODY 0 only if its fingerprint is that of the empty byte string (`e3b0c44298fc1c149afbf4c8996fb924`), stored durably like any item; otherwise CUSTODY 1 ([session.rs:547-556][sess-empty]).
6. Each of these is ERROR 4 and closes the session: an ITEM with no bytes ([session.rs:645-647][sess-item-empty]); an ITEM for an index that was not wanted or is already complete; an ITEM at an offset other than the next expected byte, or running past the item size; trailing bytes after any OFFER, WANT, CUSTODY or PROGRESS body ([wire.rs:187-193][wire-trailing]); a message type the negotiated version does not define.
7. A WANT range with start equal to the item size (an empty tail) is allowed. A WANT index outside the OFFER, the same index twice, a range past the item size, or overlapping ranges is ERROR 4 before any ITEM is sent ([session.rs:700-730][sess-want-check]).
8. In a sealing deployment an unsealed Band 2 entry gets CUSTODY 2 and is not wanted (ADR-009; [session.rs:541-545][sess-unsealed]; Rust only, the Python prototype has no per-item sealing check). A sender in a sealing deployment never offers one ([session.rs:1224-1236][sess-caller-band]).
9. An item larger than the receiver's configured store limit gets CUSTODY 2 and is not wanted ([session.rs:558-575][sess-plan]). Rust only; no limit is set by default.

## 5. Multi-hop

OCP has no routing and no per-hop wrapper. A relay that took custody becomes the caller toward its next hop (GRID/CONTROL chooses which); the item and its fingerprint are unchanged end to end. A relay that hands an item on keeps its own copy: handing on is never deletion ([oceanmail-ocp.rs:298-301][bin-relay]).

- **Future (owner 2026-12-08):** a relay deletes its copy 7 days after onward custody, and an undeliverable item expires after 30 days with a failure notice to the sender's Station. Not built: station `main` has no retention or expiry step in the OCP path. The ADR record of this answer is pending in project PR #87.
- **Future:** end-to-end delivery evidence is an ordinary OMail receipt object travelling back the same way (ADR-005), not an OCP message. Receipt objects are not built; today the Station logs only custody and the hand-off to Postfix ([oceanmail-ocp.rs:59-61][bin-mailpath]).

## 6. What runs today

- **S0 prototype (Python, 0.1 only):** caller-to-responder transfer, version negotiation, whole-item and from-offset wants, durable partial storage and resume, custody records, and relays for the multi-hop chain, over Mercury's TCP TNC interface, in `oceanmail-station` `lab/s0-sim/` ([ocp.py:36][py-versions]). Simulator results only.
- **Station mail path (Rust, 0.2):** the packaged `oceanmail-ocp.service` runs `oceanmail-ocp station`, the Station's one TNC client ([oceanmail-ocp.service:21][unit]). Postfix queues outbound mail as OCP items per peer; the service answers calls from known peers and calls a peer when it has queued mail or a pull is due; every session is a 0.2 two-way exchange; pulled items are handed to Postfix with sendmail ([oceanmail-ocp.rs:41-61][bin-mailpath]).
- **One band per Station:** the Station runs every session in one configured band (default 1), used for both the responder and the caller side ([oceanmail-ocp.rs:1081-1088][bin-station-band]), and queued items all carry that band ([oceanmail-ocp.rs:463-464][bin-queue]). Owner 2026-12-08: per-item band and band-window scheduling are deferred (**Future**).
- **In-daemon responder:** a lab switch, off by default; mail does not go through it ([lib.rs:30-39][lib-off]).
- Evidence level: integration and simulator. On-air claims need S1/S2 measurements (ADR-014).

## 7. OCP 0.2 (two-way exchange, PROGRESS)

Status: prototype, Rust only ([wire.rs:281-293][wire-versions]). Negotiated in HELLO like any version: a peer that lists only 0.1 gets a 0.1 session. The Python S0 prototype stays at 0.1 ([ocp.py:36][py-versions]).

Owner decision (2026-12-08, project issue #42): every established connection exchanges a manifest and a request for selected mail in both directions; inbound manifests are always pulled during a connection; roles swap inside the same call, with no callback. Which items a Station offers to which peer (for example, a boat Station's outbound mail goes toward a gateway Station) is GRID/CONTROL routing, not OCP. Per ADR-025 the exchange is Station-to-Station only; the gateway hands mail to the Server over an encrypted standard Internet protocol, not OCP.

Analogy: in 0.1 the van delivers and drives off. In 0.2 the same van also loads the return boxes before it leaves, and the warehouse calls out "still unloading" now and then so the driver does not give up on a slow unload.

### 7.1 New message

| Type | Name | Body |
|---|---|---|
| 0x08 | PROGRESS | `n: varint`, then per item: `index: varint` (position in the OFFER being received), `have: varint` (bytes of that item now held durably) |

PROGRESS is defined only at 0.2 and later; at 0.1 it is an unknown type and an error. `have` must not exceed the item size (ERROR 4 otherwise, [session.rs:825-838][sess-progress-rx]). PROGRESS is a liveness and diagnostics signal: it refreshes the sender's guard and may be logged. It is **never** custody and never causes a resend.

All 0.1 messages keep their 0.1 encoding.

### 7.2 Session (0.2)

[session.rs:14-26][sess-0.2]:

```text
caller    → HELLO, OFFER(c)
responder → HELLO, [CUSTODY(c) held], WANT(c), OFFER(r)
caller    → [CUSTODY(r) held], WANT(r), ITEM(c) ... ITEM(c), END     (responder may send PROGRESS)
responder → CUSTODY(c), ITEM(r) ... ITEM(r), END                    (caller may send PROGRESS)
caller    → CUSTODY(r), BYE, then Mercury DISCONNECT
```

- Same five radio turnarounds as 0.1; the return direction rides in turns the 0.1 session already had.
- The responder's OFFER(r) is always sent, possibly empty, so every call pulls the inbound manifest ([session.rs:1051-1064][sess-offer-r]). The caller's WANT(r) is always sent, possibly empty. ITEM/END and the final CUSTODY are always sent, possibly empty, for both directions ([session.rs:1104-1113][sess-custody-always]).
- OFFER(r) carries only items in the session band (the caller's HELLO band) that may travel under the deployment's sealing rule; other items wait for a call in their band ([session.rs:1051-1064][sess-offer-r]). A caller refuses an OFFER(r) entry outside the session band with ERROR 3 ([session.rs:1374-1386][sess-caller-offer-r]).
- Every CUSTODY and every WANT a side receives refers to its own OFFER (indices into the OFFER it sent); every CUSTODY and WANT a side sends refers to the peer's OFFER. There is no ambiguity about direction.
- Wanting is selective on both sides: the receiver chooses per item, and an item it does not want now gets no WANT and no CUSTODY record and stays offered for a later call ([session.rs:477-488][sess-select]). Items already held complete still get CUSTODY 0 (repairing a lost custody slip, no bytes moved). Today the Station mail path wants every offered item ([oceanmail-ocp.rs:575][bin-inbox-recv], [oceanmail-ocp.rs:1292][bin-inbox-station]).
- **Future (owner 2026-12-08, station #118; ADR-016):** approve before transit. A recipient's Station wants an item only after it is approved. The auto-approve rules and per-item approval states exist on station `main` ([delivery_approval.rs:1-21][approval]) but are not yet connected to OCP's want selection.
- All §4 rules hold in both directions: durable writes as bytes arrive, fingerprint check before CUSTODY 0, partial items resumed from their stored length, guards end a stuck session and never resend.

### 7.3 PROGRESS timing

A receiver sends PROGRESS for the item it is receiving when a progress interval has passed since it last sent anything ([session.rs:666-670][sess-progress-tx]). Prototype default: 300 s, one third of the 900 s guard, so a healthy slow transfer refreshes the sender's guard at least twice per guard period ([session.rs:472-475][sess-progress-every], [session.rs:61-62][sess-guard]). On Mercury each PROGRESS costs a short reverse turn; measured cost is part of the 0.2 S0 runs.

### 7.4 Receiver-side streaming (not a wire change)

Implementations should write ITEM bytes to durable storage as they arrive rather than per whole ITEM message, so a link that drops mid-ITEM keeps every byte that arrived and the next WANT starts from there. The Rust implementation does this for 0.1 and 0.2 sessions ([session.rs:28-31][sess-stream-doc], [session.rs:648-664][sess-item-stream]).

### 7.5 Open for later versions

- Item metadata in the manifest (sender, subject, notice class) so a user can approve from the OFFER alone: today the OFFER carries only fingerprint, size, band and flags, and notices are their own OMail objects (ADR-016).
- Speculative resume (sending from a remembered offset without waiting for WANT) to save a turnaround after a drop: not done, needs measurement.

## 8. Not built yet

| Part | State | Where it stands on station `main` |
|---|---|---|
| Band 2 sealing | **Future**, pending owner discussion | The sealing flag is negotiated and enforced ([session.rs:457-469][sess-hello], [session.rs:541-545][sess-unsealed]), but the mail path queues every item unsealed ([oceanmail-ocp.rs:494-500][bin-queue-unsealed]) and nothing produces sealed items. |
| Destination receipts | **Future** (ADR-005) | Not built; custody and the Postfix hand-off are the only records ([oceanmail-ocp.rs:59-61][bin-mailpath]). |
| Per-item band, band windows | **Future**, deferred by the owner 2026-12-08 | One band per Station ([oceanmail-ocp.rs:1081-1088][bin-station-band]). |
| Relay retention 7 d, expiry 30 d | **Future**, decided by the owner 2026-12-08 | Relays keep items; no deletion or expiry step ([oceanmail-ocp.rs:298-301][bin-relay]). |
| Approve before transit | **Future**, station #118 | Selection hook exists; mail path wants everything (§7.2). |
| Station OMail object store | **Future** (project #38) | Mail-shaped items handed to Postfix (§1 rule 3). |
| OCP on RF bearers other than HF | **Future** (ADR-025) | Mercury TNC only. |

## 9. OCP 0.3 (peer authentication)

Status: prototype. Design: ADR-026 (accepted, owner Q23 option B). This section is the normative byte layout (Primary's ruling (a) on squad-ops #24, comment 7608195815): station code and tests follow it. It is not on station `main` yet; the first implementation is the station PR for issue #310.

0.3 is 0.2 plus peer authentication. No message type is added and every 0.2 body keeps its encoding. Two things change on the wire: the HELLO gains three fields, and after the HELLOs every message except ERROR is followed by a 16-byte tag. Messages stay readable on air (ADR-009): nothing is encrypted.

Analogy: today a boat answering the radio says its name. In 0.3 it answers with a code only the real boat can produce, and every later sentence carries a short checksum only the two boats can compute.

### 9.1 Who lists 0.3

- A side lists 0.3 in its HELLO only when it can authenticate: `peer_auth` is `prefer` or `require` (ADR-026 §4) and it holds link keys. A caller also needs a valid link key for the Station it calls, because KK needs it before the first message.
- A HELLO that lists 0.3 carries the §9.2 fields. If both HELLOs list 0.3 and one has no §9.2 fields, the side that sees it sends ERROR 5 and closes.
- A side that cannot authenticate lists at most 0.2; a 0.3 side meeting it runs a 0.2 session, marked unauthenticated, under `prefer`. Under `require` that is ERROR 1 (ADR-026 §4: only `require` prevents a downgrade).

### 9.2 HELLO (0.3)

The 0.1 HELLO fields (§3), then, in this order and with nothing after them:

| Field | Encoding | Meaning |
|---|---|---|
| `key_id` | `str` | The sender's link-key id (ADR-026 §1). Lab keys: `lab-` and 16 hex digits. |
| `e` | `bytes(32)` | A fresh X25519 ephemeral public key for this session only. |
| `tag` | `bytes(16)` | The sender's handshake payload tag (§9.3). |

A 0.1 or 0.2 reader ignores these bytes (§3: a HELLO decoder ignores bytes after `sealing`). When the session runs at 0.3, bytes after `sealing` that are not exactly these three fields are malformed (ERROR 4).

"The HELLO without `e`" below means the HELLO **body** up to and including `key_id`: the body without its last 48 bytes.

### 9.3 Handshake

`Noise_KK_25519_ChaChaPoly_SHA256` (Noise revision 34) with the two ADR-026 §2 extensions. Both static keys are the link keys from the key directory (lab: the Station-local lab key directory, ADR-026 §7). Both payloads are empty, so each payload tag is exactly the 16-byte ChaCha20-Poly1305 tag of `EncryptAndHash("")`.

```text
prologue = caller HELLO without e
-> s                          (pre-message: caller link key, looked up by the responder by station and key_id)
<- s                          (pre-message: responder link key, looked up by the caller for the Station it calls)
-> e, es, ss, MixHash(OFFER), payload tag      caller: HELLO carries e and tag; OFFER follows untagged
<- MixHash(responder HELLO without e), e, ee, se, payload tag      responder: HELLO carries e and tag
Split() -> c1 tags caller-to-responder messages, c2 responder-to-caller
```

- `MixHash(OFFER)` covers the caller's whole OFFER message as framed: `type`, `len` and body.
- The caller's HELLO and OFFER and the responder's HELLO are the only messages without a trailing tag. The OFFER is covered by the message-1 payload tag instead.
- The responder answers the caller's HELLO only after message 1 verifies. A responder that knows which Station the call is from (the Station: the caller's callsign, which picks the outbox and records it serves) gives ERROR 6 to a HELLO that names another Station, so authentication is bound to the peer it serves. The caller accepts the responder only if its HELLO names the Station it called with the `key_id` it looked up, and message 2 verifies.
- The OFFER is **not authenticated** when message 1 verifies: message 1 can be replayed (Noise §7.7). The responder treats it as authenticated only when the caller's first tagged message (§9.5) verifies, and records `authenticated` only then (ADR-026 §2). Until then it makes no durable change for the OFFER, and keeps no custody record of its first reply: a session that ends first leaves none. Its first reply may still carry CUSTODY for items it already holds complete, where answering needs no write, and refusals. An item it could settle only by writing is not wanted and gets its record in the responder's final CUSTODY, not in its first reply. That covers every byte held but not yet verified, a zero-length item (§4.1 rule 5), and a held item whose band and flags are not yet recorded.
- A low-order public key (an all-zero Diffie-Hellman result) fails the handshake.

### 9.4 Tags and errors

After the HELLOs, every message except ERROR is followed by `tag: bytes(16)`, outside `len`:

```text
type: u8, len: varint, body: bytes(len), tag: bytes(16)
tag = ChaCha20-Poly1305(key = this direction's Split() key, nonce = this direction's counter, ad = type || len || body exactly as sent, plaintext = empty)
```

- The nonce is the Noise nonce: 4 zero bytes, then the 64-bit counter little-endian. Each direction's counter starts at 0 with its first tagged message and goes up by one per tagged message. A failed check does not advance it.
- The tag covers the frame bytes as sent, including the length varint as written.
- ERROR carries no tag: a side may need to send ERROR before it has `Split()` keys, and an ERROR only ends a session, which jamming can do too. A receiver never records custody from an ERROR.
- A message whose tag does not verify ends the session with ERROR 5. That covers wrong keys, altered, injected, replayed, reordered and reflected messages. Nothing is retried within that session (ADR-026 §3); items without CUSTODY 0 stay queued.
- New ERROR codes:

| Code | Meaning |
|---|---|
| 5 | Authentication failed: a HELLO that lists 0.3 without the §9.2 fields, a handshake or message tag that does not verify, or a low-order key |
| 6 | Unknown peer key: no link key for the peer's station and `key_id`, or the key has expired (ADR-026 §5). The item stays queued. |

### 9.5 Session (0.3)

The 0.2 session (§7.2), with the HELLO fields and tags:

```text
caller    → HELLO(key_id, e, tag1), OFFER(c)                              no tags
responder → HELLO(key_id, e, tag2), [CUSTODY(c) held]+t, WANT(c)+t, OFFER(r)+t
caller    → [CUSTODY(r) held]+t, WANT(r)+t, ITEM(c)+t ..., END+t        ← PROGRESS(c)+t
responder → CUSTODY(c)+t, ITEM(r)+t ..., END+t                          ← PROGRESS(r)+t
caller    → CUSTODY(r)+t, BYE+t
```

- The caller's first tagged message (CUSTODY(r) or WANT(r)) is the one that authenticates the OFFER (§9.3). It always comes before any ITEM(c).
- A receiver checks an ITEM's tag before any of its bytes reach durable storage, so in 0.3 an ITEM is read whole rather than streamed byte by byte (§7.4 still applies across ITEM messages).
- Same five radio turnarounds as 0.2. Byte cost: 48 bytes plus `key_id` per HELLO, 16 bytes per later message (ADR-026, "Byte cost on HF"); the S0 run (station #312) measures it.
- Custody records name the peer as `authenticated(<key_id>)` or `unauthenticated` (ADR-026 §6).

### 9.6 Not in 0.3

- Broadcast authentication (ADR-026 "Consequences").
- The Server-signed key directory (ADR-016, server #21): lab keys stand in for it with no wire change (ADR-026 §7).

### 9.7 Test vectors

Four whole 0.3 sessions with fixed keys, so another implementation can check its handshake (§9.3) and tags (§9.4) byte for byte. They are **Future** until station issue #338 merges; the files will then be `ocp/tests/vectors/ocp-0.3-*.hex` in `oceanmail-station`, and the station test that writes them also checks that the Rust caller and responder reproduce them.

Keys and items, the same in every case:

| Value | How it is made |
|---|---|
| N0 (caller) link key secret | SHA-256 of the ASCII text `ocp-0.3 vector N0 static`; public `500bee38024898d6daecd0d03493392d740f83570005dc5e1126130a42efec41`, `key_id` `lab-e205a2686c1b4bbb` |
| N1 (responder) link key secret | SHA-256 of `ocp-0.3 vector N1 static`; public `c0119d633eb9107f23ffc6a53c22302b8310d7d72ba1634b2b8d65b22c7ca419`, `key_id` `lab-6613614e037d0618` |
| Caller ephemeral secret | SHA-256 of `ocp-0.3 vector N0 ephemeral` |
| Responder ephemeral secret | SHA-256 of `ocp-0.3 vector N1 ephemeral` (`replayed-msg1`: of `ocp-0.3 vector N1 ephemeral 2`) |
| Caller items | three band-1 items of 600, 0 and 40 bytes; byte `i` of the item with seed `s` is `(31 * i + s) mod 256`, seeds 1, 2, 3 |
| Responder return item | 100 bytes, same rule, seed 4 |

X25519 clamps each secret as RFC 7748 says. Both Stations speak versions 0.1, 0.2 and 0.3 and band 1, without sealing.

File format: plain text. `#` lines are comments; `case`, `*_station`, `*_secret` and `expect` lines give the case, the keys (hex) and the expected outcome; each `C> ` or `R> ` line is one message the caller or responder sent, in hex, as framed on the link (type, len, body, and the §9.4 tag where there is one).

| Case | Caller stream | Expected |
|---|---|---|
| `clean` | as recorded | Both sides end complete and authenticated; the responder gives 3 custody records, the caller 1. Each side's output, given the other side's messages as input, equals its own lines. |
| `bad-tag` | `clean`, with the last bit of the first tagged message's tag flipped | The responder sends its HELLO, WANT and OFFER as in `clean`, then ERROR 5; unauthenticated; no custody record. |
| `reordered` | `clean`, with the first two tagged messages (WANT(r), then the first ITEM(c)) swapped | As `bad-tag`: the ITEM arrives with counter 1 where 0 is due. |
| `replayed-msg1` | `clean`, unchanged, to a responder with a new ephemeral | Message 1 verifies (Noise §7.7: no replay protection), the responder answers with a new HELLO, and the caller's first tagged message fails: ERROR 5, the OFFER is never authenticated, and no custody record is given (§9.3). |

The ERROR 5 text in the files is the Rust Station's; an implementation matches on the code, not the text.

The `clean` transcript, in the order the messages crossed the link:

```text
C> 01554f43500300010002000300024e300100146c61622d6532303561323638366331623462626283f055c8dbf4b908bc35e88339a99bbfd1871975ce02778807bf193a4128e02f7b4f132d0a30ef345f0acf6c4983195d
C> 023b03a1b7a2d10406a79f5e1b678b1c1a74e1d8040100e3b0c44298fc1c149afbf4c8996fb924000100aaf54d800b84ac85c3a7277b3f8c92b6280100
R> 01554f43500300010002000300024e310100146c61622d36363133363134653033376430363138e9d96804b885f402dbf690aa3998de1f9a88c7c84f92f9dc389f5465bbdb4c124e1b134bab58a0e9884f9b9c46be7b20
R> 0309020001000002010000714439aa6cd8472eabe9a524d3304c5a
R> 02140182711f82eb3eabbd8e599ba96c26154a64010029d1e521f0c8f38b15e76e4e7cb8fa4d
C> 030501000100006385167981bea562be98f0d9fc490b67
C> 04da04000001203f5e7d9cbbdaf91837567594b3d2f1102f4e6d8cabcae90827466584a3c2e1001f3e5d7c9bbad9f81736557493b2d1f00f2e4d6c8baac9e80726456483a2c1e0ff1e3d5c7b9ab9d8f71635547392b1d0ef0e2d4c6b8aa9c8e70625446382a1c0dffe1d3c5b7a99b8d7f61534537291b0cfee0d2c4b6a89a8c7e60524436281a0bfdefd1c3b5a7998b7d6f51433527190afceed0c2b4a6988a7c6e504234261809fbeddfc1b3a597897b6d5f4133251708faecdec0b2a496887a6c5e4032241607f9ebddcfb1a39587796b5d4f31231506f8eadcceb0a29486786a5c4e30221405f7e9dbcdbfa1938577695b4d3f211304f6e8daccbea0928476685a4c3e201203f5e7d9cbbdaf91837567594b3d2f1102f4e6d8cabcae90827466584a3c2e1001f3e5d7c9bbad9f81736557493b2d1f00f2e4d6c8baac9e80726456483a2c1e0ff1e3d5c7b9ab9d8f71635547392b1d0ef0e2d4c6b8aa9c8e70625446382a1c0dffe1d3c5b7a99b8d7f61534537291b0cfee0d2c4b6a89a8c7e60524436281a0bfdefd1c3b5a7998b7d6f51433527190afceed0c2b4a6988a7c6e504234261809fbeddfc1b3a597897b6d5f4133251708faecdec0b2a496887a6c5e4032241607f9ebddcfb1a39587796b5d4f31231506f8eadcceb0a29486786a5c4e30221405f7e9dbcdbfa1938577695b4d3f211304f6e8daccbea0928476685a4c3e201203f5e7d9cbbdaf91837567594b3d2f1102f4e6d8cabcae90827466584a3c2e1001f3e5d7c9bbad9f81736557493b2d1f00f2e4d6c8baac9e80726456483a2c1e0ff1e3d5c7b9ab9d8f71635547392b1d0ef0e2d4c6b8a97c0540ae316b02d5f1bac7cc4a9746e
C> 042a0200032241607f9ebddcfb1a39587796b5d4f31231506f8eadcceb0a29486786a5c4e30221405f7e9dbc199e7a8c6c29e9dffb41782c45153098
C> 05009fdf43d98d8c20db4cd933a575ba17d0
R> 0607030100000002006f57c13740228e1889a5a5ac916a0d9e
R> 0466000004234261809fbeddfc1b3a597897b6d5f4133251708faecdec0b2a496887a6c5e4032241607f9ebddcfb1a39587796b5d4f31231506f8eadcceb0a29486786a5c4e30221405f7e9dbcdbfa1938577695b4d3f211304f6e8daccbea0928476685a4c3e2014124635293a03426ef4e6281ad5bdcd5
R> 0500e2437b135d132b5d1956ebc01fab3644
C> 0603010000b2b9f2913f68df516df7fcb9a50d6df8
C> 070028140cebe62225ce64feb9f9f62fde1b
```

## Station references (`oceanmail-station` `main` @ `039c74c`)

[wire-types]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/wire.rs#L13-L29
[wire-limits]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/wire.rs#L31-L39
[wire-fp]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/wire.rs#L43-L49
[wire-varint]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/wire.rs#L96-L107
[wire-trailing]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/wire.rs#L187-L193
[wire-frame]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/wire.rs#L196-L202
[wire-versions]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/wire.rs#L281-L293
[wire-hello]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/wire.rs#L304-L360
[sess-0.1]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L3-L12
[sess-0.2]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L14-L26
[sess-stream-doc]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L28-L31
[sess-bearer]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L33-L34
[sess-guard]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L61-L65
[sess-hello]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L457-L469
[sess-progress-every]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L472-L475
[sess-select]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L477-L488
[sess-dup]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L532-L539
[sess-unsealed]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L541-L545
[sess-empty]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L547-L556
[sess-plan]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L558-L575
[sess-item-empty]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L645-L647
[sess-item-stream]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L648-L664
[sess-progress-tx]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L666-L670
[sess-want-check]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L700-L730
[sess-progress-rx]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L825-L838
[sess-band-hello]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L1002-L1003
[sess-band-offer]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L1016-L1022
[sess-offer-r]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L1051-L1064
[sess-custody-always]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L1104-L1113
[sess-caller-band]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L1224-L1236
[sess-caller-offer-r]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/session.rs#L1374-L1386
[store-durable]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/store.rs#L5-L10
[store-write]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/store.rs#L147-L165
[store-finish]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/store.rs#L168-L207
[lib-head]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/lib.rs#L1-L21
[lib-off]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/lib.rs#L30-L39
[bin-mailpath]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/src/bin/oceanmail-ocp.rs#L41-L61
[bin-relay]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/src/bin/oceanmail-ocp.rs#L298-L301
[bin-queue]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/src/bin/oceanmail-ocp.rs#L463-L464
[bin-queue-unsealed]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/src/bin/oceanmail-ocp.rs#L494-L500
[bin-inbox-recv]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/src/bin/oceanmail-ocp.rs#L575
[bin-station-band]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/src/bin/oceanmail-ocp.rs#L1081-L1088
[bin-inbox-station]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/src/bin/oceanmail-ocp.rs#L1292
[unit]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/packaging/debian/units/oceanmail-ocp.service#L21
[cargo-ws]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/Cargo.toml#L8-L10
[cargo-ocp]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/Cargo.toml#L1-L6
[reexport]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/src/lib.rs#L33
[approval]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/src/delivery_approval.rs#L1-L21
[py-versions]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/lab/s0-sim/ocp.py#L36
[wire-hello-band]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/wire.rs#L345-L347
[wire-hello-trailing]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/ocp/src/wire.rs#L323-L324
[bin-send-custody]: https://github.com/OceanMail/oceanmail-station/blob/039c74c66414313c05826239287fa31526b48a79/src/bin/oceanmail-ocp.rs#L11-L13

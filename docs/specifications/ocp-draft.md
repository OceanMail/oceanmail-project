# OCP 0.1 / 0.2 / 0.3 — OceanMail Custody Protocol, wire format (prototype)

Status: DRAFT FOR PROTOTYPE (ADR-014). OCP is a **prototype**: versions are major.minor, 0.x versions are prototypes, and 1.0 is reserved for the first version the owner declares finished (ADR-014, ADR-020). This document will change while the prototype is measured. Nothing here is a production commitment.

How to read this document: a statement about what the Station does **today** cites `oceanmail-station` `main` at commit `06a0096` (file:line links, listed at the end). Text marked **Future** is decided or planned but not built; text marked **Open** is not decided.

OCP is the thin framing and custody layer that runs inside one link session. Scope (ADR-025): OCP is **Station-to-Station over any RF link**, HF through Mercury's ARQ today; the Server never speaks OCP, and gateway Stations reach the Server over standard, always-encrypted Internet protocols. The link delivers the bytes in order and without errors within a session; OCP adds only: who is talking and which version, what items are on offer, which bytes the receiver still wants, the items themselves, and a custody record per item.

Analogy: Mercury is the courier van that signs for every box. OCP is the packing list, the "send me these" note, and the receipt slip.

## 0. Versions

Per ADR-014 (versioning) and ADR-020 (decision 4: OCP stays a 0.x prototype until the owner declares 1.0):

| Version | Status | What it adds | Implementations on station `main` |
|---|---|---|---|
| 0.1 | Prototype | One-way caller-to-responder exchange (§3, §4) | Rust ([wire.rs:331-361][wire-versions]); Python S0 prototype, 0.1 only ([ocp.py:36][py-versions]) |
| 0.2 | Prototype | Two-way exchange in one session, PROGRESS (§7) | Rust only ([wire.rs:331-361][wire-versions]) |
| 0.3 | Prototype | Peer Station authentication: KK handshake in the HELLOs, a tag after every later message except ERROR (§9.4, ADR-026) | Rust (station #310 and the later ADR-026 slices; session vectors `ocp/tests/vectors/ocp-0.3-*.hex`) |
| 1.0 | Reserved | First version the owner declares finished | None |

- A session runs at the highest version both HELLOs list; a 0.2 side meeting a 0.1-only peer runs a 0.1 session ([wire.rs:331-361][wire-versions], [session.rs:714-728][sess-hello]).
- OCP 0.3 broadcast FEC (§10) is a frame format for broadcast, not a session version: no HELLO negotiates it. The 0.3 session layout for peer authentication is §9.
- The Rust crate's package version (`oceanmail-ocp` `0.1.0`, [ocp/Cargo.toml:1-6][cargo-ocp]) is a build version, not the protocol version.
- Implementation home (ADR-020): the workspace crate `ocp/` in the Station repository, a default workspace member ([Cargo.toml:8-10][cargo-ws]), re-exported as `oceanmail_station::ocp` ([src/lib.rs:34][reexport]). Per ADR-025 the Server does not depend on it.

## 1. Rules carried from ADR-014 (these hold for every version)

1. No retransmission, fragmentation, windowing or per-message acknowledgement. In-session reliability is the link's (Mercury ARQ today) ([session.rs:33-36][sess-bearer]).
2. Version negotiation in the hello: the session runs at the highest version both sides list ([wire.rs:331-361][wire-versions]).
3. Items are identified on the wire by a content fingerprint ([wire.rs:72-78][wire-fp]). The OMail logical identity (ADR-005) travels inside the item, sealed where Band 2 sealing applies. The item is opaque to OCP. The accepted target is a full OMail object, unpacked and delivered by a Station OMail object store (**Future**); today the Station mail path carries a mail-shaped item (`OCEANMAIL-MAIL 1` header plus the RFC 5322 message) and hands it to local Postfix ([oceanmail-ocp.rs:47-103][bin-mailpath]) (owner 2026-12-07, project #38; see `DECISIONS.md`). Neither changes the wire format.
4. Wants are byte ranges. The Rust receiver asks only "from offset to end" (whole item = from 0) ([session.rs:881-912][sess-plan]); later versions can ask for any ranges in the same message shape.
5. The hello carries the session's band (0–3) in the clear (owner 2026-12-06, ADR-014 Q3) ([wire.rs:380-455][wire-hello]).
6. Band 2 sealing is a fixed deployment setting. The hello states it; a mismatch ends the session ([session.rs:714-728][sess-hello]). No version or capability can change it, and there is no fallback to clear. Producing sealed Band 2 items is **Future** (see §8).
7. Custody means "the next hop holds a verified durable copy". OCP never claims delivery to a mailbox or a reader (ADR-005) ([lib.rs:1-21][lib-head], [oceanmail-ocp.rs:47-103][bin-mailpath]).

## 2. Encoding

- `varint`: unsigned LEB128 (7 bits per byte, low group first, high bit = more) ([wire.rs:127-138][wire-varint]).
- `bytes(n)`: n raw bytes.
- `str`: varint length, then UTF-8 bytes.
- Every message: `type: u8`, `len: varint`, `body: bytes(len)` ([wire.rs:240-247][wire-frame]). A receiver skips a message type it does not know only if the negotiated version says it may; in 0.1 and 0.2 an unknown type is an error.
- Local resource limits, not wire rules: the Rust implementation accepts message bodies up to 1 MiB and sends item data in ITEM messages of at most 8 KiB, as the prototype does ([wire.rs:58-66][wire-limits]).

Fingerprint (`fp`): the first 16 bytes of SHA-256 over the item's bytes exactly as sent (after compression and, for Band 2 in a sealing deployment, after sealing) ([wire.rs:72-78][wire-fp]).

## 3. Messages (0.1)

Type codes and ERROR codes: [wire.rs:15-56][wire-types].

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

HELLO layout: [wire.rs:380-455][wire-hello]. A HELLO decoder ignores bytes after `sealing`, so a later version may extend the HELLO ([wire.rs:414-415][wire-hello-trailing]); every other message with trailing bytes is malformed ([wire.rs:231-237][wire-trailing]).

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

- Both sides compute the highest common version (compared as major, then minor) from the two HELLOs. If there is none, or the sealing flags differ, the side that sees it sends ERROR and closes ([session.rs:714-728][sess-hello]).
- The responder lists in WANT only bytes it does not already hold durably. For a partial item it asks from the first byte it has not stored. For an item it already holds complete, it returns CUSTODY 0 straight away (this repairs a custody slip lost in a broken session) and does not ask for it ([session.rs:881-912][sess-plan]).
- The responder writes item bytes to durable storage as they arrive (each write fsynced), verifies the fingerprint when an item is complete, renames it into place and fsyncs the directory, and only then reports CUSTODY 0. A partial item survives a broken session and is resumed from its stored length next time ([store.rs:4-10][store-durable], [store.rs:345-368][store-write], [store.rs:370-421][store-finish]).
- The caller records custody per item as received. An item without CUSTODY 0 stays queued and is offered again next session ([oceanmail-ocp.rs:11-13][bin-send-custody]).
- Guard timers only end a stuck session; they never cause a resend inside the session. Default guard: 900 s ([session.rs:84-85][sess-guard]).
- Mail in the other direction (responder to caller) is not carried in 0.1. OCP 0.2 adds it (§7).

### 4.1 Receiver rules (0.1 and later)

Both implementations (Python prototype, Rust Station) follow these rules (project #43). A third implementation must too. Citations are to the Rust implementation.

1. A HELLO band outside 0–3 is ERROR 4 (malformed), not ERROR 3 ([wire.rs:439-441][wire-hello-band]).
2. HELLO checks run in this order: version (ERROR 1), sealing (ERROR 2) ([session.rs:714-728][sess-hello]), band (ERROR 3) ([session.rs:1483-1484][sess-band-hello]). The responder runs all three on the caller's HELLO. The caller runs only version and sealing on the responder's HELLO ([session.rs:1912-1915][sess-caller-hello]; [ocp.py:500-504][py-caller-hello]): it chose the session band, and it does not refuse a responder HELLO in another band. The conformance tests pin this for the caller ([conformance.rs:1653-1675][conf-rule2-caller]).
3. An OFFER entry whose band differs from the HELLO band, or that the responder does not accept, refuses the whole session with ERROR 3. It is not answered per item with CUSTODY 2 ([session.rs:1511-1517][sess-band-offer]).
4. The same fingerprint twice in one OFFER is wanted once, and every index that carries it gets the same custody record. Two entries with the same fingerprint but different size, band or flags: the later one gets CUSTODY 2 ([session.rs:851-858][sess-dup]; prototype: oceanmail-station #369; an entry in another band is refused first, ERROR 3).
5. A zero-length item is never wanted. It is settled in the receiver's first reply: CUSTODY 0 only if its fingerprint is that of the empty byte string (`e3b0c44298fc1c149afbf4c8996fb924`), stored durably like any item; otherwise CUSTODY 1 ([session.rs:866-880][sess-empty]).
6. Each of these is ERROR 4 and closes the session: an ITEM with no bytes ([session.rs:1057-1059][sess-item-empty]); an ITEM for an index that was not wanted or is already complete; an ITEM at an offset other than the next expected byte, or running past the item size; trailing bytes after any OFFER, WANT, CUSTODY or PROGRESS body ([wire.rs:231-237][wire-trailing]); a message type the negotiated version does not define.
7. A WANT range with start equal to the item size (an empty tail) is allowed. A WANT index outside the OFFER, the same index twice, a range past the item size, or overlapping ranges is ERROR 4 before any ITEM is sent ([session.rs:1106-1142][sess-want-check]).
8. In a sealing deployment an unsealed Band 2 entry gets CUSTODY 2 and is not wanted (ADR-009; [session.rs:860-864][sess-unsealed]; Rust only, the Python prototype has no per-item sealing check). A sender in a sealing deployment never offers one ([session.rs:1767-1779][sess-caller-band]).
9. An item larger than the receiver's configured store limit gets CUSTODY 2 and is not wanted ([session.rs:881-912][sess-plan]). Rust only; no limit is set by default.

## 5. Multi-hop

OCP has no routing and no per-hop wrapper. A relay that took custody becomes the caller toward its next hop (GRID/CONTROL chooses which); the item and its fingerprint are unchanged end to end. A relay that hands an item on keeps its own copy: handing on is never deletion ([oceanmail-ocp.rs:397-399][bin-relay]).

- **Relay retention (built, station #117).** For relay copies headed to the Wharf, the OMail object spec's D3 ([omail-object.md §7](omail-object.md#7-retention)) replaced the owner's 7-day and 30-day defaults of 2026-12-08 (ADR-015, Q16). A hand-off to the next hop keeps the copy and logs `handed_off`. Without Wharf confirmation the relay retries every 12 hours and deletes the copy 3 days after receipt (`deleted_unconfirmed`, the log entry stays). Wharf confirmation deletes it at once. Local mail (this Station is the destination or the origin) is never tracked or deleted by these rules and has no expiry ([relay_retention.rs:12-28][relay-retention]). `oceanmail-ocp station` applies them to the relay copies in its spool ([oceanmail-ocp.rs:4289][bin-retention-policy], [oceanmail-ocp.rs:4464][bin-retention-sweep]). What is still missing is in §8.
- **Future:** end-to-end delivery evidence is an ordinary OMail receipt object travelling back the same way (ADR-005), not an OCP message. Receipt objects are not built; today the Station logs only custody and the hand-off to Postfix ([oceanmail-ocp.rs:47-103][bin-mailpath]).

## 6. What runs today

- **S0 prototype (Python, 0.1 only):** caller-to-responder transfer, version negotiation, whole-item and from-offset wants, durable partial storage and resume, custody records, and relays for the multi-hop chain, over Mercury's TCP TNC interface, in `oceanmail-station` `lab/s0-sim/` ([ocp.py:36][py-versions]). Simulator results only.
- **Station mail path (Rust; 0.2, lab mode only since station #472):** the packaged `oceanmail-ocp.service` runs `oceanmail-ocp station`, the Station's one TNC client ([oceanmail-ocp.service:21][unit]). Postfix queues outbound mail as OCP items per peer; the service answers calls from known peers and calls a peer when it has queued mail or a pull is due; every session is a two-way exchange; pulled items are handed to Postfix with sendmail ([oceanmail-ocp.rs:47-103][bin-mailpath]). The mail path offers 0.3 only when it holds link keys, and it refuses lab link keys, which are for lab mode only ([oceanmail-ocp.rs:2250-2262][bin-station-band]). Outside lab mode the packaged service starts only with `peer_auth = require` ([oceanmail-ocp.rs:2270-2278][bin-station-require]; [oceanmail-ocp.service:21][unit-peer-auth]), and with no non-lab key source yet (the Server-signed key directory, ADR-016, server #21) `require` refuses every session: a packaged Station outside lab mode moves no OCP mail. Its sessions run at 0.2 only in lab mode (`OCEANMAIL_LAB_MODE=1`, with `prefer` or `off`). The lab commands `send`, `recv` and `listen` run 0.3 with `--lab-keys` (station #381, PR #408).
- **One band per Station:** the Station runs every session in one configured band (default 1), used for both the responder and the caller side ([oceanmail-ocp.rs:2250-2262][bin-station-band]), and queued items all carry that band ([oceanmail-ocp.rs:577-578][bin-queue]). Owner 2026-12-08: per-item band and band-window scheduling are deferred (**Future**).
- **Merged since the last refresh** (station PRs): the 0.3 handshake module and vectors (#309), `peer_auth` policy, lab link keys and `peer_auth` in custody records (#315), 0.3 HELLO and per-message tags (#367), the key-pinned `prefer` refusal (Q40, §9.1), 0.3 by default when link keys are present (#408), the daemon refusing `peer_auth` other than `require` outside lab mode (#435) and the Station mail path doing the same (#472), the store crash-point tests (#302, #456), inbound spool limits answered with CUSTODY 2 (#298), and the broadcast FEC encoder, decoder, vectors and memory bound (§10; #433, #447, #463).
- **In-daemon responder:** a lab switch, off by default; mail does not go through it ([lib.rs:45-54][lib-off]).
- Evidence level: integration and simulator. On-air claims need S1/S2 measurements (ADR-014).

## 7. OCP 0.2 (two-way exchange, PROGRESS)

Status: prototype, Rust only ([wire.rs:331-361][wire-versions]). Negotiated in HELLO like any version: a peer that lists only 0.1 gets a 0.1 session. The Python S0 prototype stays at 0.1 ([ocp.py:36][py-versions]).

Owner decision (2026-12-08, project issue #42): every established connection exchanges a manifest and a request for selected mail in both directions; inbound manifests are always pulled during a connection; roles swap inside the same call, with no callback. Which items a Station offers to which peer (for example, a boat Station's outbound mail goes toward a gateway Station) is GRID/CONTROL routing, not OCP. Per ADR-025 the exchange is Station-to-Station only; the gateway hands mail to the Server over an encrypted standard Internet protocol, not OCP.

Analogy: in 0.1 the van delivers and drives off. In 0.2 the same van also loads the return boxes before it leaves, and the warehouse calls out "still unloading" now and then so the driver does not give up on a slow unload.

### 7.1 New message

| Type | Name | Body |
|---|---|---|
| 0x08 | PROGRESS | `n: varint`, then per item: `index: varint` (position in the OFFER being received), `have: varint` (bytes of that item now held durably) |

PROGRESS is defined only at 0.2 and later; at 0.1 it is an unknown type and an error. `have` must not exceed the item size (ERROR 4 otherwise, [session.rs:1241-1254][sess-progress-rx]). PROGRESS is a liveness and diagnostics signal: it refreshes the sender's guard and may be logged. It is **never** custody and never causes a resend.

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
- The responder's OFFER(r) is always sent, possibly empty, so every call pulls the inbound manifest ([session.rs:1566-1580][sess-offer-r]). The caller's WANT(r) is always sent, possibly empty. ITEM/END and the final CUSTODY are always sent, possibly empty, for both directions ([session.rs:1630-1639][sess-custody-always]).
- OFFER(r) carries only items in the session band (the caller's HELLO band) that may travel under the deployment's sealing rule; other items wait for a call in their band ([session.rs:1566-1580][sess-offer-r]). A caller refuses an OFFER(r) entry outside the session band with ERROR 3 ([session.rs:1979-1991][sess-caller-offer-r]).
- Every CUSTODY and every WANT a side receives refers to its own OFFER (indices into the OFFER it sent); every CUSTODY and WANT a side sends refers to the peer's OFFER. There is no ambiguity about direction.
- Wanting is selective on both sides: the receiver chooses per item, and an item it does not want now gets no WANT and no CUSTODY record and stays offered for a later call ([session.rs:737-747][sess-select]). Items already held complete still get CUSTODY 0 (repairing a lost custody slip, no bytes moved). Today the Station mail path wants every offered item that passes its receiver limits (station #187, PR #298) ([oceanmail-ocp.rs:2728-2729][bin-inbox-station]); the lab `recv` command wants every offered item ([oceanmail-ocp.rs:689][bin-inbox-recv]).
- **Future (owner 2026-12-08, station #118; ADR-016):** approve before transit. A recipient's Station wants an item only after it is approved. The auto-approve rules and per-item approval states exist on station `main` ([delivery_approval.rs:1-26][approval]) but are not yet connected to OCP's want selection.
- All §4 rules hold in both directions: durable writes as bytes arrive, fingerprint check before CUSTODY 0, partial items resumed from their stored length, guards end a stuck session and never resend.

### 7.3 PROGRESS timing

A receiver sends PROGRESS for the item it is receiving when a progress interval has passed since it last sent anything ([session.rs:1078-1082][sess-progress-tx]). Prototype default: 300 s, one third of the 900 s guard, so a healthy slow transfer refreshes the sender's guard at least twice per guard period ([session.rs:732-735][sess-progress-every], [session.rs:84-85][sess-guard]). On Mercury each PROGRESS costs a short reverse turn; measured cost is part of the 0.2 S0 runs.

### 7.4 Receiver-side streaming (not a wire change)

Implementations should write ITEM bytes to durable storage as they arrive rather than per whole ITEM message, so a link that drops mid-ITEM keeps every byte that arrived and the next WANT starts from there. The Rust implementation does this for 0.1 and 0.2 sessions ([session.rs:28-31][sess-stream-doc], [session.rs:1061-1076][sess-item-stream]).

### 7.5 Open for later versions

- Item metadata in the manifest: **decided** (owner answer Q37, 2026-12-11, [`DECISIONS.md`](../../DECISIONS.md)): option C, an 8-byte notice reference per OFFER entry, with no cleartext sender or subject on air. The sealed notice (ADR-016) stays the carrier of metadata. The OFFER layout above does not have the field yet (station #343).
- Speculative resume (sending from a remembered offset without waiting for WANT) to save a turnaround after a drop: not done, needs measurement.

## 8. Not built yet

| Part | State | Where it stands on station `main` |
|---|---|---|
| Band 2 sealing | **Future**, pending owner discussion | The sealing flag is negotiated and enforced ([session.rs:714-728][sess-hello], [session.rs:860-864][sess-unsealed]), but the mail path queues every item unsealed ([oceanmail-ocp.rs:608-614][bin-queue-unsealed]) and nothing produces sealed items. |
| Destination receipts | **Future** (ADR-005) | Not built; custody and the Postfix hand-off are the only records ([oceanmail-ocp.rs:47-103][bin-mailpath]). |
| Per-item band, band windows | **Future**, deferred by the owner 2026-12-08 | One band per Station ([oceanmail-ocp.rs:2250-2262][bin-station-band]). |
| Relay retention: Wharf confirmation, reconciliation, full buffer | **Future** (D3, [omail-object.md §7](omail-object.md#7-retention)) | The retry and 3-day rules run (§5). Wharf confirmation has only a test double, because its wire format is GRID-6, still open. Reconciliation on the next Wharf contact and the full-buffer rule (station #211) are not built ([relay_retention.rs:24-28][relay-retention]). Whether a relay that deletes an unconfirmed copy sends a failure notice is OPEN-12 (a) in the object spec, not a built feature. |
| Approve before transit | **Future**, station #118 | Selection hook exists; the mail path wants every item within its receiver limits (§7.2). |
| Station OMail object store | **Future** (project #38) | Mail-shaped items handed to Postfix (§1 rule 3). |
| OCP on RF bearers other than HF | **Future** (ADR-025) | Mercury TNC only. |
| Broadcast FEC (OCP 0.3) | **Future**, wire format in §10 | The codec dependency (station PR #433) and the `ocp::fec` encoder, decoder and vectors (station PR #447). Nothing sends broadcast frames over Mercury yet. |

## 9. OCP 0.3 (peer authentication)

Status: prototype. Design: ADR-026 (accepted, owner Q23 option B). This section is the normative byte layout (Primary's ruling (a) on squad-ops #24, comment 7608195815; text in [`docs/history/squad-ops-record.md`](../history/squad-ops-record.md) R6): station code and tests follow it. It is on station `main` since station #310 and the later ADR-026 slices: the handshake and tags in `ocp/src/auth.rs` ([auth.rs][auth-transport]), the HELLO fields in `wire.rs` ([wire.rs][wire-hello-auth]) and the 0.3 session path in `session.rs`, with vectors in `ocp/tests/vectors/ocp-0.3-*.hex`.

0.3 is 0.2 plus peer authentication. No message type is added and every 0.2 body keeps its encoding. Two things change on the wire: the HELLO gains three fields, and after the HELLOs every message except ERROR is followed by a 16-byte tag. Messages stay readable on air (ADR-009): nothing is encrypted.

Analogy: today a boat answering the radio says its name. In 0.3 it answers with a code only the real boat can produce, and every later sentence carries a short checksum only the two boats can compute.

### 9.1 Who lists 0.3

- A side lists 0.3 in its HELLO only when it can authenticate: `peer_auth` is `prefer` or `require` (ADR-026 §4) and it holds link keys. A caller also needs a valid link key for the Station it calls, because KK needs it before the first message.
- A HELLO that lists 0.3 carries the §9.2 fields. If both HELLOs list 0.3 and one has no §9.2 fields, the side that sees it sends ERROR 5 and closes.
- A side that cannot authenticate lists at most 0.2. What a 0.3 side does when the session would run below 0.3:
  - Under `require`: ERROR 1, nothing moves (ADR-026 §4; [session.rs:215-226][sess3-require]).
  - Under `prefer`, **holding a valid link key for the peer** (key-pinned, owner Q40 option B, 2026-12-12): ERROR 1 as under `require`, on every band. This closes the downgrade where 0.3 is stripped from both HELLOs. The wire reason is the generic `peer_auth prefer: peer must authenticate (0.3)`, which says nothing about which keys are held ([session.rs:228-245][sess3-pinned]; responder [session.rs:1437-1447][sess3-pinned-resp], caller [session.rs:1916-1925][sess3-pinned-call]).
  - Under `prefer` with **no valid link key** for the peer: a 0.2 session, marked unauthenticated.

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
- The caller's HELLO and OFFER, the responder's HELLO, and ERROR (§9.4) are the only messages without a trailing tag. The OFFER is covered by the message-1 payload tag instead. ERROR is covered by nothing: it can come before a side has `Split()` keys, and it only ends the session.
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
| 5 | Authentication failed: a HELLO that lists 0.3 without the §9.2 fields, a handshake or message tag that does not verify, a low-order key, or a direction's message counter reaching its reserved last value 2^64 − 1 (unreachable in practice; [auth.rs:68][auth-nonce], [session.rs:467-476][sess3-seal]) |
| 6 | Unknown peer key: no link key for the peer's station and `key_id`, or the key has expired (ADR-026 §5). Also: a responder that knows which Station it serves gets a HELLO naming another ([session.rs:1463-1468][sess3-resp-station]); a caller gets a responder HELLO naming a Station other than the one called, or a `key_id` other than the one it looked up ([session.rs:1937-1942][sess3-call-key]). The item stays queued. |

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
- Same five radio turnarounds as 0.2. Byte cost: 48 bytes plus `key_id` and its length byte per HELLO (69 bytes with a 20-character lab `key_id`), 16 bytes per later message (ADR-026, "Byte cost on HF"); the S0 run (station #312) measures it.
- Custody records name the peer as `authenticated(<key_id>)` or `unauthenticated` (ADR-026 §6).

### 9.6 Not in 0.3

- Broadcast authentication (ADR-026 "Consequences").
- The Server-signed key directory (ADR-016, server #21): lab keys stand in for it with no wire change (ADR-026 §7).

### 9.7 Accepted limits

ADR-026 option B accepts two limits (station #376, from the review of station #367). First, ERROR carries no tag (§9.4), so anyone who can transmit on the channel can end a 0.3 session with a forged ERROR. Nothing durable follows: no custody is recorded from an ERROR, and items without CUSTODY 0 stay queued for the next call. A jammer can end a session just as well. Second, a replayed caller HELLO and OFFER passes message 1 (§9.3), so the responder answers with its first flight: HELLO, CUSTODY for items it already holds, refusals, WANT and OFFER(r). That reveals only metadata already readable on air (ADR-009). No ITEM moves and nothing is recorded until the caller's first tagged message verifies, which a replayer cannot produce. Holding the OFFER for one more turnaround would close this, but ADR-026 §2 rejected it for its cost on HF.

## 10. OCP 0.3 broadcast FEC (draft)

Status: **Future**. This is the wire format for broadcast erasure coding, written before any code (station #370). On station `main`: the codec dependency, `reed-solomon-simd` pinned to `=3.1.x` with its tests run on aarch64 in CI (station #371, PR #433), and the encoder, decoder and test vectors in `ocp::fec` (station #372, PR #447), built against this section. Nothing sends or receives broadcast frames over Mercury yet.

Source: [`docs/proposals/2026-12-11-fec-raptorq-replacement.md`](../proposals/2026-12-11-fec-raptorq-replacement.md) (moved from squad-ops), owner decisions of 2026-12-11: 18:36Z (drop RaptorQ, use `reed-solomon-simd` with the low-rate codec, pinned, with `reed-solomon-novelpoly` as the named fallback) and 18:37Z (16 KiB compressed item cap on Band 0; every defined size can be tuned later from practice). The Squad notes, including Tyrol's `mercury-timing.md` §5, are in [`docs/research/fec-evaluation-2026-12/`](../research/fec-evaluation-2026-12/README.md).

Analogy: a broadcast item is a jigsaw cut into K numbered pieces, plus as many spare pieces as the sender likes to send. Any K different pieces rebuild the picture, whichever ones a listener happened to catch.

### 10.1 Scope

- **In scope:** broadcast items on Bands 0, 1 and 3, where no receiver can ask for a resend. A receiver rebuilds an item from any K of its shards.
- **Not in scope:**
  - Addressed sessions (§4, §7). They keep ARQ through WANT and Mercury and get no FEC (proposal decision 3).
  - Broadcast authentication (gate AUTH-7). It is held for the broadcast design, so nothing in this section makes a broadcast item authentic (§10.5).
  - Band choice, Mercury mode choice, pass scheduling and repair rate per band.
  - How a rebuilt item enters the Station's item store or mail path.
- **Not compatible** with HERMES broadcast or with Mercury's built-in file carousel (`bcast_file.c`). Both use RaptorQ, and the carousel also requires a fixed symbol size of 41 bytes. Neither decodes OCP broadcast shards, and OCP decodes neither of them. This wire format is OCP's own.

### 10.2 Codec

- **Systematic Reed-Solomon over GF(2^16)**, using the **low-rate codec** of `reed-solomon-simd` 3.1.x (`rate::LowRateEncoder` and `rate::LowRateDecoder`), not the default `ReedSolomonEncoder`.
  - With the low-rate codec, repair shard j is the same bytes whatever total repair count the encoder was built with. So no repair count R has to be agreed on the wire, and every later pass can send new repair indices.
  - The default encoder picks the high-rate or low-rate algorithm from (K, R), and its repair shards change with R (Anders, Tyrol). A receiver that mixed passes built with different R would rebuild garbage.
  - Checked on 3.1.0 with T = 36: for K = 1, 2, 19 and 456, repair shards 0 to 9 are identical with R = 10, 1000 and the maximum. Decoding from the last K repair shards succeeds, and so does a decoder built with R = (highest repair index held) + 1.
- **Shard size T** is even and at least 2. The codec requires an even size.
- **Original shards:** the item's bytes, exactly as the fingerprint covers them (after compression, §2), cut into K = ceil(size / T) shards of T bytes. The last one is padded with zero bytes. Original shard i is bytes [i × T, (i + 1) × T) of the padded item.
- **Repair shards:** repair shard j (j = 0, 1, 2, …) is recovery shard j of a `LowRateEncoder` with original count K, shard size T and any recovery count R > j that the codec accepts.
- **Limits:** 1 ≤ K ≤ 32768, and j < 65536 − next_power_of_two(K). That is the codec's own limit, `next_power_of_two(K) + R ≤ 65536`. For K = 456 it allows 65 024 repair shards. A receiver takes far fewer than that, to bound its memory (the repair window, §10.4 rule 10).
- **Library pin:** `reed-solomon-simd` `=3.1.x`. The crate promises shard compatibility across versions only for shard sizes that are multiples of 64, and T here is not (36 on DATAC4). So the test vectors (§10.6) are the guard: a crate upgrade is taken only if they still pass. Switching to the fallback `reed-solomon-novelpoly`, or any other library, is allowed only if it reproduces the vectors byte for byte. Otherwise it needs a new `fmt` value (§10.3).

### 10.3 Shard frame

One shard travels in one Mercury broadcast frame. The frame is the client payload of one KISS `CMD_MODEM_FRAME` on Mercury's broadcast port (8100), and Mercury requires that payload to be exactly the frame size F of the configured mode (Tyrol, `mercury-timing.md` §5). One shard per frame keeps one lost frame equal to one lost shard, which is what an erasure code handles best.

All integers are big-endian (network order), fixed width. The frame is 18 bytes of overhead plus the shard:

| Offset | Field | Size | Meaning |
|---|---|---|---|
| 0 | `fmt` | 1 | `0xB1`: OCP broadcast shard, format 1. Any other value is not this format. |
| 1 | `tag` | 8 | The first 8 bytes of the item's fingerprint `fp` (§2). |
| 9 | `size` | 3 | The item's size in bytes (u24), from 1 to 16 777 215. |
| 12 | `index` | 2 | u16. If `index` < K, original shard `index`. Otherwise repair shard j = `index` − K. |
| 14 | `shard` | T | The shard bytes. |
| 14 + T | `check` | 4 | CRC-32C (Castagnoli, as in iSCSI; `crc32c(b"123456789") = 0xE3069283`) over bytes [0, 14 + T), that is, everything before `check`. |

- **T is not on the wire.** It is F − 18, from the length of the frame the modem delivered. With Mercury's broadcast-capable modes it is always even:

  | Mode | Frame F | T | K for a 16 KiB item |
  |---|---|---|---|
  | DATAC4 | 54 B | 36 | 456 |
  | DATAC3 | 126 B | 108 | 152 |
  | DATAC1 | 510 B | 492 | 34 |
  | DATAC17 | 1184 B | 1166 | 15 |

  DATAC15 (30 B) and DATAC16 (14 B) can't carry Mercury broadcast frames (Tyrol, `mercury-timing.md` §5). The frame sizes are from Mercury's source at the pinned version, as Tyrol read it.
- **Not the 41-byte layout.** Station #370 first asked for a shard of one 41-byte frame (Tyrol's `fec-eval.md` item 3). Tyrol's later source check showed that 41 bytes is Mercury's fixed RaptorQ symbol size inside a frame, not the frame. A frame is the mode's whole frame (54 B on DATAC4). This section sizes the shard from the real frame instead. The RS verdict doesn't change.
- **`tag`** is 8 bytes, not the full 16-byte fingerprint, to save airtime on DATAC4. Two concurrent items collide with probability about n² / 2^65 for n items, which is negligible on HF. The rebuilt item's full fingerprint is computed and checked by the receiver (§10.4 rule 7).
- **`check`** catches a frame that isn't ours or that a bug damaged. Mercury already drops frames that fail its own CRC, so the FEC sees erasures only. Reed-Solomon here is an erasure code and doesn't correct errors. **CRC-32C is not authentication** (§10.5).

### 10.4 Receiver rules

1. A frame whose length F is below 20, or whose F − 18 is odd, is dropped.
2. A frame whose `fmt` is not `0xB1` is not an OCP broadcast shard of this format and is ignored.
3. A frame whose `check` doesn't match is dropped.
4. `size` 0 is dropped. Otherwise K = ceil(`size` / T). A frame with K > 32768 is dropped. So is a frame whose `size` is above the receiver's configured cap for broadcast items (§10.5); its shards are not stored.
5. A repair index j (`index` ≥ K) with j ≥ 65536 − next_power_of_two(K) is dropped.
6. Shards are collected per **item key** (`tag`, `size`, T). Shards with different T belong to different keys and are never mixed. A shard whose key and `index` the receiver already holds is a **duplicate** and is ignored; the first copy is kept.
7. Once the receiver holds K distinct indices for a key, it rebuilds the item:
   - If it holds all K original shards, no decode is needed. Otherwise it decodes with a `LowRateDecoder` whose recovery count is the highest repair index it holds plus 1.
   - It joins original shards 0 to K − 1, cuts the result to `size` bytes and computes the fingerprint `fp` (§2).
   - **The item is used only if the first 8 bytes of `fp` equal `tag`.** It then goes on with its full 16-byte `fp`, the same fingerprint an addressed session would give it.
8. If the set does not rebuild, or its fingerprint doesn't match, the rebuilt bytes are thrown away and never used. A bad shard can't be found by the decoder, only by this check, so a receiver bounds its retries.
   - **Reference behaviour (Station, `ocp/src/fec.rs`).** The receiver drops the shards of the failed set, but their indices stay marked as held, so a later copy of any of them is a duplicate (rule 6) and is ignored. It waits for K new distinct indices and rebuilds from those alone. The sets never share a shard, so a bad shard spoils only the set it is in. After 8 failed sets (`MAX_REBUILDS`) it gives the key up. It frees the key's shards and does not remember the key, so a later pass of the item starts over.
   - **New indices run out** (station #882). A key can take only indices below K + W, where W is the repair window (rule 10), so at most ⌊(K + W) / K⌋ sets can be tried. A new set of K can form only while at most W indices are taken. So the receiver also gives the key up, in the same way as after 8 failed sets, as soon as a failed set leaves more than W indices taken. With W = 0 that is the first failed set, and with K = 3 and W = 4 it is the second. A later pass of the item then starts over at once, instead of waiting until the receiver evicts the key.
   - Another receiver may instead keep the failed set's shards and rebuild from a different set of K that mixes old and new shards. Both are safe, because an item is used only when its fingerprint matches (rule 7). They differ in airtime. Under the reference behaviour, each failed set means the receiver needs K more shards with indices it has not taken yet. A sender whose repairs stay inside W can't count on a second set when W < K: that receiver gets the item only from a later pass, which starts over once the key is given up.
9. An item the receiver already holds complete (same `fp`) needs no more shards. Its later shards are ignored.
10. **Memory bound (station #459).** A receiver bounds the memory one item can cost by its item cap, before it stores anything:
    - A frame whose T is larger than the cap is dropped, because one shard would hold more than an item.
    - A repair index j at or past the **repair window** W(K, T, cap) is dropped. The low-rate decoder's work area grows with the highest repair index it holds, and without this bound one high-index frame could cost megabytes.
    - W is the largest number of repair indices whose decoder work area fits 8 × cap. With P the largest power of two that is at most floor(8 × cap / max(64, T rounded up to a multiple of 64)), W = min(P − next_power_of_two(K), 65536 − next_power_of_two(K)), or 0 if that is negative or if the floor is 0. With W = 0 the item rebuilds from its original shards only.
    - W depends only on `size`, T and the cap, so a sender can compute it (§10.5). At the Band 0 cap (16 KiB) W is 1536 for K = 456 at T = 36, 768 for K = 152 at T = 108, 192 for K = 34 at T = 492 and 2047 for a one-shard item at T = 36. At T = 2, a near-cap item (K = 8192) has W = 0.
    - With W = 0, one forged original shard (with a correct `check`) spoils the only set the key can form, because no new index can arrive to replace it. The reference receiver gives the key up on that failed set (rule 8, station #882), so the item is rebuilt only from a later clean pass. Before #882 the key waited until the partial expired. Memory stays bounded either way. Senders avoid it by not using tiny T (§10.5).
    - The figure 8 × cap is the Station receiver's choice (`DECODE_WORK_PER_CAP`), not a wire rule. With it, one partial item holds at most 2 × cap + 4 KiB and a rebuild's work area at most 8 × cap.

Local limits, not wire rules: a receiver caps how many partial items it keeps and how long it keeps them, and expires the oldest. Buffered partials, not the codec, set its RAM use: about K × T bytes per partial, so 100 partial 16 KiB items take under 2 MB at T ≥ 36 (Tyrol). At T = 2 bookkeeping roughly doubles that (3.4 MB measured, station #459).

### 10.5 Sender rules, item cap and airtime

- A sender sends the original shards first, then repair shards. A later pass sends repair indices that earlier passes didn't use. How many repair shards each pass sends is the band's pass policy, which is out of scope.
- **Repair window:** a sender that wants every listener with the band's cap to use its repairs keeps each repair index j below W(K, T, cap) (§10.4 rule 10), with the cap of the band it sends on (`BROADCAST_ITEM_MAX_BAND0` on Band 0). That gives K + W distinct shards per item: about four disjoint sets of K for a near-cap item at T = 36, and six at T = 492. When a carousel has sent every index below W, later passes send the same indices again. A listener ignores a shard it already holds (rule 6), and one that missed it the first time can use it. Receivers drop repairs past W, so sending them only costs airtime.
- A sender doesn't use a T so small that W is 0 for the item (for example T = 2 near the cap). Every Mercury broadcast mode in §10.3 gives T of 36 or more.
- All shards of an item in one pass use one mode, so one T. A sender that changes mode re-cuts the item for the new T, which makes a new item key (§10.4 rule 6).
- **Broadcast item cap:** a named, tunable default, `BROADCAST_ITEM_MAX_BAND0 = 16384` bytes of compressed item on Band 0 (owner, 2026-12-11 18:37Z). It is a configuration default, not a wire limit. The wire allows `size` up to 16 777 215 and K up to 32768. Caps for Bands 1 and 3 are set with the band policy. The cap doesn't apply to addressed sessions.
- **Airtime of a capped 16 KiB item**, from the frame times in codec2's data-mode table (DATAC4 5.17 s per frame, about 87 bit/s; DATAC3 3.19 s, about 321 bit/s; DATAC1 4.18 s). These leave out Mercury's preamble, sync and guard times, so real airtime is longer. DATAC17 isn't in codec2's table, so its row uses Mercury's 5.9 s burst time (Tyrol, `mercury-timing.md`) as an estimate.

  | Mode | K | Frame time | No repair (no loss) | +50% repair | +100% repair |
  |---|---|---|---|---|---|
  | DATAC4 | 456 | 5.17 s | 39 min | 59 min | 79 min |
  | DATAC3 | 152 | 3.19 s | 8.1 min | 12.1 min | 16.2 min |
  | DATAC1 | 34 | 4.18 s | 2.4 min | 3.6 min | 4.7 min |
  | DATAC17 | 15 | about 5.9 s | about 1.5 min | about 2.3 min | about 3.0 min |

  The owner set the 16 KiB cap against about 11 minutes of airtime at a 300 bit/s planning rate. That holds on DATAC3. On DATAC4, the most robust mode, the same item takes about 39 minutes before any repair (§10.7).

- **Authentication:** none in this section. A forged shard with a correct CRC-32C can spoil a rebuild. The fingerprint check (§10.4 rules 7 and 8) then catches the bad item, but the receiver can't tell which shard was bad. Making a broadcast item authentic is AUTH-7, held for the broadcast design. The 8-byte `tag` check only guards against accidents.

### 10.6 Test vectors

Station #372 (PR #447) added them: `ocp/tests/vectors/ocp-0.3-broadcast-fec.hex` in `oceanmail-station`, first on `main` at `11e0c94`. Each vector has a conformance test there, and a test regenerates the file and compares it. The vectors use T = 36 (DATAC4):

| Vector | What it pins |
|---|---|
| V1 | A 1-byte item (K = 1): the frame for original shard 0 and for repair shards 0 and 1. |
| V2 | A 700-byte item (K = 20): every original frame and repair frames 0 to 9. The repair shards are the same whatever recovery count encoded them (§10.2). |
| V3 | V2 rebuilt from repair shards 10 to 29 only, with a decoder built with recovery count 30. |
| V4 | A V2 frame with one bit changed in `shard`, which `check` must reject (§10.4 rule 3). |
| V5 | V2 rebuilt from 20 shards, one of them forged with a correct `check`: the fingerprint check rejects the item (§10.4 rules 7 and 8). |

### 10.7 Open

- Band and mode choice per pass, the repair rate per band, and the carousel order when several items share a band.
- Broadcast authenticity (AUTH-7), including whether a signature travels in the item or per pass.
- How a rebuilt broadcast item enters the Station's store and what evidence record it leaves. Broadcast takes no custody: there is no CUSTODY message, because there is no session (§1 rule 7 is about addressed custody).
- **The 16 KiB Band 0 cap on DATAC4** (owner decision, 2026-12-11 18:37Z): it is about 39 minutes of airtime there, against the 11 minutes it was set for (§10.5). It is a tunable default, so no wire change follows. It should be revisited with the band policy.
- The airtime figures need S1 or S2 measurements with Mercury's real frame timing (ADR-014).

## Station references (`oceanmail-station` `main` @ `06a0096`)

[auth-transport]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/auth.rs#L303-L334
[auth-nonce]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/auth.rs#L68
[wire-hello-auth]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/wire.rs#L457-L471
[sess3-require]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L215-L226
[sess3-pinned]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L228-L245
[sess3-pinned-resp]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L1437-L1447
[sess3-pinned-call]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L1916-L1925
[sess3-seal]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L467-L476
[sess3-resp-station]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L1463-L1468
[sess3-call-key]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L1937-L1942

[wire-types]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/wire.rs#L15-L56
[wire-limits]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/wire.rs#L58-L66
[wire-fp]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/wire.rs#L72-L78
[wire-varint]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/wire.rs#L127-L138
[wire-trailing]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/wire.rs#L231-L237
[wire-frame]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/wire.rs#L240-L247
[wire-versions]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/wire.rs#L331-L361
[wire-hello]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/wire.rs#L380-L455
[sess-0.1]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L3-L12
[sess-0.2]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L14-L26
[sess-stream-doc]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L28-L31
[sess-bearer]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L33-L36
[sess-guard]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L84-L85
[sess-hello]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L714-L728
[sess-progress-every]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L732-L735
[sess-select]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L737-L747
[sess-dup]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L851-L858
[sess-unsealed]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L860-L864
[sess-empty]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L866-L880
[sess-plan]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L881-L912
[sess-item-empty]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L1057-L1059
[sess-item-stream]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L1061-L1076
[sess-progress-tx]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L1078-L1082
[sess-want-check]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L1106-L1142
[sess-progress-rx]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L1241-L1254
[sess-band-hello]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L1483-L1484
[sess-caller-hello]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L1912-L1915
[py-caller-hello]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/lab/s0-sim/ocp.py#L500-L504
[conf-rule2-caller]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/conformance.rs#L1653-L1675
[sess-band-offer]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L1511-L1517
[sess-offer-r]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L1566-L1580
[sess-custody-always]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L1630-L1639
[sess-caller-band]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L1767-L1779
[sess-caller-offer-r]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/session.rs#L1979-L1991
[store-durable]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/store.rs#L4-L10
[store-write]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/store.rs#L345-L368
[store-finish]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/store.rs#L370-L421
[lib-head]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/lib.rs#L1-L21
[lib-off]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/lib.rs#L45-L54
[bin-mailpath]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/src/bin/oceanmail-ocp.rs#L47-L103
[bin-relay]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/src/bin/oceanmail-ocp.rs#L397-L399
[relay-retention]: https://github.com/OceanMail/oceanmail-station/blob/60b254aef6d71e8e115388278332d8687246eee6/ocp/src/relay_retention.rs#L12-L28
[bin-retention-policy]: https://github.com/OceanMail/oceanmail-station/blob/60b254aef6d71e8e115388278332d8687246eee6/src/bin/oceanmail-ocp.rs#L4289
[bin-retention-sweep]: https://github.com/OceanMail/oceanmail-station/blob/60b254aef6d71e8e115388278332d8687246eee6/src/bin/oceanmail-ocp.rs#L4464
[bin-queue]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/src/bin/oceanmail-ocp.rs#L577-L578
[bin-queue-unsealed]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/src/bin/oceanmail-ocp.rs#L608-L614
[bin-inbox-recv]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/src/bin/oceanmail-ocp.rs#L689
[bin-station-band]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/src/bin/oceanmail-ocp.rs#L2250-L2262
[bin-inbox-station]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/src/bin/oceanmail-ocp.rs#L2728-L2729
[unit]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/packaging/debian/units/oceanmail-ocp.service#L21
[unit-peer-auth]: https://github.com/OceanMail/oceanmail-station/blob/4969ebf1243cf7520dd5170ec7edb01bed8e9f41/packaging/debian/units/oceanmail-ocp.service#L21
[bin-station-require]: https://github.com/OceanMail/oceanmail-station/blob/4969ebf1243cf7520dd5170ec7edb01bed8e9f41/src/bin/oceanmail-ocp.rs#L2270-L2278
[cargo-ws]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/Cargo.toml#L8-L10
[cargo-ocp]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/Cargo.toml#L1-L6
[reexport]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/src/lib.rs#L34
[approval]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/src/delivery_approval.rs#L1-L26
[py-versions]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/lab/s0-sim/ocp.py#L36
[wire-hello-band]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/wire.rs#L439-L441
[wire-hello-trailing]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/ocp/src/wire.rs#L414-L415
[bin-send-custody]: https://github.com/OceanMail/oceanmail-station/blob/06a0096b63f28fde3ea072c9b144df23ca47ba7a/src/bin/oceanmail-ocp.rs#L11-L13

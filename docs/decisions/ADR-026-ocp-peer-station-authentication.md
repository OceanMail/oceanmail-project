# ADR-026 — OCP peer Station authentication

Status: **ACCEPTED** (owner Q23 = option B, 2026-12-09, recorded in [Project PR #92](https://github.com/OceanMail/oceanmail-project/pull/92)).
Date: 2026-12-09
Builds on: ADR-005 (delivery evidence), ADR-009 (OCP framing stays cleartext; no key exchange per fragment), ADR-014 / ADR-025 (OCP is Station-to-Station over RF), ADR-016 (Station keys, Server-signed key directory that works offline), ADR-021 (versioning), ADR-022 (Ed25519, X25519, ChaCha20-Poly1305), ADR-023 (Server-issued Station identity).
Related: project issue #89, station #105 work item 1, owner question Q17 (Band 2 sealing against a lab key directory).

## Problem

An OCP session today trusts the `station` name in the peer's HELLO. Anyone with a radio and the software can claim to be any Station. That has three effects:

1. A Station can hand queued items to an impostor, which then drops them or holds them.
2. Custody records (ADR-005) name a party that was never verified, so the evidence trail can claim more than was observed.
3. An attacker on the same frequency can inject or alter frames inside a session, because nothing binds a frame to the peer that started it.

Sealing (ADR-022) protects the *content* of Band 2 items end to end. It does not prove *who is on the other end of the link*. Both are needed; this ADR covers the second.

Scope note: in a multi-hop Grid (up to ~14 hops) the peer is the next hop, not necessarily the addressee. Peer authentication proves the next hop is the Station it claims to be. Routing decides whether that Station should get the item.

## Options

| | A. Signed challenge only | B. Authenticated key exchange, integrity on every message (recommended) | C. B plus link encryption |
|---|---|---|---|
| How | Each HELLO carries a fresh nonce; each side then sends an Ed25519 signature over both HELLOs | Noise-KK-style handshake: each side sends a fresh X25519 ephemeral key; both derive session keys from ephemeral and static keys; every later message carries a 16-byte Poly1305 tag | As B, but messages are also encrypted |
| Stops impostor | Yes | Yes | Yes |
| Stops injection / changed frames after the handshake | **No** (a relay-in-the-middle can pass the handshake through, then inject) | Yes | Yes |
| Messages readable on air | Yes | Yes (tag only, payload unchanged) | No (conflicts with ADR-009's cleartext framing) |
| Handshake bytes (both directions) | ~200 | ~100 | ~100 |
| Per-message bytes | 0 | 16 | 16 |
| Regulatory exposure | None new | None new: nothing is obscured | New: encrypts Band 0/1 frames, which may conflict with rules for some services and bands |

Option A is cheaper per frame but leaves the main attack open. Option C adds confidentiality the project already gets for personal traffic from sealing, and adds regulatory risk for the bands that must stay readable.

## Decision (proposed): option B

1. **Link key.** Each Station has a dedicated long-term X25519 **OCP link key**, separate from its sealing key and TLS keys (ADR-016 "one key, one job"). Its public half is added to the Station key record that the Server signs (ADR-016 §2), with key id, validity and serial like the other keys. Rotation follows ADR-016.
2. **Handshake: full Noise KK, no extra turnaround.** OCP 0.3 extends the HELLO with a 32-byte ephemeral X25519 public key and the sender's link-key id. The caller already knows the Station it is calling, and the responder learns the caller's claimed name and key id from the HELLO; both look up the peer's link key in their cached, Server-signed directory. Token list:
   - Prologue: the **caller's HELLO** (all fields except `e`). The responder's HELLO does not exist when message 1 is sent, so it cannot be prologue.
   - caller `-> e, es, ss` (in its HELLO). The OFFER in the same turnaround is mixed into the handshake hash and proven by the KK message-1 payload tag: an empty payload encrypted with the key from `es, ss`.
   - responder: its HELLO (all fields except `e`) is mixed into the handshake hash before `<- e, ee, se` (a documented extension of plain KK), so the transcript covers both HELLOs. Message 2 also carries its KK payload tag (empty payload, key after `ee, se`). Its CUSTODY / WANT are tagged with the `Split()` keys.
   - **The OFFER stays unverified until the caller's first message after `Split()` verifies.** A KK message-1 payload has no replay protection (Noise §7.7) and is open to key-compromise impersonation if the responder's static key leaks, so a recorded `HELLO, OFFER` replays and passes its tag. The responder may compute a WANT for it but records `authenticated` only after that later message verifies; a replayed session fails there. Before that message verifies, the responder makes no durable change for the OFFER; CUSTODY for items it already holds is allowed. Under `prefer`/`require` a zero-length item (ocp-draft §4.1 rule 5) is stored and settled in the final CUSTODY, not in the first reply.
   One session, one exchange (ADR-009). Fresh ephemerals on both sides give replay protection without clocks for every message except message 1. Holding the OFFER for one more turnaround instead was rejected: it costs seconds per session on HF.
3. **Message integrity.** After the handshake, Noise `Split()` gives each direction its own key. Every later OCP message carries a 16-byte ChaCha20-Poly1305 tag computed over the message as associated data, with an empty plaintext and that direction's counter as nonce. Messages stay readable on air. A message with a bad tag or an out-of-order counter ends the session with a new ERROR code. Nothing is retried within that session.
4. **Policy setting** `peer_auth = off | prefer | require` per deployment:
   - `off`: lab and simulator only.
   - `prefer`: authenticate when both sides support 0.3; otherwise run a 0.2 session and mark the peer unauthenticated. Only lab mail.
   - `require`: refuse any session that does not authenticate (ERROR, close). **Required before any non-lab mail moves over OCP.**
   - Downgrade: HELLOs are not authenticated before the handshake, so an active relay can strip 0.3 from **both** HELLOs and both sides see a valid 0.2 session. Stripping it from one HELLO is caught, because the version is negotiated from both lists. **Key-pinned refusal (owner-confirmed Q40, 2026-12-12; see below):** under `prefer`, a Station that lists 0.3 and holds a valid link key for the peer refuses any session negotiated below 0.3, on every band, just as `require` refuses it. Only a peer it holds no key for still gets a 0.2 session, run unauthenticated. This is why `prefer` stays lab-only. `require` prevents a downgrade for every peer. If both HELLOs list 0.3 and one side omits the ephemeral or fails the check, the session ends under `prefer` and `require`. Under `off` a Station sends no ephemeral and runs no check.
5. **Unknown or expired peer key.** With `require`, the session ends with an "unknown peer key" error and the item stays queued. Mail is delayed, never handed to an unverified Station (same rule as ADR-016 §3 for sealing).
6. **Evidence wording (ADR-005).** Custody records gain `peer_auth: authenticated(key id) | unauthenticated`. Status text says "custody accepted by WKRP (authenticated)" or "custody accepted by a peer claiming WKRP (not authenticated)". The trail never states a verified party it did not verify.
7. **Key directory before the Server.** Until Server work resumes, Stations load link keys from the same static lab key directory that Q17 proposes for sealing keys. One lab directory format serves both. The Server-signed directory replaces it later with no wire change.
8. **Versioning.** The HELLO extension is a wire change: OCP 0.3 (ADR-021). A 0.3 Station still talks 0.2 to a 0.2 peer only under `prefer` or `off`.

## Byte cost on HF

Handshake: about 50 extra bytes per side (32-byte ephemeral, key id, 16-byte proof tag). Per OCP message: 16 bytes. At 300 bit/s the handshake adds under 3 s per session. A 38 KB item in 8 KiB ITEM messages (the Rust maximum) adds about 80 bytes (0.2 %); in 1 KB messages, about 600 bytes (1.6 %, the ceiling). Small control messages (WANT, CUSTODY, PROGRESS) carry proportionally more. The S0 simulator measures the real cost before the default changes to `require`.

## Consequences

- Station key records gain one key. The lab key directory gains one field.
- The OCP crate gains a small handshake and a per-message tag. Libraries come from ADR-022's list (`x25519-dalek`, `chacha20poly1305`, a BLAKE2s or SHA-256 hash). No new crypto family.
- Gateway mode: the gateway authenticates its RF peers this way. Its Internet leg to the Server stays mutual TLS (ADR-023, ADR-025).
- Not covered: **broadcast** (owner put broadcast for Bands 0, 1 and 3 into OCP 0.3 on 2026-12-08). A pairwise tag cannot authenticate one-to-many traffic; broadcast authentication (for example an Ed25519 signature per broadcast object) is decided with the 0.3 broadcast design.
- Not covered: traffic analysis (who talks to whom is visible on air), and denial of service by jamming. Neither can be solved at this layer.

## Owner-confirmed follow-ups

- **Q40, 2026-12-12 (option B): key-pinned refusal under `prefer`.** A Station that lists 0.3 and holds a valid (unexpired) link key for the peer refuses any session negotiated below 0.3, on every band. It answers as `require` does: `ERROR 1`, nothing moves, and items stay queued. The caller knows the peer it called. The responder knows the station its HELLO names, which `oceanmail-ocp station` binds to the caller's callsign. A peer with no key held, or only an expired one (expired = unknown, §5), still gets an unauthenticated 0.2 session under `prefer`. A Station that does not list 0.3 itself (no keys, `peer_auth = off`, or a version cap below 0.3) is unaffected. The refusing Station's own report and log name the key file, so a stale key left for a peer that was rolled back can be found. The reason sent on the wire is generic (`peer_auth prefer: peer must authenticate (0.3)`), so an unauthenticated peer cannot learn whether a key is held for a callsign (oceanmail-station #397). Source: the brief on oceanmail-station #375 (options A to D); owner answer recorded on squad-ops #2, text in [`docs/history/squad-ops-record.md`](../history/squad-ops-record.md) R10 (Primary, 17:44Z). Implementation: an oceanmail-station follow-up to #375.

## Owner question (Q23)

Accept option B (authenticated handshake plus a 16-byte integrity tag on every message, messages stay readable on air), with `require` mandatory before any non-lab mail moves over OCP? Alternatives: A (cheaper, leaves injection open) or C (adds link encryption and regulatory risk).

Analogy: today a boat answering the radio just says its name. Under option B it answers with a code only the real boat can produce, and every sentence after that carries a short checksum that only the two boats can compute. Anyone can still listen, but nobody can pretend to be either boat or slip words into the conversation.

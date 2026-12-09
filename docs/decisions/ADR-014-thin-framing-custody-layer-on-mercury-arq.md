# ADR-014 — OCP: thin OceanMail framing and custody layer on Mercury's ARQ

- Status: **ACCEPTED** 2026-12-06 by the owner: "we are going with OCP, we can re-evaluate options later if OCP doesn't work." Prototype authorized 2026-12-05. See "Acceptance (2026-12-06)".
- Working title: **OCP** (owner, 2026-12-05). Expansion "OceanMail Custody Protocol" (owner: "for now", 2026-12-05). The owner may use OCP as a full revamp of BEMPIC; see "Relation to BEMPIC".
- Date: 2026-12-05
- Amended by [ADR-025](ADR-025-ocp-scope-rf-only-and-encrypted-gateway-server-leg.md) (2026-12-08): OCP is Station-to-Station over any RF link, not HF-only; the Server never speaks OCP.
- Author: Claude (primary programmer)
- Amends if accepted: ADR-002 baseline diagram (adds a candidate path beside HERMES UUCP); does not supersede ADR-002, ADR-005 or ADR-009.
- Related: `oceanmail-research` `transport-measurement-2026-12-04/MEASUREMENT-PLAN.md` (arms C4/E5), ADR-004, ADR-005, ADR-008, ADR-009, ADR-010, ADR-012 (proposed).

## Acceptance (2026-12-06)

The owner chose OCP as OceanMail's transport layer on Mercury's ARQ. What this changes and what it does not:

- **Direction is set.** OCP is the transport OceanMail builds toward. UUCP+HERMES (C1), NNCP and BEMPIC are no longer competing candidates; alternatives are re-evaluated only if OCP does not work in practice.
- **The 25% bar no longer gates adoption.** It stays a measurement target and a "does OCP work" signal. The open question of which channel mix its median is taken over is now a measurement note, not a blocker.
- **C1 stays the running path** until an OCP implementation in the Station is built, tested and switched on. Nothing in today's mail path changes by this acceptance.
- **UUCP and NNCP dropped (owner, 2026-12-07):** "we are dropping UUCP and NNCP and we are going forward with OCP." No further development, measurement arms or pin work on UUCP or NNCP as OceanMail transports. The existing HERMES/UUCP lab path stays in the code only until OCP replaces it, then it is removed. Mercury stays.
- **Implementation home:** [ADR-020](ADR-020-rust-ocp-crate-in-station-repository.md) settles the Rust implementation home. Switching the running path to OCP remains separate. The owner also approved the band field in cleartext in HELLO (open question 3).
- **Evidence rule unchanged.** S0 numbers are simulator results only. On-air claims need S1/S2 measurements.

## Context

Today's 0.2 path is Postfix → HERMES uuxcomp → Taylor UUCP → HERMES uucpd/uuport → Mercury. It works, and it stays the yardstick and the working product path. It has three structural problems that the measurement plan turned into pass/fail gates:

1. **Native Windows/macOS.** Mercury builds natively on Linux, Windows and macOS. The glue above it (Postfix, Taylor UUCP, uucpd's System V shared memory and `fork`/`execv` of `uucico`) is Linux/Unix-only. A Station on a laptop launched as an app (ADR-010 alternative, owner 2026-12-04) cannot ship that glue natively.
2. **Two reliability layers.** Mercury already runs a full ARQ (acknowledged frames, retries, mode ladder). UUCP's `y` protocol then runs its own packets, checksums and timeouts on top. ADR-002 forbids OceanMail adding *another* such layer; it does not require keeping UUCP's.
3. **Evidence.** UUCP removes a job when the neighbour confirms the file. It does not tell the sender that the mail reached a mailbox, and HERMES's uux/crmail path reports nothing back. OceanMail's custody and receipt model (ADR-005) has to be built beside UUCP rather than with it.

NNCP was considered as the off-the-shelf replacement. It is ruled out as the single transport: it has no plaintext mode, so it cannot carry Bands 0, 1 and 3 (ADR-009), and S0 found its online protocol pads the first message of each side of every session (NNCP source `sp.go`, "to hide actual number of existing files"; about 32 KiB each way observed). Over simulated HF, with a lab patch for its hard-coded ping liveness, one session spent 658 s and 429 s of airtime on the handshake and still moved no mail. Details are in the S0 results report (`oceanmail-research` draft PR #3).

BEMPIC is a requirements plan, not code, and is the most expensive option to build (owner, 2026-12-05). The measurement plan therefore tests a minimal layer first and builds BEMPIC only if that minimal layer leaves a measured gap.

S0 (simulator only, `oceanmail-research` draft PR #3) puts numbers on the room for such a layer: on the mixed workload the bare Mercury link (one session, raw bytes) uses 63% less airtime per delivered KB than C1 on a good channel, 40% less on moderate and 16% less on poor. C1's extra cost is mostly UUCP's own login and handshake (~45 s per call per hop), not extra bytes. That floor is out of reach for any real layer, but it shows where OCP could save airtime and where it cannot.

Analogy: Mercury is a reliable courier van that already signs for every box it carries. UUCP is a second courier riding inside the van, re-signing for every box. The thin layer drops the second courier and keeps only a packing list and a custody receipt.

## Decision

OCP is built under these constraints. Items 1–6 bind the protocol. Item 7 was the evaluation gate when the ADR was proposed; since acceptance it is a measurement target, not an adoption gate:

1. **Placement.** The layer talks to Mercury's existing TCP TNC interface (control port + data port, the same interface HERMES uucpd and VARA/Pat clients use). No Mercury fork, no Mercury change. It sits in the Station's STORE/TRANSPORT side (ADR-004); GRID/CONTROL decides when to call whom.
2. **No second reliability protocol.** Inside a Mercury session the layer sends bytes and trusts Mercury's ARQ for in-session delivery and ordering. It has no packet retransmission, no fragmentation, no windowing and no timers of its own beyond session-level guard timeouts. This keeps ADR-002's "no second fragment/retransmission system" rule.
3. **What it adds, and only this:**
   - **Session hello** (one exchange): each side lists the protocol versions it supports and both use the **highest common version**; optional capabilities within a version are listed the same way (see "Relation to BEMPIC"). Then Station identities, the band this session serves (ADR-008), and the fixed Band 2 sealing setting. No negotiation of sealing: a mismatch ends the session (ADR-009, no downgrade).
   - **Offer/want** (one turnaround): the sender lists items by **content fingerprint** (a hash of the item as sent) with their size; the receiver answers which it wants and, for each partial item it already holds, the byte offset it has verified. This is the resume mechanism: resume by item and offset across sessions, not by retransmitting frames. The want message is a list of **byte ranges** per item; 0.1 only ever uses "from offset to end", so later versions can ask for arbitrary ranges without changing the message shape.
   - **Object stream:** wanted objects back to back, each with a small header (object id, offset, length, band, sealed flag).
   - **Custody records:** after each object (or batch) the receiver returns (object id, hash verified, durably stored). The sender records custody per ADR-005. Custody is "the next hop holds a verified durable copy", never "delivered".
   - **Destination receipts** are ordinary OceanMail objects (ADR-005) carried by the same layer; the layer itself never infers final delivery.
4. **Bands.** OCP framing is clear in all four bands. Public objects in Bands 0, 1 and 3 remain unencrypted. Personal Band 2 objects are sealed before framing and the deployed personal-traffic path refuses unsealed objects. The clear, nonpersonal framing does not reveal their content or private metadata.
5. **Multi-hop.** One Mercury session per hop. The layer has no routing and no hop limit; GRID/CONTROL supplies the next hop. Per-hop custody records plus end-to-end receipts are the whole multi-hop story. Object headers carry no growing per-hop wrapper.
6. **Platforms.** The production form, if ever accepted, is Rust in the Station using plain TCP sockets, so it is native on Linux, Windows, macOS and aarch64 with no Unix-only IPC. The S0 prototype may be Python, because airtime depends on protocol behaviour (bytes and turnarounds), not on implementation language; any production claim needs the Rust implementation measured again.
7. **Gate.** The prototype replaces nothing. It must clear the same owner-confirmed bars as BEMPIC (measurement plan §5.3) against C1 before any replacement ADR: ≥ 25% less airtime per delivered KB (median, mixed workload), no worse completion or evidence truthfulness, and ≥ 50% less resume waste or a needed capability C1 lacks. S0 results inform; the decision needs S2 (real links), as for BEMPIC.

## Consequences

- C1 (UUCP) remains the working path and the comparison yardstick until the Station's OCP implementation is switched on.
- **One Station product, gateway mode (owner 2026-12-05):** boat and shore gateway Stations are likely the same product, and a boat Station with intermittent Starlink or Wi-Fi should be able to switch into gateway mode. OCP needs only an ordered, reliable byte stream, so the same protocol can run over Mercury on HF and over plain TCP on an Internet link, with the same custody records on both. Today's C1 path would instead need two UUCP sessions at once, and HERMES `uucpd` ends every `uucico` on the host when an HF session breaks (found in S0), which would also cut the Internet session.
- A small protocol becomes OceanMail-owned code: hello, offer/want, object header, custody record. Its wire format is specified in `docs/specifications/ocp-draft.md` (draft, versioned).
- Postfix and uuxcomp are not part of this path. Compression moves into the Station before sealing (ADR-009 already allows preparing content before encryption).
- Follow-up (owner 2026-12-07, project #38): the item is a full OMail object, unpacked and delivered by a Station OMail object store; Postfix serves local submission only. Until that store exists, the lab path hands a mail-shaped item to local mail delivery. See "Open questions for the owner", item 6.
- Comparing C4 with C3 later shows whether BEMPIC's extra machinery (difference discovery beneath the manifest, its own resume) earns its keep over a minimal layer.
- Before acceptance this line read: if the layer cannot clear the 25% bar, the ADR is withdrawn rather than the bar moved. Since acceptance (2026-12-06) the bar is a measurement target. S0 shows it out of reach on the poor profile (floor only 16% below C1) and in reach on good/moderate; which channel mix the median uses is recorded as a measurement note. Alternatives are reopened only if OCP does not work.

## Owner-agreed design constraints (2026-12-05)

Agreed by the owner for OCP from the first version, so later BEMPIC-style work extends it instead of replacing it. Naming (owner 2026-12-05): the prototype is **OCP 0.1**, not "v1"; 0.x versions are prototypes and 1.0 is reserved for the first version the owner declares finished.

1. **Version negotiation in the hello:** both sides list supported versions; the session runs at the highest common one. No version or capability can change Band 2 sealing (ADR-009).
2. **Items identified by content fingerprint** on the wire. The OMail logical identity (ADR-005) travels inside the item, sealed where Band 2 sealing applies.
3. **Offer/want shaped for byte ranges from the start.** The first version asks for whole items or "from offset to end"; difference discovery in a later versions can ask for any ranges in the same message shape.
4. **Difference discovery only where measurement justifies it**, as a later version, against the same §5.3 bars.

## Relation to BEMPIC

OCP is meant as the base layer that a BEMPIC revival would build on, not a competitor to it. **Owner decision 2026-12-05:** BEMPIC is no longer a separate protocol track. Its requirements become candidate OCP features (later versions), and measurement arms C3/E4 become "OCP + difference discovery". As it matures, OCP may be renamed BEMPIC, or become an integral layer inside a later BEMPIC; the owner leaves that open (2026-12-05).

- **Versioned through the hello.** Both sides settle on the highest common version. BEMPIC-style machinery (difference discovery beneath the manifest, catalog exchange, richer receipts) would arrive as later versions or as optional capabilities. A peer that only speaks the first version still gets the base offer/want, item stream and custody records; byte-range wants already fit the first version's message shape.
- **What a capability may never change:** sealing. Band 2 sealing for personal traffic is mandatory under ADR-009. The hello can report it and end the session on a mismatch, but no capability or version can switch it off, and no fallback to clear exists.
- **Build order unchanged.** The base layer is built and measured first. A difference-discovery capability is designed and built only if measurement shows a gap that it would close, against the same §5.3 bars. That keeps BEMPIC's requirements plan as the source for what such capabilities should do, without building it up front.
- **Naming.** BEMPIC's frozen requirements are carried forward as OCP capability candidates. The archived BEMPIC repositories stay read-only. The OCP name is a working title. Either way the rules above hold: a BEMPIC built on top would run OCP as its custody layer rather than replace it.

Analogy: OCP is the van's packing list and signature sheet. BEMPIC's extras would be an optional checklist page for spotting what the receiver already has, added later to the same sheet, never a second van.

## Alternatives considered

| Option | Why not chosen as the next step |
|---|---|
| Keep C1 unchanged | Fails the native Windows/macOS gate as shipped; stays the yardstick. |
| NNCP | No plaintext mode (cannot carry Bands 0/1/3); per-session ~64 KiB padding per side; onion wrapper adds a fixed overhead per hop that the first hop carries in full. Band 2 only, plus a second transport. |
| BEMPIC as a separate protocol | Dropped by the owner 2026-12-05. Its useful parts become OCP features instead (see above), built only if a measured gap needs them. |
| Port Taylor UUCP + uucpd to Windows/macOS | Keeps the double reliability layer and the evidence gap; large porting surface in C with Unix IPC. |

## Open questions for the owner

1. ~~Authorization for an evaluation prototype~~ — owner 2026-12-05: "you are authorized to author OCP prototype." Wire format draft: `docs/specifications/ocp-draft.md`.
2. ~~Object identity~~ — settled 2026-12-05: content fingerprint on the wire, logical id inside the item.
3. ~~Band in the clear hello~~ — owner 2026-12-06: yes. The hello carries the session's band in the clear (band membership is visible on air anyway from ADR-008 window timing). OCP 0.1 already does this (`ocp-draft.md`, HELLO `band`).
4. ~~Name~~ — owner 2026-12-05: OCP = "OceanMail Custody Protocol", for now.
5. ~~OCP as BEMPIC's successor~~ — owner 2026-12-05: yes. See "Relation to BEMPIC".
6. ~~What an item is, and how custody is handed to mail delivery~~ — owner 2026-12-07 on project #38: an item is a full OMail object and a Station OMail object store owns unpacking and delivery (option B), staged in the lab through a mail-shaped item handed to local mail delivery (option C). Recorded in `DECISIONS.md` (2026-12-07, "OCP custody hand-off to mail delivery"). The object format and the object store are still to be designed.

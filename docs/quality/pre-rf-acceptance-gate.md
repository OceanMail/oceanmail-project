# Station pre-RF acceptance gate

Status: **DRAFT** (Helios, 2026-12-09), for Primary's sign-off. Project issue [#96](https://github.com/OceanMail/oceanmail-project/issues/96).
Owner decisions: reconciled with [`OWNER_DECISIONS.md`](https://github.com/OceanMail/oceanmail-project/blob/docs/squad-pilot/experiments/squad/OWNER_DECISIONS.md) at `docs/squad-pilot` `16b2c7c`. Decided: Q17, Q22 (2026-12-09 06:43Z: the OMail object spec merges as PROPOSED; sub-decisions recorded in the spec as D4), Q23, Q24, Q25, and the owner's Wharf decisions of 2026-12-09 (register rows "OMail recipients", "OMail Wharf" and "Wharf relay retention"; applied in the OMail object spec as D1, D2 and D3, project PR #74 at `a4ccd44`). Evidence statuses are from `bf3ec31`. Since then AUTH-3 moved from Blocked to Absent because its blocker cleared, STO-4 and GRID-6 follow the Wharf decisions, and GRID-7, OCP-13 and STO-7 are new.

**Terminology.** **Wharf** is the OceanMail service that talks to Stations (owner, "OMail Wharf"). This gate says Wharf for that role and Server for the codebase (`oceanmail-server`) and in ADR references written before the decision.
Owner directive: 2026-12-08, relayed on [#66](https://github.com/OceanMail/oceanmail-project/issues/66) at 02:23Z ("feature-complete Station before RF qualification").
Bases: Station `main` [`bf3ec31`](https://github.com/OceanMail/oceanmail-station/tree/bf3ec31), project `main` `9b7e4fa`. Inputs: Station gap analysis [station #105](https://github.com/OceanMail/oceanmail-station/issues/105) and its owner answers, the OCP 0.3 brief on [research #13](https://github.com/OceanMail/oceanmail-research/issues/13) (C1–C8, B1–B11), and ADR-026 (owner Q23 = option B; ACCEPTED, merged from [PR #92](https://github.com/OceanMail/oceanmail-project/pull/92) as `2bec99d`).

> **Passing this gate does not establish RF readiness.** It shows that the Station software is complete against its accepted requirements, as far as tests without a radio can show. Physical-radio testing is a later qualification phase (Phase 5), and it stays under the existing authorization hold. No row below may be quoted as on-air, bench-RF or field evidence.

## 1. How to read this gate

Each row is one requirement. It has a measurable criterion, the evidence class that can satisfy it, today's status with a pointer, and the gap. The gate passes when every row in scope is **Met** on one Station commit, with the evidence linked from the row.

**Evidence classes** (lowest that counts; a higher class also counts):

| Class | Meaning | Where it runs today |
|---|---|---|
| **U**, unit | Deterministic test of one crate or module, no Mercury | `cargo test` in `ocp-rust.yml`, `rust-quality.yml`, `rust-cross-arch.yml` |
| **I**, integration | Two or more real Station processes, real Postfix/Dovecot where relevant, Mercury over a lab audio loop or loopsim, no channel model | `station-debs.yml` (`phase4i`: two packaged Stations exchange mail over OCP on amd64 and arm64), `phase4j-auth.yml`, `tests/` |
| **S0**, simulator | Pinned Mercury under the S0 channel model (Watterson fading, AWGN, blackouts, multi-node links) | `lab/s0-sim/`, `s0-sim.yml` (PR smoke; dispatch jobs for the rest). Every result carries `"evidence_level": "SIMULATOR"` |
| **RF** | Real radios | **Not part of this gate.** Listed only where a later RF check is already known to be needed |

**Status values:** **Met** (evidence exists and is linked) · **Partial** (some of the criterion is met; the gap says what is missing) · **Absent** · **Deferred** (the owner deferred it; outside this gate until the owner brings it back) · **Blocked** (waits for an owner decision or for prerequisite work named in the row, such as the Server key directory).

**Scope rule.** A Deferred or Blocked row does not stop the gate from passing, but it is listed in the gate report, so nobody reads a pass as "complete" for that capability. Section 6 asks the owner to confirm this reading.

## 2. Simulator conditions (applies to every S0 row)

The directive asks for constrained bandwidth, latency, loss, interruptions and channel variability. A row marked S0 passes only under the conditions it names from this table, each run with at least 5 seeds unless the row says otherwise. Every condition below is exercised by at least one row. **SIM-1 to SIM-5 are gate prerequisites:** the gate cannot pass until each is built and every row that names it has run under it.

| Condition | How S0 produces it today | Gap |
|---|---|---|
| Constrained bandwidth | Mercury's own modes on the pin; profiles `good` (15 dB), `moderate` (8 dB), `poor` (3 dB), and `--snr-db` sweeps below `poor` ([s0-sim README](https://github.com/OceanMail/oceanmail-station/blob/bf3ec31/lab/s0-sim/README.md)) | None for HF. ADR-007 Tier 0–1 rates (below 0.3 kbps) need a named profile: **SIM-1** |
| Latency and turnaround | Mercury ARQ turnaround inside the virtual clock; no added path latency | No knob for extra one-way delay (for example a split-site IP leg, ADR-012 R4): **SIM-2** |
| Loss | Watterson multipath, Doppler and AWGN per direction, independent fading seeds | None |
| Interruptions | `blackout <link\|all> <seconds>` on the sim control socket; forced-drop jobs `c4-drops` and `c4-v02` | Blackouts are scripted at fixed times. Random drop schedules per seed: **SIM-3** |
| Channel variability | One profile per run | No profile change during a run (fade from `good` to `poor` and back): **SIM-4** |
| Contention | `arm_calls.py contention`, hidden and audible boats | None for this gate |
| Repeatability | Fixed seeds; `late_blocks` and `max_late_ms` recorded | A run with `late_blocks > 0` must be discarded by the summariser, not just reported: **SIM-5** |

## 3. Capability rows

Source abbreviations: ADR-nnn = `docs/decisions/` in this repository; `ocp-draft` = [`docs/specifications/ocp-draft.md`](../specifications/ocp-draft.md). Station paths are at `bf3ec31`.

### 3.1 OCP custody and resume

| ID | Requirement (source) | Criterion | Class | Status | Gap / tracking |
|---|---|---|---|---|---|
| OCP-1 | Custody only after a durable, verified store (ocp-draft §4; ADR-005 §1) | Responder reports CUSTODY 0 only for items fsynced, fingerprint-verified and renamed into place; a kill at every step leaves no CUSTODY 0 for an incomplete item | U | **Partial**: durable store and randomised damage tested (`ocp/src/store.rs`, `ocp/src/robustness.rs`); no crash-point test | Kill-at-every-step test: **G-1** (new) |
| OCP-2 | Resume from stored offset (ocp-draft §4, §7.4) | After a cut at every frame boundary, the next session sends only bytes not held; re-sent payload bytes = 0 | U, S0 | **Partial**: streaming resume implemented; cut-at-every-boundary test open; S0 resume metric does not count re-sent bytes | station [#157](https://github.com/OceanMail/oceanmail-station/issues/157), [#185](https://github.com/OceanMail/oceanmail-station/issues/185), [#114](https://github.com/OceanMail/oceanmail-station/issues/114) |
| OCP-3 | Resume under a real channel (ocp-draft §4; directive "interruptions", "channel variability") | (a) S0 `poor`, `attach` workload, 2 blackouts per run, 10 seeds: 100% of items reach CUSTODY 0 within 3 sessions, fingerprint unchanged, re-sent bytes ≤ 1 ITEM message per drop. (b) Same workload with the profile changing `good` → `poor` → `good` within each run, 5 seeds: same thresholds, and no session ends on a guard timeout while frames are still arriving | S0 | **Partial**: `c4-v02` runs forced drops; no pass threshold is defined; no in-run profile change | Thresholds and a scheduled run: [#121](https://github.com/OceanMail/oceanmail-station/issues/121), **SIM-3**, **SIM-4** |
| OCP-4 | Receiver rules 1–9 (ocp-draft §4.1) | One test per rule, both directions in 0.2 | U | **Partial**: 0.1 conformance cases mirror the Python prototype (`ocp/src/conformance.rs`); 0.2 cases open | [#156](https://github.com/OceanMail/oceanmail-station/issues/156), [#152](https://github.com/OceanMail/oceanmail-station/issues/152) |
| OCP-5 | 0.2 two-way exchange and PROGRESS (ocp-draft §7; directive "latency") | Two-way session completes in five turnarounds; PROGRESS refreshes the guard and never causes a resend. Also in S0 `moderate` with 2 s and 10 s added one-way delay, 5 seeds each: the session completes, no guard expiry, re-sent payload bytes = 0 | U, S0 | **Partial**: implemented; S0 `c4-v02` two-way runs; PROGRESS conformance open; no delay runs | [#156](https://github.com/OceanMail/oceanmail-station/issues/156), **SIM-2** |
| OCP-6 | Version fallback (ADR-021; ocp-draft §7) | 0.2 Station with a 0.1-only peer runs 0.1; Rust responder keeps a Python partial | I | **Partial** (`tests/ocp_python_interop.rs`) | [#186](https://github.com/OceanMail/oceanmail-station/issues/186) |
| OCP-7 | Inbound bounds (ocp-draft §4.1 rule 9; station #105 row 1) | Item over `--max-item-bytes` gets CUSTODY 2; per-peer and total spool limits refuse with CUSTODY 2; oversize local mail bounces at enqueue | U, I | **Partial**: per-item limit exists (`src/bin/oceanmail-ocp.rs` L30, L57); spool quotas and enqueue bounce open | [#124](https://github.com/OceanMail/oceanmail-station/issues/124)/[#187](https://github.com/OceanMail/oceanmail-station/issues/187) (duplicates, see §5), [#135](https://github.com/OceanMail/oceanmail-station/issues/135) |
| OCP-8 | Hostile input never crashes the decoder (research #13 B8; threat model item 4) | Fuzz the frame decoder, session parser and mail-item parser for ≥ 1 hour each, no crash; corpus kept in the repo | U (fuzz) | **Absent** | [#119](https://github.com/OceanMail/oceanmail-station/issues/119), [#129](https://github.com/OceanMail/oceanmail-station/issues/129) |
| OCP-9 | Postfix hand-off evidence (ADR-005 §1) | Set-aside, failed and in-doubt hand-offs are recorded, and no record claims delivery that Postfix did not accept | U, I | **Partial** | PR [#189](https://github.com/OceanMail/oceanmail-station/pull/189) (#123), [#113](https://github.com/OceanMail/oceanmail-station/issues/113) |
| OCP-10 | Selective want, approve before transit (ocp-draft §7.2; owner, station #105 row 8 → #118) | Only approved items are wanted; an unapproved item stays offered and gets no CUSTODY | U, I | **Partial**: approval states exist (`src/delivery_approval.rs`), not wired to want selection | [#169](https://github.com/OceanMail/oceanmail-station/issues/169), [#170](https://github.com/OceanMail/oceanmail-station/issues/170) |
| OCP-11 | Inbound delivery policy before Postfix (threat model item 3) | Mail outside the accepted recipient and sender policy is set aside with a record, never handed to Postfix. The same policy must hold on the object-store path (OCP-13) | U, I | **Absent** | [#134](https://github.com/OceanMail/oceanmail-station/issues/134) |
| OCP-12 | Daemon lifecycle (packaging) | SIGTERM ends within the guard with no partial custody; stale enqueue temp files removed at start; effective config logged | I | **Absent** | [#130](https://github.com/OceanMail/oceanmail-station/issues/130), [#131](https://github.com/OceanMail/oceanmail-station/issues/131), [#132](https://github.com/OceanMail/oceanmail-station/issues/132) |
| OCP-13 | Target delivery path: the Station OMail object store (`DECISIONS.md` 2026-12-07, "option B is the target"; ADR-014; OMail object spec) | An inbound full OMail object is verified, unpacked and delivered to the recipient's mailbox by the Station object store, with its own delivery evidence; Postfix is used only for local submission. The `OCEANMAIL-MAIL 1` hand-off to Postfix is lab staging (option C): rows that test it (OCP-9, OCP-11, STO-6) stay as regression evidence and never count as feature completeness for delivery | U, I | **Absent**: inbound delivery is the staging Postfix hand-off (`docs/OCP_RUST.md`) | **G-14** (new); object format is project PR #74 |

### 3.2 Compression (OCP 0.3, required; owner 2026-12-08)

The ruling on [station #111](https://github.com/OceanMail/oceanmail-station/issues/111) fixes the shape: `OCEANMAIL-MAIL 2`, xz 9e, end to end inside the item, no wire change. Today items are `OCEANMAIL-MAIL 1`, uncompressed (`src/bin/oceanmail-ocp.rs` L697).

| ID | Criterion (source: research #13 §6) | Class | Status | Gap |
|---|---|---|---|---|
| CMP-1 | C1 byte-exact round trip on all of `s0-corpus-1` plus empty, 1-byte and incompressible items | U | **Absent** | #111 |
| CMP-2 | C2 size within 105% of `corpus.uuxcomp_like()` on small and medium; attach never above raw + 16 B | U | **Absent** | #111 |
| CMP-3 | C3 compression before sealing on Band 2 | U | **Blocked**: sealing waits for the server #21 key directory (§3.3 AUTH-4). Re-scope to "compression is inside the item, never on the wire" until then | #111 |
| CMP-4 | C4 resume with compression on: drop mid-item, resume from offset, fingerprint unchanged; output deterministic | S0 | **Absent** | #111, then a `c4-v02` variant |
| CMP-5 | C5 a 1-format peer gets raw items; an unknown format is refused with an explicit error | I | **Absent** | #111 (with no wire change this is an item-format check, not a HELLO check) |
| CMP-6 | C6 decompressed size over `max_item_bytes` or over the declared size: rejected, no custody, no hand-off | U | **Absent** | #111 |
| CMP-7 | C7 mean item bytes drop ≥ 30% on c1-moderate small and medium, 5 seeds | S0 | **Absent** | after #111 |
| CMP-8 | C8 builds and tests on Linux, Windows and macOS (ADR-012) | CI | **Partial**: Linux amd64/arm64 only | **G-2** (new): no Windows/macOS CI for the crate. The native Station path is TRN-6 |

### 3.3 Authentication and encryption

| ID | Requirement (source) | Criterion | Class | Status | Gap / tracking |
|---|---|---|---|---|---|
| AUTH-1 | LAN API authentication: pairing, device tokens, TLS listener, account grants (ADR-013 slices 1–3b) | Existing `phase4j-auth.yml` and `tests/device_pairing.rs`, `tests/lan_tls.rs` pass | U, I | **Met** (#42, #43, #44, #52) | Hardening: PR [#191](https://github.com/OceanMail/oceanmail-station/pull/191), [#192](https://github.com/OceanMail/oceanmail-station/issues/192), [#53](https://github.com/OceanMail/oceanmail-station/issues/53) |
| AUTH-2 | SMTP submission with required AUTH, packaged (Station CURRENT_STATUS "Remaining" 1) | A packaged Station refuses unauthenticated submission and binds the sender to the account grant | I | **Absent** | **G-3** (new) |
| AUTH-3 | OCP peer authentication (ADR-026, ACCEPTED; owner Q23 = option B) | Handshake vectors match a reference Noise implementation; impostor, injected, altered and replayed messages each end the session; `require` refuses a 0.2 or unauthenticated peer; custody records carry `peer_auth` | U, I, S0 | **Absent**: ADR-026 merged (`2bec99d`); no implementation | **G-12** (new): implementation issue plus an S0 cost run (ADR-026 "S0 measures the real cost") |
| AUTH-4 | Band 2 sealing (ADR-009, ADR-022; ocp-draft §4.1 rule 8) | Sealed round trip against the Server-signed key directory (server #21); a sealing deployment refuses unsealed Band 2 with CUSTODY 2 | U, I | **Blocked**: waits for the server #21 implementation (Station key directory). Q17: sealing uses the Server key directory. The [server #20](https://github.com/OceanMail/oceanmail-server/issues/20) report is [approved by Primary](https://github.com/OceanMail/oceanmail-server/issues/20#issuecomment-7541778968). Q25 (2026-12-09) lets the directory signing key sit on Server disk as an interim, lab-only measure; there is no production Server until HSM key custody is decided. **Limit:** this row's evidence comes from a lab Server, so a pass here does not show production sealing. The session check exists; no sealing code | server #21, then a Station sealing issue |
| AUTH-5 | Encryption at rest and per-user key separation (ADR-009; `PHASE4_STORAGE_SECURITY.md`) | No production private state or credential is stored in plaintext; Station Admin cannot read another user's content keys | U, I | **Absent** | [#12](https://github.com/OceanMail/oceanmail-station/issues/12); needs an identity/storage slice decision (`station-client-implementation-gates.md`) |
| AUTH-6 | Lab credentials are never honoured outside lab mode (threat model item 6) | Packaging test fails if the lab bearer file is honoured with lab mode off | I | **Absent** | [#188](https://github.com/OceanMail/oceanmail-station/issues/188) |
| AUTH-7 | Broadcast object authenticity (research #13 B6) | Unsigned, tampered or stale Band 1/3 objects rejected | U, S0 | **Blocked**: Q24 decided; waits for the broadcast design after the RaptorQ patent register ([project #97](https://github.com/OceanMail/oceanmail-project/issues/97)) | TRN-4 |

### 3.4 Persistent storage and recovery

| ID | Requirement (source) | Criterion | Class | Status | Gap / tracking |
|---|---|---|---|---|---|
| STO-1 | Durable OCP store (ocp-draft §4) | Every write fsynced; item renamed into place and directory fsynced before CUSTODY 0 | U | **Met** (`ocp/src/store.rs`) | Crash-point coverage is OCP-1 |
| STO-2 | Restart-durable scheduler state with no minted allowance (ADR-008 acceptance; ADR-007) | A restart through the stores restores fairness and backoff and credits no downtime | U | **Partial**: `src/scheduler_store.rs` exists; harness test open; daemon does not use it | [#180](https://github.com/OceanMail/oceanmail-station/issues/180), [#18](https://github.com/OceanMail/oceanmail-station/issues/18) |
| STO-3 | Station database schema versioning | Database records a schema version; an unknown newer version refuses to start | U | **Absent** | [#143](https://github.com/OceanMail/oceanmail-station/issues/143) |
| STO-4 | Wharf-bound relay retention (owner "Wharf relay retention", 2026-12-09; OMail object spec D3; replaces the ADR-015 Q16 7-day and 30-day defaults for this flow) | (a) A confirmed full onward hand-off is logged as handed off, still awaiting Wharf confirmation. (b) Wharf confirmation (the `wharf_stored` receipt, GRID-6) deletes the relay's stored copy at once. (c) Without confirmation, the relay looks for a new route to a gateway and retries every 12 h for 3 days, then deletes the stored copy and keeps the log. (d) On the next Wharf contact it sends mail still pending and reconciles its manifest, reporting incomplete items, items deleted for lack of confirmation and items confirmed at the Wharf; confirmed entries leave the active manifest. (e) A full relay buffer holding mail younger than 12 h refuses new mail (CUSTODY 2) until space clears. There is no serverless mail through v1.0 (owner "OMail Wharf"), so every relayed Station-originated item is Wharf-bound | U, I | **Absent** (ocp-draft §5: no retention or expiry step in the OCP path) | [#117](https://github.com/OceanMail/oceanmail-station/issues/117), to be reconciled with these rules (ASSIGNMENTS.md); confirmation format is GRID-6 |
| STO-5 | ADR-015 departure and purge | Departure set/cancel, pre-purge warning, grant purge at end of grace, refuse new outbound from a departed account, return before purge | U, I | **Partial** (admin slice in `DEVICE_PAIRING.md`) | [#137](https://github.com/OceanMail/oceanmail-station/issues/137)–[#140](https://github.com/OceanMail/oceanmail-station/issues/140), [#173](https://github.com/OceanMail/oceanmail-station/issues/173) |
| STO-6 | Power-loss recovery of the whole Station (ADR-010) | Kill -9 of every Station service during a two-way session, then restart: no lost item, no duplicate hand-off to Postfix, no false custody; the queue resumes | I | **Absent** | **G-4** (new) |
| STO-7 | Mail storage priority and expiry (owner Q22 sub-point 3, 2026-12-09; OMail object spec §7) | (a) Local mail always has drive-space priority; relay mail is held in a capped share and can't crowd out local mail. (b) Mail space is sized at about 2× a month's sendable volume and the relay cap at about 1× or 0.5× that (spec OPEN-12 (d): setting or fixed value). (c) Local mail never expires; only relayed mail expires (STO-4). (d) Local mail that has left the Station is expunged only after a `wharf_stored` or `destination_station_stored` receipt | U, I | **Absent** | **G-15** (new), with [#117](https://github.com/OceanMail/oceanmail-station/issues/117) |

### 3.5 Scheduling and resource accounting

| ID | Requirement (source) | Criterion | Class | Status | Gap / tracking |
|---|---|---|---|---|---|
| SCH-1 | Band 0–3 classification (ADR-008 acceptance 1) | Every traffic type maps to its band | U | **Met** in the library (`src/classify.rs`); not used by the daemon | SCH-5 |
| SCH-2 | Leases, admission, backoff, Band 2 fairness (ADR-008 acceptance 2–5) | Existing harness traces pass, and the same rules hold when driven by the daemon | U, then I | **Partial**: library and harness only (`src/lease.rs`, `src/route_admission.rs`, `src/band2_fairness.rs`, `src/scheduling_harness.rs`) | SCH-5 |
| SCH-3 | ADR-007 capacity tiers drive selection and cost | Tier from measured rate selects eligible work per ADR-007; Tier 0 keeps Emergency, receipts and control | U, S0 | **Partial**: `src/capacity_tier.rs` exists, not applied | [#178](https://github.com/OceanMail/oceanmail-station/issues/178), [#19](https://github.com/OceanMail/oceanmail-station/issues/19), **SIM-1** |
| SCH-4 | Rendezvous windows gate call attempts (ADR-012, ADR-008 channel behavior) | No call attempt outside an attended window | U | **Partial**: `src/rendezvous.rs` exists | [#179](https://github.com/OceanMail/oceanmail-station/issues/179) |
| SCH-5 | Scheduler drives the daemon (ADR-008 acceptance 8; station #21) | `oceanmail-ocp station` calls peers only when the scheduler grants a lease; interrupt and resume keep accounting truthful | U, I, S0 | **Absent** in the daemon | [#21](https://github.com/OceanMail/oceanmail-station/issues/21), brief [#182](https://github.com/OceanMail/oceanmail-station/issues/182), PR [#190](https://github.com/OceanMail/oceanmail-station/pull/190) (#160) |
| SCH-6 | Band 0 Emergency preemption and single-radio discovery (ADR-008 Band 0, "Channel behavior", acceptance 7) | (a) **Discovery:** a single-radio Station busy in a directed exchange or broadcast on another channel takes bounded listening/check-in opportunities on the rendezvous channel. In an S0 run with no radio, an Emergency announcement sent on the rendezvous channel while the receiver is occupied elsewhere is discovered within a stated bound; the test sends the announcement over the air in the simulator and does not inject the event into the Station. (b) **Preemption:** once the event is known, the Station stops the ARQ session or announced broadcast within a stated bound (research #13 B9: one frame + 5 s). (c) The time from announcement through discovery to preemption is measured and reported as one bound (value set by Primary) | U, S0 | **Absent** | [#17](https://github.com/OceanMail/oceanmail-station/issues/17), [#20](https://github.com/OceanMail/oceanmail-station/issues/20) (design) |
| SCH-7 | Contention: many boats, one shore Station | In S0 `contention`, 4 hidden boats in a 300 s window: all complete within N windows, wasted airtime reported (threshold set by Primary) | S0 | **Partial**: harness exists; results not summarised; no threshold | [#184](https://github.com/OceanMail/oceanmail-station/issues/184) |
| SCH-8 | Grid accounting and metering (`grid-accounting-metering-and-service-policy.md`; Station `GRID_ACCOUNTING_METERING.md`) | Station counts account bytes and airtime per session; unknown allowance blocks new spend and never mints credit | U, I | **Absent** in the daemon; balances are Server-authoritative | **G-5** (new) for local metering; balance sync is INT-4 |
| SCH-9 | Per-item band and window scheduling (ADR-008, ADR-014) | — | — | **Deferred** (owner Q19, 2026-12-08: one band per Station) | — |

### 3.6 Grid routing, relay and gateway

| ID | Requirement (source) | Criterion | Class | Status | Gap / tracking |
|---|---|---|---|---|---|
| GRID-1 | Relay store-and-forward, copy kept (ocp-draft §5) | Item crosses a 3-hop S0 chain unchanged; every relay keeps its copy; custody per hop | U, S0 | **Partial**: relay mode `--from-store` (`src/bin/oceanmail-ocp.rs` L307); S0 multi-hop exists for 0.1 (`c4-rust`) | 0.2 multi-hop S0 run: **G-6** (new) |
| GRID-2 | Routing: GRID/CONTROL chooses the next hop (ADR-004; ocp-draft §5) | Given a topology table, the Station offers an item only to the chosen next hop; a lost route fails over to the next candidate. Routing must fit the Wharf model (GRID-7): Station-originated `mail` objects are headed to the Wharf, and only direct manifests and Wharf-sent objects name a boat | U, S0 | **Absent**: peers are configured by hand | **Owner/design decision** (§6 D3): no accepted routing design exists |
| GRID-3 | Eager/Reluctant relay and survival-mode relay rule (ADR-004, ADR-007) | Relay acceptance follows the policy setting and tier | U | **Absent** | after GRID-2 |
| GRID-4 | Gateway mode and willingness (ADR-012 "boat and shore gateway are the same product"; ADR-025; ADR-004 "Relay, gateway, and OChat placement"; `DECISIONS.md` gateway policy) | (a) Gateway service is advertised only while the Internet link is up; the advertisement expires when it drops. With the link up, the owner's gateway setting is honoured independently of relay willingness: (b) **Full** advertises and accepts ordinary third-party gateway work; (c) **Minimal** doesn't advertise it and accepts Ordinary third-party traffic only as fallback, when no suitable Full gateway or route exists or excessive delay has accumulated, so a test where a Full gateway is available must see it refuse; (d) **Off** neither advertises nor accepts ordinary third-party gateway work; (e) **Emergency** is accepted in every mode | U, I | **Absent** | **G-7** (new, Station side only) |
| GRID-5 | Gateway-to-Wharf leg (ADR-025 decisions 2–4, ADR-023) | Contract only: mutual TLS, standard protocol, encrypted; its own evidence step | Contract | **Blocked**: protocol not chosen. The server #20 report is approved; Server work follows Primary's sequence (server #21 first) | INT-4 |
| GRID-6 | Station-side Wharf receipt and confirmation (owner, station #105 row 7; OMail object spec R1, D3) | Contract only: the format of the `wharf_stored` receipt the originating Station receives. The same receipt is the Wharf confirmation that deletes a relay copy (STO-4) | Contract | **Blocked**: until project PR #74 merges (Q22 decided: merge as PROPOSED) and its OPEN-11 / OPEN-12 settle the confirmation format | INT-4 |
| GRID-7 | Wharf routing (owner "OMail Wharf" and "OMail recipients", 2026-12-09; OMail object spec D1, D2) | Every Station-originated message sends a full copy to the Wharf. Known `To`/`Cc` recipients on a known boat get a manifest only, one per boat. A full body is pulled from the sender's Station only during direct contact, otherwise requested from the Wharf; no Station fetches a body through a relay or delivers a full message to a boat for the sender. `To` holds one recipient; `Cc` and `Bcc` go via the Wharf, and Bcc recipients never get a direct manifest. Tested with a mock Wharf | U, I | **Absent**: the daemon has no Wharf path | **G-13** (new, Station side). Object encoding follows project PR #74 (merging as PROPOSED under Q22; OPEN-15 to OPEN-17). Composer notice: desktop [#76](https://github.com/OceanMail/oceanmail-desktop/issues/76), station [#194](https://github.com/OceanMail/oceanmail-station/issues/194) |

### 3.7 Transport selection

| ID | Requirement (source) | Criterion | Class | Status | Gap / tracking |
|---|---|---|---|---|---|
| TRN-1 | RF vs Internet: OCP over RF between Stations, the standard Internet protocol to the Wharf (ADR-025) | A Station with a live Internet link hands mail to the Wharf leg; without it, mail goes by OCP to a gateway Station | I | **Blocked** with GRID-5 | — |
| TRN-2 | Mercury mode and band selection (ADR-012 radio profiles; research #13 §3) | Station pins a mode table and refuses a Mercury build that does not match | U, I | **Absent** | **G-8** (new) |
| TRN-3 | Shared-radio use and borrowing (ADR-012 §4) | (a) Quiet calendar and rig observation stop transmission when the radio is borrowed. (b) Restore (§4 rule 5): the recorded frequency and mode are restored at the end of every window, including after an abort and after an error, tested by the daemon against Hamlib Dummy and the virtual-serial radio model (ADR-012 §8) | U | **Partial** (`src/radio_borrow.rs`, `src/radio_observer.rs`; the library models restore), not wired to the daemon; no restore test through the daemon on abort or error | SCH-5; restore tests **G-16** (new) |
| TRN-4 | Broadcast as a second Mercury plane (owner, OCP 0.3 scope; research #13 §1) | B1–B11 | U, S0, CI | **Blocked** on the RaptorQ patent register ([project #97](https://github.com/OceanMail/oceanmail-project/issues/97)). Q24 decided: Bands 0, 1 and 3 each carry broadcast and addressed sessions; broadcast evidence records sent only; custody stays with addressed exchanges; band-by-band policy deferred. The physical RF hold is unchanged | Becomes rows BC-1–BC-11 when released |
| TRN-5 | Non-HF RF bearers (ADR-025 decision 1) | — | — | **Out of scope**: needs hardware | — |
| TRN-6 | Native Station transport on Windows and macOS laptop Stations (ADR-012 owner decision 2; `DECISIONS.md` 2026-12-04) | A laptop Station on Windows and one on macOS each exchange mail two-way with a Linux Station over OCP through the packaged native Station path (daemon, local mail hand-off, evidence store), not only the `ocp` crate's tests | I | **Absent**: the mail path is Linux-only | **G-11** (new) |

### 3.8 Desktop and Server integration contracts

| ID | Requirement (source) | Criterion | Class | Status | Gap / tracking |
|---|---|---|---|---|---|
| INT-1 | Status API (`STATION_STATUS_API.md`) | Every documented route has a test; evidence-trail rules hold (no step filled without a join) | U, I | **Partial** (`scripts/test-status-api.py`) | PR [#193](https://github.com/OceanMail/oceanmail-station/pull/193) (#167), [#133](https://github.com/OceanMail/oceanmail-station/issues/133), [#174](https://github.com/OceanMail/oceanmail-station/issues/174) |
| INT-2 | Desktop pairing and device contract (ADR-013) | Desktop tests run against a real Station build, not only fixtures | I | **Partial**: Desktop tests use fixtures | **G-9** (new, cross-repo) |
| INT-3 | Available manifests and retrieval plans (station #6; `AVAILABLE_MANIFEST_ACCOUNT_CONTRACT.md`) | — | — | **Blocked**: identity/trust/storage slice not decided (`station-client-implementation-gates.md`) | Owner decision (§6 D4) |
| INT-4 | Station–Wharf contract (ADR-023, ADR-025; owner "OMail Wharf") | A written contract with test vectors: registration, mutual TLS identity, item hand-off, control, Wharf receipt, balance sync. A Station-side mock Wharf passes them | U (against a mock) | **Absent** | **G-10** (new): contract doc and Station-side mock. Server code follows Primary's sequence (server #21 first) |

## 4. Gate summary at `bf3ec31`

| Area | Rows | Met | Partial | Absent | Blocked / Deferred / out |
|---|---|---|---|---|---|
| OCP custody and resume | 13 | 0 | 9 | 4 | 0 |
| Compression | 8 | 0 | 1 | 6 | 1 |
| Authentication and encryption | 7 | 1 | 0 | 4 | 2 |
| Storage and recovery | 7 | 1 | 2 | 4 | 0 |
| Scheduling and accounting | 9 | 1 | 4 | 3 | 1 |
| Grid routing, relay, gateway | 7 | 0 | 1 | 4 | 2 |
| Transport selection | 6 | 0 | 1 | 2 | 3 |
| Integration contracts | 4 | 0 | 2 | 1 | 1 |
| **Total** | **61** | **3** | **20** | **28** | **10** |

The gate does not pass today. Simulator gaps SIM-1 to SIM-5 are not counted as rows. They are gate prerequisites (§2), and each is named by at least one row: SIM-1 SCH-3, SIM-2 OCP-5, SIM-3 OCP-3, SIM-4 OCP-3, SIM-5 every S0 row.

## 5. Gaps without an issue (for Primary to file)

Proposed as Station issues unless noted. Sizes are estimates.

| Gap | What | Size | Notes |
|---|---|---|---|
| G-1 | Crash-point test: kill the responder at every store step, assert no CUSTODY 0 for an incomplete item | S | `ocp/src/store.rs` |
| G-2 | Windows and macOS CI for the `ocp` crate (ADR-012) | M | Crate only; the native Station path is G-11 |
| G-3 | Package Postfix submission with required SMTP AUTH, bound to account grants | M | Station CURRENT_STATUS item 1 |
| G-4 | Whole-Station kill -9 during a two-way session, then restart (packaged, `station-debs.yml`) | M | |
| G-5 | Local per-session account-bytes and airtime metering, written to the evidence store | M | No balances (Server-authoritative) |
| G-6 | S0 0.2 multi-hop run: 3-hop chain, two-way, with a blackout on the middle hop | S | `s0-sim.yml` job |
| G-7 | Gateway-mode advertisement that follows Internet link state (Station side) | M | No Server work |
| G-8 | Pin a Mercury mode table; refuse a mismatched Mercury build | S | research #13 §3 drift |
| G-9 | Desktop contract tests against a real Station build in CI | M | Desktop repo, cross-repo |
| G-10 | Station–Wharf contract doc with test vectors, and a Station-side mock Wharf | M | Project + Station; Server code follows server #21 |
| G-11 | Native Station path on Windows and macOS: OCP daemon, local mail hand-off and evidence store, packaged; two-way test against a Linux Station | L | ADR-012 decision 2; TRN-6. May split per platform |
| G-12 | ADR-026 implementation: OCP 0.3 handshake, per-message tags and `peer_auth` policy, with an S0 cost run | L | AUTH-3. Station `ocp` crate; may split handshake / policy / S0 |
| G-13 | Wharf routing on the Station: full copy to the Wharf, direct manifests to known boats, direct pull only in direct contact, against a mock Wharf | M | GRID-7; uses PR #74's object fields once it merges |
| G-14 | Station OMail object store: verify, unpack and deliver full OMail objects to the mailbox with delivery evidence; Postfix for local submission only | L | OCP-13; target B (`DECISIONS.md` 2026-12-07); needs PR #74 merged |
| G-15 | Mail storage priority: local-mail priority, capped relay share, no expiry for local mail, expunge after receipt | M | STO-7; with #117 |
| G-16 | Radio restore tests through the daemon: normal end, abort and error, against Hamlib Dummy and the virtual-serial radio model | S | TRN-3; ADR-012 §4 rule 5, §8 |
| SIM-1 | S0 profile for ADR-007 Tier 0–1 rates | S | |
| SIM-2 | S0 knob for extra one-way delay | S | OCP-5 |
| SIM-3 | Random blackout schedule per seed | S | |
| SIM-4 | Profile change during a run | M | OCP-3 |
| SIM-5 | Summariser drops runs with `late_blocks > 0` | S | |

**Duplicate check, station #124 / #187:** duplicates. Both come from #105 work item 2 and cover per-peer and total inbound limits on item count and bytes, refused with CUSTODY 2 before WANT. Neither has a PR, a claim or an ASSIGNMENTS.md entry. #187 is the fuller issue (free-disk floor, "never delete held items to make room", owned files). #124 adds three criteria that #187 lacks: enforcement on the caller (pull) path as well as the responder, a partial item counting at its offered size, and nothing written for a refused item. Suggest Primary folds those three into #187 and closes #124 as a duplicate. OCP-7 tracks #187.

## 6. Owner decisions this gate needs (Primary routes to OWNER_DECISIONS.md)

The directive asks for a feature-complete Station, but several capabilities are deferred or undecided. Escalated rather than assumed:

- **D1. Scope of "complete".** Does the gate pass with Deferred and Blocked rows listed as exclusions (this draft's reading), or must each be decided first? Rows: SCH-9, AUTH-4, AUTH-7, TRN-1, TRN-4, GRID-5, GRID-6, INT-3, CMP-3. Out-of-scope rows (TRN-5) are excluded outright and need no decision.
- ~~**D2. Band 2 sealing (AUTH-4).**~~ Answered by Q17 (2026-12-09): sealing uses the Server key directory. Remaining work is in AUTH-4.
- **D3. Grid routing (GRID-2, GRID-3).** No accepted routing design exists. It needs an ADR before rows can be met, and it must fit the owner's Wharf model (GRID-7). Recommend Primary drafts it.
- **D4. Identity/storage slice (AUTH-5, INT-3).** Needed before encryption at rest and Available can be built.
- ~~**D5. Server freeze vs contracts.**~~ Answered by Q17 (2026-12-09): the Server is unfrozen and Primary chooses Server work. G-10 needs no owner decision.
- Decided: Q17 (AUTH-4, CMP-3, D2, D5), Q23 (AUTH-3), Q24 (AUTH-7, TRN-4), Q25 (AUTH-4, lab only), Q22 (OMail object spec merges as PROPOSED; GRID-6, GRID-7, STO-7, OCP-13), and the Wharf decisions (STO-4, GRID-6, GRID-7).

## 7. Proposed implementation sequence

Ordered by dependency and by how much of the gate each step unblocks. Primary decides.

1. **Close open OCP correctness work:** #157, #185, #156, #152, #186, PR #189, then #119 (fuzz) and G-1. These finish OCP-1 to OCP-6 and OCP-8.
2. **Simulator conditions:** SIM-3, SIM-5, then SIM-1, SIM-2, SIM-4, and thresholds in #121. Every later S0 row depends on these.
3. **Compression:** #111 (CMP-1, -2, -4 to -7), then G-2 for CMP-8.
4. **Inbound safety:** #124/#187, #135, #134, #188, #169/#170. These finish OCP-7, OCP-10, OCP-11 and AUTH-6.
5. **Storage and lifecycle:** #143, #130–#132, G-4, #117 (Wharf rules) with G-15, G-14 once PR #74 merges, ADR-015 issues #137–#140 and #173.
6. **Scheduler into the daemon:** #182 brief, then #21 with #178, #179, #180 and PR #190. Then G-5 and G-16. SCH-6 (Band 0 preemption, #17/#20) needs a design first.
7. **Relay, gateway, transport:** G-6, G-8, G-7, G-11, G-13. GRID-2 after D3.
8. **Contracts and Server:** G-10, G-9, INT-1 follow-ups. Server #21 (key directory) under Q25.
9. **Peer authentication:** G-12 (AUTH-3).
10. **After prerequisites:** AUTH-4 and CMP-3 once server #21 lands; TRN-4 and AUTH-7 once project #97 and the broadcast design are done; AUTH-5 and INT-3 after D4; GRID-6 once PR #74 merges and its OPEN-11 / OPEN-12 settle.

Then the gate report: one Station commit, every in-scope row Met with linked evidence, and the exclusions listed. After that comes Phase 5 RF qualification, only if the owner authorizes it.

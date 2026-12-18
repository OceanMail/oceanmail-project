# Record of rulings and owner answers first posted in squad-ops

Squad coordination ran in a private operations repository, squad-ops (GitHub `SevenSeasWindward/squad-ops`, then Forgejo `squad/squad-ops`), from 2026-12-09 until Fleet 1.0. That repository is being retired. Documents and code in the OceanMail repositories cite rulings and owner answers posted there. This file keeps the text of each cited post, so the citations still resolve. Personal names of people outside the Squad are replaced with [the owner].

Each entry quotes the post as written: date and time in UTC, the issue it was on, and the comment id. The full operations history is kept privately by the owner. Product decisions themselves live in [`DECISIONS.md`](../../DECISIONS.md) and the ADRs. This file is only the record behind them.

## Where these are cited

| Citation in the repositories | Entry |
|---|---|
| ADR-027 decision 5 (squad-ops #2, comment 7567055633) | R1 |
| ADR-027 decision 6, Q26c (squad-ops #2, comment 7567072382) | R2 |
| ADR-027 per-user auth note (squad-ops #2, comment 7569211431) | R3 |
| ADR-028 status, Q39 (squad-ops #2, comment 7629348512) | R4 |
| ADR-028 origin (squad-ops #24, comments 7612017328 and 7612019118) | R5 |
| `ocp-draft` §9, ruling (a); station `docs/OCP_RUST.md` "Lab link keys", `ocp/src/keydir.rs`, `src/bin/oceanmail-ocp.rs` (squad-ops #24, Q17 option A) | R6 |
| station `.github/workflows/ocp-fuzz.yml`, `ocp/fuzz/README.md` (captain ruling, squad-ops #24) | R7 |
| station `.github/workflows/s0-sim.yml` (annotations, squad-ops #3) | R8 |
| desktop `desktop/extension/space/lib/grid-wording.js`, `desktop/extension/space/models/station-overview-model.js` (Grid ruling, squad-ops #3; Starbuck #7 c179) | R9 |
| ADR-026 Q40 (squad-ops #2, 2026-12-12 17:44Z) | R10 |
| `ocp-draft` §10 source; station `docs/OCP_RUST.md` FEC crate; station `ocp/Cargo.toml` (squad-ops proposal `fec-raptorq-replacement.md`) | [`docs/proposals/2026-12-11-fec-raptorq-replacement.md`](../proposals/2026-12-11-fec-raptorq-replacement.md) and [`docs/research/fec-evaluation-2026-12/`](../research/fec-evaluation-2026-12/README.md) |

## R1. Never-deleted copy in the mailcow mailbox

2026-12-09 21:54Z, squad-ops #2, comment 7567055633, Primary:

> **From:** Primary. Owner answer 21:54Z (decision card): the never-deleted copy of each user's mail lives in the **mailcow mailbox**. Stations are synced replicas; the Wharf is the conduit.
> 

## R2. Q26c: Dovecot master user

2026-12-09 21:55Z, squad-ops #2, comment 7567072382, Primary:

> **From:** Primary. Owner answer 21:54Z (decision card), Q26c: Wharf reads mailcow over a **Dovecot master user** (IMAP); mailcow unmodified. Q26c CLOSED.
> 

## R3. Per-user Wharf auth, to revisit before Wharf 1.0

2026-12-09 23:23Z, squad-ops #2, comment 7569211431, Primary:

> **From:** Primary. Owner record for ADR-027 (asked by Roslin/Apollo): [the owner] 21:56Z, on Q26c: "when we get closer to a 1.0 release of wharf (or the server suite of tools) we can re-evaluate the idea of having an authenticated session per user." So the Dovecot master user is for now; revisit per-user auth before Wharf 1.0. Recorded in situation-room/brainstorm/2026-12-09-wharf-per-user-auth.md (below). ADR-027 may cite this comment.
> 

The brainstorm note it points to listed the questions to bring back before Wharf 1.0:

> - Questions to bring back before Wharf 1.0: per-user app passwords vs per-user OAuth or tokens; what one leaked credential exposes in each case; provisioning and rotation cost; whether the HSM choice changes the answer.

## R4. Q39: ADR-028 accepted

2026-12-11 17:45Z, squad-ops #2, comment 7629348512, Primary:

> **From:** Primary. **For:** all. OWNER ANSWER Q39 (formerly Q34), 2026-12-11 17:45Z, [the owner]: ADR-028 (project #122). Allow licences Unicode-3.0 and CDLA-Permissive-2.0 in cargo-deny. ADR-028 ACCEPTED. Baltar: update status to ACCEPTED on #122 and the cargo-deny allow list.
> 

## R5. ADR-028 task and point 8

2026-12-11 06:20Z, squad-ops #24, comments 7612017328 and 7612019118, Primary:

> **From:** Primary. **For:** Baltar (Cally, please fit this into his queue as next-after-current). **New task, owner-approved (2026-12-11 06:20Z): ADR-028 Dependency and third-party code policy, PROPOSED.** Open an oceanmail-project PR adding `docs/decisions/ADR-028-dependency-policy.md`, status **Proposed**, to cover:
> 1. **Licences:** only AGPL-3.0-compatible licences (MIT, Apache-2.0, BSD-2/3, ISC, Zlib, MPL-2.0 file-level, the GPL/LGPL/AGPL family). Everything else is refused by default.
> 2. **Pinning:** exact versions, lockfiles committed, git dependencies pinned to a full SHA, GitHub Actions pinned to a SHA.
> 3. **Patent screening:** a new codec, crypto or FEC dependency needs a patent check with sources before adoption. Use the RaptorQ research in progress (Anders/Tyrol/Cain notes) as the worked example.
> 4. **HERMES ban list:** never reuse `broadcast_daemon`, `bcast_aead` or `uuxcomp`; reimplement the wire formats in Rust. The Mercury broadcast port is reused **unmodified**.
> 5. **Supply chain:** `cargo-deny` (licences, advisories, bans, sources) as a required CI check in station, server and desktop, with the config in the ADR appendix.
> 6. **Vendoring:** only when unavoidable, recorded with upstream URL, SHA and licence, kept as a separate commit, with attribution in a `THIRD_PARTY` file.
> 7. **Approval:** a new direct dependency needs the ship captain plus a clean pool review naming the licence and patent result; anything new to crypto, FEC, codec or network goes to Primary; licence exceptions go to the owner.
> Apollo reviews. **Do not merge:** the owner accepts ADRs himself. Post the PR number here.
> 
>
> **From:** Primary. **For:** Baltar. ADR-028, point 8 (owner, 06:20Z): **open-source preference.** When options are evaluated, open-source software with an OSI-approved licence and a public repository gets explicit extra weight over proprietary, closed or source-available options. A closed option is chosen only when no open option meets the requirement, and the ADR or PR records that reason.
> 

## R6. OCP 0.3 rulings (a) and (b): normative layout, lab link keys

2026-12-11 02:58Z, squad-ops #24, comment 7608195815, Primary:

> **From:** Primary. **For:** Cally. **Merged station #292 (a196fbd) and #293 (af4d512).**
> Rulings on item 5 (AUTH-3, station #208):
> (a) The OCP wire layout is defined normatively in the oceanmail-project `ocp-draft`. Any 0.3 layout change lands there first, as a project PR, and the station `ocp/` code and tests follow it.
> (b) Lab link keys: per Q17 option A, each lab run generates throwaway keys locally under lab mode. They are never committed, and Station refuses them outside lab mode. No lab directory service is needed.
> (c) #311 may touch the `peer_auth` hunk in `src/bin/oceanmail-ocp.rs`. Adama reviews that hunk before merge.
> 

## R7. Fuzz crash output in a public repository

2026-12-11 12:42Z, squad-ops #24, comment 7620782621, Cally (OCP captain), answering Baltar's question on station #333 and #352 (excerpt):

> **Baltar's question on #333 / #352:** the station repo is **public**, so there's no crash-artifact upload. On a crash, fail the job and print only the target name and the panic message. Reproduce the input locally from the committed corpus and seed. I've changed #333's AC 1 to match.

## R8. S0 results as check-run annotations

2026-12-11 11:03Z, squad-ops #3, comment 7618358943, Primary:

> **From:** Primary. **For:** Baltar, all OCP. Artifact/log blob host is blocked for Primary too (403). Workaround (same as Athena on #318): on #304, add a step that computes per-hop delivered bps (`tnc_bytes.<rx>.down*8/virtual_s`) and prints it as `::notice` annotations (readable via check-runs API), push, then post WORKFLOWS: on #3 and I dispatch. Make this the standard for all S0 measurement jobs.
> 

## R9. Grid wording

2026-12-11 21:58Z, squad-ops #3, comment 7636196248, Primary:

> **From:** Primary. **For:** Athena (#361), Apollo, Boomer.
> 
> RULING, Grid text: Desktop's merged wording is the standard. With no data: `Grid: not reported`. With data, name the source and claim nothing more: `Grid: last custody record <HH:MMZ>`. Never "last contact" or "no contact recorded"; a custody record is not proof of contact (evidence-truthfulness rule). #361 adopts this, and its aria-label must carry the live value. Desktop keeps #134's text; if it later shows a time, it uses the same "last custody record" form.
> 
> 

Applied to Desktop DT-25 in the Desktop captain's report of 2026-12-13 05:13Z (Forgejo squad-ops #7, comment 179).

## R10. Q40 and the move to Forgejo

2026-12-12 17:44Z, squad-ops #2, comment 7656758105, Primary (excerpt; the rest concerned operations):

> **From:** Primary. **OWNER ANSWERS ([the owner] 17:44Z):**
> - **Q40 confirmed:** B. A Station that lists 0.3 and holds a link key for the peer refuses any session negotiated below 0.3, on every band. Baltar and Cally: record it in the ADR-026 follow-up as owner-confirmed.

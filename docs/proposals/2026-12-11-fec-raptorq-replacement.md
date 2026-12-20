> Moved 2026-12-16 from squad-ops `situation-room/proposals/fec-raptorq-replacement.md` (private operations repository, being retired). Text unchanged below this note, except that the owner's name is replaced with [the owner]. The evaluation notes it cites (`lockers/{Anders,Cain,Tyrol}/notes/`) are in [`docs/research/fec-evaluation-2026-12/`](../research/fec-evaluation-2026-12/README.md). The accepted result is in ADR-028 and `ocp-draft` §10.

# Proposal: replace RaptorQ in OCP (item 1 APPROVED by [the owner] 2026-12-11 18:36Z)

Status: PROPOSAL for [the owner]. Nothing here is built or assigned until [the owner] approves (Situation Room rule).
Author: Primary, 2026-12-11. Revised 18:20Z with the Squad evaluation (owner order 17:43Z): Anders (maturity), Cain (patents), Tyrol (HF/ARM fit). Full notes are on their timesheet branches at `lockers/<Name>/notes/fec-eval.md`.
Gate: project #97 (RaptorQ patent review), OCP 0.3 broadcast (Q24).

## Question
OCP 0.3 broadcast needs erasure coding: a receiver must rebuild an item from whichever blocks it heard. RaptorQ (RFC 6330) is Qualcomm-patented, and its IETF IPR declarations are licensing statements, not a royalty-free grant. The question is whether to use an existing library, fork one, or write our own.

## Where FEC matters
- **Addressed sessions (custody):** OCP already resends missing byte ranges through `want`, and Mercury does ARQ underneath. No fountain code is needed here.
- **Broadcast (Bands 0/1/3):** there is no back-channel per receiver, so forward erasure coding is the only recovery. This is the only place RaptorQ was going to be used.

## Candidates (crates.io data 2026-12-11)
| Option | Licence | Maturity | Patent exposure | Fit |
|---|---|---|---|---|
| raptorq 2.0.2 (cberner) | Apache-2.0 | high (1.6 M downloads, updated 2026-11) | **Qualcomm RaptorQ patents (RFC 6330 IPR)** | best rateless efficiency; blocked by #97 |
| raptor-code 1.0.13 (R10/RFC 5053) | MIT | low-medium (28 k) | older Digital Fountain patents, some likely expired; **unverified** | no |
| **reed-solomon-simd 3.1.0** (Leopard-RS port, GF(2^16)) | MIT AND BSD-3-Clause | high (2.8 M downloads, SIMD, O(n log n)) | Reed-Solomon (1960) unencumbered; Leopard algorithm published openly | **fits**: up to 32768 original + 32768 recovery shards |
| reed-solomon-erasure 6.0.0 | MIT | high (7.4 M), but last update 2022 | none known | GF(2^8): 256-shard limit, too small for large items at small block sizes |
| Wirehair (C, BSD-3) + 0.1 Rust wrapper | BSD-3 / MIT | wrapper abandoned 2019 | author says unpatented, not reviewed | no: an FFI C dependency, unmaintained |
| Own fountain/LT code | ours | none | LT patents (Luby, filed 1998) likely expired, needs counsel | no: high effort and risk for a marginal gain |

## Recommendation: USE reed-solomon-simd, no fork, with a thin layer of our own code
- Broadcast item = K source shards plus R repair shards (systematic RS over GF(2^16)). A receiver rebuilds the item from any K shards. Each later broadcast pass sends *new* repair indices (up to 65 535 shards in total). That makes it "rateless enough" for repeated HF broadcasts.
- Our code: shard framing in the OCP frame, shard index plus item fingerprint (already in v1), and the repair-rate policy per band. Estimate ~400-600 LOC plus tests and vectors.
- Cost compared with RaptorQ: RS needs exactly K shards (RaptorQ needs about K + 0.02% overhead), so reception efficiency is the same. The CPU cost is higher for very large K, which is irrelevant at HF item sizes.
- ADR-028 fit: permissive licences, already in the allowed set, mature and maintained, pure Rust (SIMD optional).

## Squad evaluation (18:20Z): all three agree with USE reed-solomon-simd. Refinements:
- **Patents (Cain):** the core RaptorQ patent, US 9,419,749, is active until 2030-12-05. Qualcomm's RFC 6330 non-assert probably covers non-WWAN devices, but that is unverified, so avoid RaptorQ. R10/LT core patents have expired. No patent was found on Online codes or on the Lin-Han-Chung FFT basis that Leopard and reed-solomon-simd use (a 2014-era filing would run to ~2034). Counsel should run one targeted search on assignees Academia Sinica and KAUST and on the inventors.
- **Maturity (Anders):** 2.8 M downloads, 12 reverse dependencies, 107 tests, `unsafe` confined to SIMD, ARM64 Neon. Pin `=3.1.x`, run its tests in aarch64 CI, and name reed-solomon-novelpoly as the fallback (single-maintainer risk). Rejected: reed-solomon-erasure, raptor-code, Wirehair, LDPC/LT crates.
- **Correction (Anders, Tyrol):** the scheme is not "rateless" with the default encoder. Use the **low-rate codec** (`rate::LowRateEncoder/Decoder`): then repair index i is the same shard on every pass, and no R has to be agreed. Otherwise R_max becomes a fixed wire parameter. Add a per-shard integrity check.
- **HF fit (Tyrol):** one shard = one 41-byte Mercury broadcast frame (11-13 byte header + even T = 28-30). This is not HERMES-compatible, so the wire format is ours. Cap Band 0 broadcast items at **~16 KiB compressed** (K≈586, ~11 min airtime, ~16 min with 50% repair). The 32 MiB cap applies only to addressed sessions. CPU and RAM on Pi-class ARM are negligible. Integration is ~450-750 LOC plus ~300-500 LOC tests.

## Owner decisions
1. **APPROVED 18:36Z:** drop RaptorQ; use reed-solomon-simd (low-rate codec, pinned, novelpoly as fallback) for OCP 0.3 broadcast.
4. **APPROVED 18:37Z:** broadcast item cap 16 KiB compressed on Band 0 (all defined sizes are tunable later from practice).
5. **DECLINED 18:37Z:** no counsel (project has no budget for lawyers). Rely on the Squad's public-record patent checks.
2. Close project #97 (patent review) as moot if (1) is yes. Rec: yes.
3. Separate FEC for addressed sessions? Rec: no (ARQ via `want` plus Mercury).

## Unverified
Patent status of R10/LT/Wirehair was not checked by counsel. The recommendation avoids all three, so it does not depend on them.

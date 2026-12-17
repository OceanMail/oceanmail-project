# FEC eval: RaptorQ replacement, fit for OCP 0.3 HF broadcast (Tyrol)

Order: [Primary 17:44Z on #1](https://github.com/SevenSeasWindward/squad-ops/issues/1#issuecomment-7629326254). Baseline: `situation-room/proposals/fec-raptorq-replacement.md` (rec: reed-solomon-simd).
Scope: Tyrol's part only (shard sizes at 300 bit/s, overhead vs RaptorQ, Pi-class cost, integration LOC, use/fork/own). Maturity is Anders's part, patents are Cain's.
Method: measured, not quoted. Bench `fec-bench.rs` and sizing prototype `fec-proto-bcast.rs` (both in this folder) against reed-solomon-simd 3.1.0 and raptorq 2.0.2, rustc 1.97, release builds.

## Verdict (5 lines)
1. **USE reed-solomon-simd 3.1.0 unmodified; no fork, no own codec.** It fits HF broadcast and beats raptorq on memory, with reception overhead no worse.
2. **Pin the low-rate codec** (`rate::LowRateEncoder/Decoder`), not the default `ReedSolomonEncoder`: only then is repair index i the same shard on every pass and the decoder needs no agreed R. Measured below.
3. **Shard = one 41-byte Mercury frame:** 11-byte header + T=30 (or 13 + 28). T must be even (GF(2^16)), so HERMES's T=29 layout can't carry over. Wire format is ours, not HERMES-compatible.
4. **Cap broadcast items at ~16 KiB compressed for Band 0 at 300 bit/s** (K=586, ~11 min airtime at zero loss, ~16 min with 50% repair). The 32 MiB mail cap is for addressed sessions only.
5. **Integration: ~450-750 LOC plus ~300-500 LOC tests**, in line with Primary's 400-600. CPU and RAM on Pi-class ARM are negligible (milliseconds and kilobytes per item against minutes of airtime).

## 1. Shard sizes at 300 bit/s
Inputs (unverified here, the OceanMail repos are outside this session's access): Mercury v1.9.27 broadcast plane sends fixed 41-byte frames, and HERMES used T = frame − 12 = 29 (Helios, research #13 brief, `dispatch-66-07.md`). 300 bit/s is from the order. I assume a damaged frame is dropped by Mercury's own check, so the FEC sees erasures only (RS here is an erasure code, it does not correct errors).

- One frame = 328 bits = **1.09 s** at 300 bit/s, before Mercury preamble/sync (so the figures below are optimistic).
- RS over GF(2^16) needs even shard bytes (`InvalidShardSize`: "non-zero and even"). Options:
  - **11-byte header, T=30** (73% payload): ver/flags 1 · item tag 6 (first 6 bytes of the 16-byte OCP fingerprint) · K 2 · index 2. Better than HERMES's 29.
  - 13-byte header, T=28 (68%): same with an 8-byte tag. The prototype uses this.
  - A 6-byte tag collides at about n²/2^49 for n concurrent items: irrelevant for HF.
- Bigger shards (several frames per shard) only help if Mercury loses frames in bursts; one shard per frame keeps a lost frame = one erasure, which is what MDS codes like best. Keep 1:1.

Airtime per item, T=28, 1.09 s/frame, K = ceil((bytes+4)/28):

| Item (compressed) | K | 0% repair (no loss) | +50% repair | +100% repair |
|---|---|---|---|---|
| 512 B | 19 | 0.3 min | 0.5 min | 0.7 min |
| 2 KiB | 74 | 1.3 min | 2.0 min | 2.7 min |
| 4 KiB | 147 | 2.7 min | 4.0 min | 5.4 min |
| 16 KiB | 586 | 10.7 min | 16.0 min | 21.4 min |
| 64 KiB | 2341 | 43 min | 64 min | 85 min |

So the codec limit (K ≤ 32768, ~0.9 MiB per block at T=28) never binds; airtime does. No multi-block (SBN) logic is needed if broadcast items are capped well under 0.9 MiB. Recommend a per-band cap, ~16 KiB for Band 0 at 300 bit/s, decided with the band policy Q24 deferred.

## 2. Overhead vs RaptorQ
Reception overhead (symbols needed beyond K), measured with raptorq 2.0.2, T=28, random symbol subsets, 3000 trials each:

| K | RaptorQ fail at K | at K+1 | at K+2 | RS (MDS) |
|---|---|---|---|---|
| 20 | 0.57% | 0 | 0 | 0 at K, always |
| 74 | 0.50% | 0 | 0 | 0 |
| 586 | 0.27% | 0 | 0 | 0 |

- RaptorQ needs K symbols ~99.5% of the time and K+1 almost always. RS needs exactly K, always. The difference is at most one frame per item; **reception overhead is a wash, slightly in RS's favour at small K.** (The baseline's "K + 0.02% overhead" wording is not right: RaptorQ's cost is a small failure probability at K, about 1 in 200 here, not a percentage of K.)
- Header overhead: the real cost is the even-T rule: T=28 is 3.4% less payload than HERMES's T=29; T=30 (11-byte header) is 3.4% more. RS's 2-byte index replaces RaptorQ's 4-byte SBN+ESI, which pays for the 11-byte layout.
- Ratelessness: RaptorQ allows 2^24 repair symbols; pinned low-rate RS allows 65536 − next_pow2(K) (65408 for K=74, 64512 for K=586). That is ~55 passes of 1172 fresh repair frames each for a 586-shard item: more than any HF schedule needs.

## 3. "New repair indices each pass" needs the low-rate codec pinned (new finding)
The baseline says each pass sends fresh repair indices. With the **default** `ReedSolomonEncoder` that breaks: the crate picks high- or low-rate per (K, R), and the high-rate output depends on R.
Measured, K=74, T=28:
- Default encoder: repair shards 0-9 with R=10 ≠ repair shards 0-9 with R=74. A receiver mixing passes built with different R would decode garbage (caught only by the fingerprint check).
- `LowRateEncoder`: shards identical for R = 10, 74, 1000, 65408. A `LowRateDecoder` built with R=40074 decoded K=74 from repair shards 40000-40073 produced by an R=65408 encoder; one built with R=65408 decoded shards from an R=74 encoder. So **the wire need not carry R**; the receiver sizes its decoder from the highest index it holds.
- Pin it in an OCP test vector so a crate upgrade that changes this is caught (the crate README promises cross-version compatibility only for shard sizes that are multiples of 64, so for T=28/30 this vector is the guard).

## 4. CPU and memory on Pi-class ARM
No Pi on hand: numbers are x86 native (Xeon 2.1 GHz, 1 core) plus aarch64 (`-cpu cortex-a72`, Pi 4 class, Neon engine) and armv7 (`-cpu cortex-a7`, Pi 2/Zero-2-in-32-bit class, plain-Rust engine) **under qemu user emulation**. Emulation is slower than real silicon, so the ARM columns are a pessimistic bound, not a measurement of a Pi.

Encode + decode one item, T=28, decode from exactly K shards with most originals missing; best of 5; heap is peak bytes allocated by the codec:

| Item | K/R | codec | x86 enc / dec | A72 (qemu) enc / dec | armv7 (qemu) enc / dec | heap enc / dec |
|---|---|---|---|---|---|---|
| 2 KiB | 74/74 | rs-simd | 0.007 / 0.23 ms | 0.21 / 2.3 ms | 0.30 / 2.5 ms | 11 / 16 KiB |
| 2 KiB | 74/74 | raptorq | 0.036 / 0.16 ms | 0.29 / 1.2 ms | 0.38 / 1.8 ms | 20 / 268 KiB |
| 16 KiB | 586/586 | rs-simd | 0.06 / 0.43 ms | 2.0 / 7.4 ms | 3.3 / 11.3 ms | 93 / 128 KiB |
| 16 KiB | 586/586 | raptorq | 0.29 / 1.0 ms | 2.8 / 8.0 ms | 3.4 / 13.7 ms | 157 / 1861 KiB |
| 64 KiB | 2341/2341 | rs-simd | 0.35 / 1.4 ms | n/r | n/r | 374 / 512 KiB |
| 64 KiB | 2341/2341 | raptorq | 2.0 / 4.6 ms | n/r | n/r | 626 / 7281 KiB |
| 256 KiB | 9363/9363 | rs-simd | 1.5 / 6.0 ms | n/r | n/r | 1.5 / 2.0 MiB |

- Precomputing all 65408 repair shards for a 2 KiB item: 7 ms x86, 99 ms A72-qemu, 130 ms armv7-qemu. A sender can precompute every pass up front.
- RS decode has a ~0.2 ms (x86) fixed floor: the erasure locator runs a 65536-point transform whatever K is. Irrelevant at HF.
- raptorq decode is a little faster at small K but uses 10-15× the memory. Neither matters next to 1.09 s per frame: **worst case is ~11 ms of CPU for ~11 minutes of airtime.**
- Receiver RAM is dominated by buffered partial items (K × 30 B each), not the codec: 100 concurrent 16 KiB partials ≈ 1.8 MB. Cap concurrent partials and expire them.
- Both crates build and pass the round-trip on aarch64 and 32-bit armv7 (musl, static). reed-solomon-simd's SIMD is AArch64 Neon or x86 SSSE3/AVX2; 32-bit ARM falls back to plain Rust, measured above and still ample.

## 5. Integration lines of code
Prototype `fec-proto-bcast.rs`: frame header, item encoder with pass policy, multi-item assembler with duplicate handling, low-rate decode: **107 lines of code + 43 lines of tests, 4 tests passing.** It shows the codec glue itself is small. A production Station module adds:

| Piece | LOC (est.) |
|---|---|
| Frame format + parse/validate (prototype) | 40-60 |
| Item encoder + per-band pass/repair policy, config | 80-150 |
| Assembler: partials, eviction/expiry, caps, metrics | 120-200 |
| Fingerprint + signature check of the decoded item, hand-off to the spool/mail path | 50-100 |
| Mercury broadcast-port (8100) client glue, "broadcast sent" evidence record | 100-180 |
| Errors, logging | 40-60 |
| **Total** | **~450-750** |
| Tests: unit, loss-pattern property tests, pinned vectors, S0 scenario | ~300-500 |

Same shape for raptorq (its `Encoder`/`Decoder` API is no smaller), so the codec choice changes LOC by tens, not hundreds. Writing our own codec would add ~1.5-3 kLOC of GF(2^16) FFT code (Leopard is the reference) and its test burden, for no airtime gain.

## 6. Use / fork / own
- **Use (recommended).** Pure Rust, unsafe confined to the SIMD engines, runs on every Pi we would ship. Pin `=3.1.0` (or `~3.1`) with a stability vector test from §3.
- **Fork: no.** Nothing in the crate needs changing; the only workaround (pin low-rate) is public API.
- **Own codec: no.** RS is already MDS, so a home-grown fountain or RS code can't beat it on overhead at HF item sizes; it would only add code and risk. An own LT/Raptor-like code would also bring back the patent questions this change removes.

## Risks and open points for Primary
- **Forged or corrupt frames poison a decode.** RS erasure decoding can't find a bad shard; the item fingerprint/signature check catches the bad output, but the receiver then can't tell which frame was bad. Same for RaptorQ. A per-frame 16-byte tag (Q23 style) would cost 39% of a 41-byte frame, so it isn't viable. Options: retry the decode with a different K-subset on mismatch, or sign per pass. Needs a design line in the 0.3 ADR.
- **Unverified inputs:** the 41-byte Mercury frame and the frame-drop-on-CRC behaviour come from the #13 brief, not from Mercury source; Helios's B1 symbol-size drift check still applies.
- **Correction (2026-12-11, `mercury-timing.md` §5):** Mercury source at the pin shows 41 bytes is the fixed broadcast *symbol* size, not the frame; a frame is the mode's full frame (12 B overhead + n×41). Item 3's shard layout and the frame counts need redoing against the real mode frame; the verdict stands.
- **Not HERMES-compatible:** dropping RaptorQ means our own broadcast wire format. The #13 brief's "reimplement the HERMES wire format" item changes with it.
- No real Pi measurement: the ARM numbers are qemu bounds. A 5-minute run of `fec-bench.rs` on a real Pi 4 would replace them.

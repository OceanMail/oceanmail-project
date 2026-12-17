# FEC eval: candidates and maturity (Anders)

Order: Primary, squad-ops #1, 2026-12-11 17:44Z. Read-only research.
Baseline: `situation-room/proposals/fec-raptorq-replacement.md` (rec: reed-solomon-simd).
Scope here: candidates and maturity. Patents are Cain's part, HF fit is Tyrol's.

Method: crates.io API (versions, owners, reverse deps, licence) on 2026-12-11; crate
tarballs from static.crates.io read and grepped (LOC, `unsafe`, `#[test]`, SIMD arches,
deps); a small probe crate built against reed-solomon-simd 3.1.0 and raptorq 2.0.2;
reed-solomon-simd's own test suite run on x86_64; an aarch64 cross-build of
reed-solomon-simd (not run, no ARM host here). Wirehair facts come from its GitHub README.
**Verified** = I checked it here. **Reported** = upstream says so, not checked.

## 1. Maturity table

| Crate (version) | Licence | Releases | Owners | Rev deps | Downloads (all / 90 d) | Rust LOC | `unsafe` lines | `#[test]` | SIMD | ARM64 |
|---|---|---|---|---|---|---|---|---|---|---|
| **reed-solomon-simd 3.1.0** | MIT AND BSD-3-Clause | 8; 2.0.0 2023-11 → 3.1.0 2025-10-14 | 1 (AndersTrier) | 12 | 2.81 M / 807 k | 8.0 k | 46, all in `engine_{ssse3,avx2,neon}.rs` | 95 (107 pass, 6 ignored) | SSSE3, AVX2, Neon, runtime-selected; plain-Rust fallback | Neon engine; cross-builds for aarch64 (verified) |
| raptorq 2.0.2 | Apache-2.0 | 31; latest 2026-11-19, 2.0.1 2026-03 | 1 (cberner) | 19 | 1.66 M / 368 k | 10.1 k | 66 | 67 | x86/x86_64/aarch64/arm paths | yes (Neon code path) |
| raptor-code 1.0.13 (R10) | MIT | 11; 6 releases in 2025-26 | 1 (ypo) | 1 | 28 k / 10 k | 2.7 k | 9 | 26 | x86 only (AVX2) | scalar only |
| reed-solomon-erasure 6.0.0 | MIT | 28; last 2022-09-23 | 3 | 80 | 7.45 M / 1.58 M | 6.4 k | 5 (+ optional C SIMD via build.rs) | 57 | optional C SIMD | yes, via C |
| reed-solomon-novelpoly 2.0.0 (Parity) | Apache-2.0 AND MIT | 8; last 2024-01 | Parity core-devs | 4 | 6.18 M / 506 k | 3.4 k | 49 | 44 | none | scalar |
| leopard-codec 0.4.1 (Celestia) | Apache-2.0 | 5; 0.3→0.4.1 in Dec 2026 | 4 | 2 | 789 k / 83 k | 4.3 k | 26 | 41 | wraps reed-solomon-simd | via reed-solomon-simd |
| Wirehair (C/C++) + wirehair-wrapper 0.1.3 | BSD-3 / MIT | wrapper: 4 releases, all 2019-08 | 1 | 0 | 7 k / 87 | 0.3 k wrapper | FFI | 1 | C, `MARCH_NATIVE` opt-in | not stated (reported) |
| LDPC: labrador-ldpc 1.2.1, ldpc 0.7.0 | MIT; MIT/Apache | last 2024-02; 2022-05 | 1 each | – | 28 k; 31 k | – | – | – | – | – |
| fountain_codes 0.2.1 (LT) | MIT | last 2017-01 | 1 | – | 5.6 k / 8 | – | – | – | – | – |

Notes per row:
- **reed-solomon-simd**: Leopard-RS port, GF(2^16), O(n log n). Any 1..32768 original with 1..32768 recovery shards (up to 65535 total with limits). Shard size must be even. Deps: `fixedbitset`, `once_cell` only; `build.rs` only rewrites the README for rustdoc. `no_std` capable (default feature `std`). MSRV 1.82. Single maintainer is the main maturity risk, but it is now a dependency of Celestia's `leopard-codec` and has forks at EspressoSystems and others, so it is not orphan-prone in practice. Reported: AVX-512 work in progress upstream (PR #42).
- **raptorq**: the most actively maintained candidate and the best tested; it ships RFC 6330 errata notes. Excluded on patents (#97, Cain), not on quality.
- **raptor-code**: active single maintainer but tiny user base (1 reverse dep), no ARM SIMD. R10 is also a Digital Fountain/Qualcomm family code, so it does not escape the patent question.
- **reed-solomon-erasure**: biggest user base, but the upstream README says it is "Looking for new owners/maintainers" (#88) and nothing has shipped since 2022. GF(2^8) caps it at 256 total shards. Several forks exist (Solana, houseme, velas), which fragments rather than fixes maintenance.
- **reed-solomon-novelpoly**: Parity's, used by Polkadot. Same O(n log n) family, no SIMD, quiet since 2024-01. A fallback if reed-solomon-simd ever dies.
- **leopard-codec**: a wrapper over reed-solomon-simd for Celestia's needs; nothing for us to gain by taking it instead of its dependency.
- **Wirehair**: README states it is not MDS: "On average it takes about N + 0.02 packets to recover", and exact-K success was 99.26 to 99.63 % in the author's one-host run. No patent statement on the page. Only Rust path is a dead 2019 FFI wrapper. The author now points to a newer exact-MDS project (catid/serval, C++20), which I did not evaluate.
- **LDPC / LT crates**: research-grade or abandoned; none fits a production erasure layer.

## 2. Things the baseline draft should change

1. **Recovery shards are not stable across `recovery_count` (verified).** In reed-solomon-simd, recovery shard *i* depends on the total `recovery_count` passed to `encode`. Probe, K=20, 64 B shards: r=5 vs r=7 and r=100 vs r=1000 gave identical shards, but r=4 vs r=8, r=8 vs r=16 and r=16 vs r=100 gave 0 identical. The decoder must also be told the same `recovery_count`. So the draft's "each later pass sends new repair indices" only works if the sender **fixes `recovery_count` per item up front** (for example, a ceiling R_max in the item header) and later passes send unused indices under that same R_max. R_max is then a wire parameter of OCP 0.3, and it cannot be raised after the first pass without re-encoding and a new item id. Decoding from any K of the indices under a fixed R_max works (verified: K=20, R=64, decoded from recovery indices 40..59 only).
2. **The cost of a large R_max is small at HF sizes (verified, x86_64 AVX2):** K=32, 64 B shards: r=32 takes 4.7 µs, r=4096 0.61 ms, r=32736 5.1 ms (2 MB of repair data in memory). A Pi-class core will be several times slower, but still in milliseconds. Tyrol should confirm on ARM.
3. **No integrity check inside a shard.** The crate does not detect corrupt shards. OCP must carry a per-shard check (CRC32c or the frame MAC) and drop bad shards before decode. The baseline does not say this.
4. **Shard size must be even.** This is a minor framing constraint.

## 3. Verdict (5 lines)

1. **Use reed-solomon-simd 3.1.0.** It has the best mix of maturity (2.8 M downloads, 12 reverse deps including Celestia), tests (107 pass here), contained `unsafe` (SIMD engines only) and ARM64 Neon. No fork needed.
2. **Pin it and vendor-audit it:** pin `=3.1.x`, run its tests in OCP CI on aarch64, and keep reed-solomon-novelpoly as the named fallback in case the single maintainer stops.
3. **Fix the draft's "rateless" claim:** R_max per item is a wire parameter, set at first encode and never changed. Spec it in OCP 0.3 with a per-shard integrity check.
4. **Reject** reed-solomon-erasure (unmaintained, 256-shard cap), raptor-code (R10 patent family, 1 user, no ARM SIMD), Wirehair (non-MDS, C FFI, dead Rust wrapper) and the LDPC/LT crates (abandoned or research-grade).
5. raptorq remains the best-maintained code technically. It is ruled out only by #97/Cain's patent finding, and nothing above depends on that finding.

Sources: crates.io API and crate tarballs (2026-12-11); github.com/catid/wirehair README; github.com/rust-rse/reed-solomon-erasure README (maintainer notice); github.com/AndersTrier/reed-solomon-simd (PR #42).

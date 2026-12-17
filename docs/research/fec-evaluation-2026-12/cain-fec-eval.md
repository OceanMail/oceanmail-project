# FEC / RaptorQ replacement: patent and IP exposure (Cain)

For: Primary, per the #1 order of 2026-12-11 17:44Z. Read-only research. Not legal advice; nothing here was reviewed by counsel.
Baseline: `situation-room/proposals/fec-raptorq-replacement.md` (rec: reed-solomon-simd).
Researched 2026-12-11 ~18:00Z through this session's normal GitHub/web access (no broker).

Labels: **V** = verified on the cited primary record (IETF datatracker or Google Patents record). **I** = inferred (from dates, absence of results, or secondary sources). Google Patents marks its own status and expiry fields as "an assumption, not a legal conclusion", so even V expiry dates are Google's computation, not a legal opinion.

## 1. RaptorQ (RFC 6330, Aug 2011)

IETF IPR record:
- **V** Qualcomm disclosure #1958 (2013-02-06) for RFC 6330 lists US 7,139,960; US 7,451,377; US 2009/0158114; EP 1665539. It updates #1553 (draft-ietf-rmt-bb-fec-raptorq-06), which listed a longer set. [ipr/1958](https://datatracker.ietf.org/ipr/1958/)
- **V** Disclosure #2554 (2015-03-19) updates #1958 and adds US 2011/0299629 (the "permanent inactivation" application, i.e. the core RaptorQ decoder technique). [ipr/2554](https://datatracker.ietf.org/ipr/2554/)
- **V** Terms in both, two tracks:
  - Devices implementing a **wireless wide-area standard** (UMTS-class handset/infrastructure): licence under Qualcomm's established terms, no extra royalty.
  - Devices implementing **no wireless wide-area standard**: Qualcomm "will not assert any such claim against any party" for making, using, selling, importing or offering such a device, **solely for implementing the adopted standard**.
  - Conditions: the device must **fully implement** RFC 6330; claims against portions not required by the standard are reserved; **retaliation**: Qualcomm may assert against anyone who asserts a patent against Qualcomm or its affiliates.
  - This is a covenant not to assert, not a licence and not a transferable grant. Primary's draft says "licensing statements, not a royalty-free grant": correct in form, but it understates the non-assert track, which is the one OCP would fall under.

Key patents:
| Patent | Topic | Priority | Status / expiry | Label |
|---|---|---|---|---|
| US 9,419,749 B2 (pub. as US 2011/0299629) | FEC with permanent inactivation (RaptorQ core) | 2009-08-19 | Active, adjusted expiry **2030-12-05** | V [GP](https://patents.google.com/patent/US9419749B2/en) |
| CA 2982574 (same family) | same | 2009-08-19 | Active, anticipated **2030-08-19** | V [GP](https://patents.google.com/patent/CA2982574A1/en) |
| US 7,139,960 B2 | Error-correcting multi-stage code generator | 2003-10-06 | **Expired** (lifetime), 2024-11-18 | V [GP](https://patents.google.com/patent/US7139960?oq=US7139960) |
| US 7,451,377 | listed in #1958 | not checked | not checked; same Digital Fountain era (2000s priority) so **likely expired** | I |
| Other CN/EP/JP family members of the permanent-inactivation family | same | 2009 | probably active to ~2030 where granted | I |

Exposure for OCP: **real until ~Dec 2030 in the US**, but likely covered by the non-assert *if* (a) the OCP device implements no wireless WAN standard (an HF amateur/maritime modem is not UMTS/LTE; I), and (b) the codec fully implements RFC 6330 rather than a modified variant (cberner `raptorq` targets RFC 6330 conformance; I, not audited). Risks: "fully implement" is untested in court; the retaliation clause is broad; a covenant in an IETF filing binds Qualcomm but its transfer to a patent buyer is unclear (I).

## 2. Raptor R10 (RFC 5053, 2007)

- **V** Qualcomm has filed RFC 5053 IPR statements: #1185 (2009-09-08), updated by #1289 (2010-03-18). Terms text was not retrievable; Wikipedia says the R10 and RaptorQ statements mirror Qualcomm's MPEG-DASH commitment, so **I** the same two-track terms apply. [ipr/1289 history](https://datatracker.ietf.org/ipr/1289/history/), [Wikipedia](https://en.wikipedia.org/wiki/Raptor_code)
- **V** Core systematic Raptor patent US 6,909,383 B2 (Shokrollahi, Luby; priority 2002-10-05): **expired**, 2023-10-01. [GP](https://patents.google.com/patent/US6909383)
- **V** US 9,236,976 B2, multi-stage code generator (priority 2001-12-21): **expired** (fee related), 2023-04-01. [GP](https://patents.google.com/patent/US9236976B2/en)
- **I** Continuations/reissues in the same families (e.g. USRE43741, US 9,236,885) carry the same priority dates, so they expire on the same ~2021-2024 terms. Not each checked.
- Verdict: **likely expired** for the core R10 technique (I, strong). Technically weaker than RaptorQ (K up to 8192, higher overhead).

## 3. LT codes (Luby, Digital Fountain)

- **V** AU 767140 B2, "Information additive code generator and decoder" (the LT family; priority 1998-09-23): **expired**, anticipated 2019-09-17. [GP](https://patents.google.com/patent/AU767140B2/en)
- **I** US 6,307,487 B1 (same family, same 1998 priority) expired ~2019; the Google Patents record did not load (server error), so the US date is not verified. [GP](https://patents.google.com/patent/US6307487B1/en)
- **I** Later improvement patents (degree distributions, decoders) by Digital Fountain/Qualcomm and others exist; an own LT implementation should stick to the 2002 paper (Luby, FOCS 2002). [LT.pdf](https://www.inference.org.uk/mackay/dfountain/LT.pdf)
- Verdict: **expired** (base technique, I strong).

## 4. Online codes (Maymounkov, NYU TR2002-833)

- **V** Published openly as an NYU technical report (2002) and an IPTPS paper. [paper](https://pdos.csail.mit.edu/~petar/papers/maymounkov-online.pdf)
- **I** No patent by Maymounkov or NYU found in searches; none mentioned on Wikipedia or in the papers. Any blocking patent would also be ≥2002-priority, so expired or expiring now. The technique overlaps Raptor (precode + LT), and Digital Fountain's ~2001-2002 multi-stage patents (now expired, §2) were the main overlap risk.
- Verdict: **clear (I)**, low confidence on "no patent", high confidence any 2002 patent has expired.

## 5. Leopard-RS / Reed-Solomon (reed-solomon-simd)

- **V** Leopard (catid) is BSD-3-Clause and cites Lin, Al-Naffouri, Han, Chung, "Novel Polynomial Basis with FFT and Its Application to Reed-Solomon Erasure Codes", IEEE Trans. IT 2016 (arXiv 1404.3458, 2014; FOCS 2014). [catid/leopard](https://github.com/catid/leopard), [arXiv](https://arxiv.org/abs/1404.3458)
- **V** Reed-Solomon codes date from 1960; any patent on the basic code is long expired (facts of publication; no patent record needed).
- **I** No patent on the Lin-Han-Chung FFT basis found in searches (authors were at Academia Sinica / KAUST). Not proof of absence: a 2014-era filing would run to ~2034. Worth one targeted search by counsel on assignees Academia Sinica, KAUST, and the inventors.
- **I** Specific SIMD/implementation tricks in reed-solomon-simd come from openly published code (Leopard, FastECC); no IPR statements are known.
- Verdict: **clear (I)**, with one open check (FFT-basis patent search).

## Route for OCP integration (owner's a/b/c question)
- reed-solomon-simd: **(a) use as-is**. Lowest IP exposure of all candidates; matches Primary's draft.
- raptorq (cberner): **(a) is possible**, but only under Qualcomm's non-assert, unmodified, until ~2030. Keep as a fallback, not the default.
- R10 / LT / Online: no need; fine to study, and an own LT/Online code is IP-clear (I) but not worth the effort.

## Verdict (5 lines)
1. RaptorQ: core patent US 9,419,749 active until 2030-12-05 (V); Qualcomm's RFC 6330 non-assert likely covers a non-WWAN HF device that fully implements RFC 6330 (V terms, I fit).
2. R10 and LT: core patents expired 2019-2024 (V for US 6,909,383, US 9,236,976, US 7,139,960, AU 767140; I for US 6,307,487).
3. Online codes: no patent found; 2002 publication (I clear).
4. Leopard/RS (reed-solomon-simd): no patent found; RS public since 1960 (I clear; one search on the 2014 FFT basis left for counsel).
5. Recommendation stands: use reed-solomon-simd; project #97 can close as moot, with raptorq-under-non-assert as a documented fallback.

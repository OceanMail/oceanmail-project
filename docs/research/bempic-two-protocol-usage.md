# BEMPIC / BEMPIC-S: why two protocols, and how we'd use them

**Status: forward-looking design discussion — NOT a decision.** This records the
owner's reasoning (Jurgen, 2026-12-04) for *if and how* OceanMail would use a
BEMPIC-family transport, should BEMPIC ever be resurrected. BEMPIC is frozen
(2026-09-02) and its repos are archived; nothing here is scheduled or adopted.
It lives in `docs/research/` deliberately — it is planning rationale, not
history and not a settled ADR.

Related: [ADR-009 — personal traffic & encryption](../decisions/ADR-009-personal-traffic-and-encryption.md),
[ADR-002 — HERMES/Mercury upstream-first](../decisions/ADR-002-hermes-mercury-upstream-first.md),
[`workstreams/regulatory-compliance.md`](../../workstreams/regulatory-compliance.md),
and the preserved BEMPIC naming note in `oceanmail-history`
(`investigations/bempic-notes-2026-12-04/README.md`).

## Names

- **BEMPIC** = Bandwidth-Efficient Messaging Protocol for Intermittent
  Connectivity — the base, **non-encrypted** protocol.
- **BEMPIC-S** = the **encrypted/secure** sibling ("BEMPIC, Secure"; HTTP→HTTPS
  analogy). This is Jurgen's chosen name (2026-12-04).

These are framed as **two sibling protocols**, not one protocol with an optional
encryption switch.

## Why two protocols instead of one with encryption as an option

Whether traffic is encrypted over the wire changes design decisions at many
layers at once. A single protocol that tries to serve both ends up optimal at
neither. Concretely, the encrypt-vs-plaintext choice flips:

- **Padding / traffic-shaping.** Padding the opening exchange to hide queue
  depth only helps when content is encrypted — it hides *size*, not *content*,
  so on a plaintext link it is wasted bytes. (A plaintext-optimized protocol
  should not carry it; an encrypted one can, and ideally fills the fixed block
  with real low-priority payload first, filler only for slack — see the padding
  refinement in the upstream-ideas note.)
- **Catalog / difference-discovery.** A per-hop "do you already have this piece,
  by fingerprint?" exchange is efficient but **leaks metadata in cleartext**
  (who holds what, sizes, cadence). Inside an encrypted envelope it is safe; in
  plaintext it may be unacceptable or must be coarsened — a different design.
- **Compression.** Compression must happen *before* encryption, and shared
  trained dictionaries interact differently with an encrypted vs. plaintext
  framing; the ordering and dictionary-negotiation design diverge.
- **Receipts / evidence.** What a receipt can reveal, and whether it can be
  authenticated end-to-end, differs with and without encryption.

Building BEMPIC (plaintext-optimal) and BEMPIC-S (encryption-optimal) as
siblings lets each be clean and efficient for its case instead of one design
compromised to straddle both.

## How we'd use them — operate across both regulatory regimes

The payoff is not merely a legal fallback; it is an **operational capability**:

- Where the band / frequency allocation **permits encryption**, deploy
  **BEMPIC-S**.
- On bands where encryption is **prohibited** — notably amateur/**HAM**
  allocations — deploy the leaner **BEMPIC**.

Each protocol is optimal for its regime, and selecting the right one for the
carrier in use is a deliberate deployment feature, not a degraded mode of a
single encryption-first design. If OceanMail expands onto HF frequencies where
encryption is lawful, it gains confidentiality there; on HAM it keeps a clean,
efficient, compliant plaintext protocol.

**Feasibility gates design.** Whether link-layer encryption is permitted is
carrier-dependent and is itself an open regulatory question (see
`workstreams/regulatory-compliance.md`). The regime a deployment operates under
decides which protocol is lawful there — which is the whole reason to carry
both.

## The ADR-009 reconciliation question (must be settled before adoption)

ADR-009 governs personal (Band 2) traffic and encryption. It states that if
encryption is adopted, the deployed personal path must have **"no plaintext
transmission capability, fallback mode, downgrade setting, or negotiation
outcome,"** and that encryption "is not a user choice or a per-connection
negotiation between plaintext and encryption." It *also* allows the project to
"deliberately select a plaintext Band 2 deployment" if encryption is not
practical.

The two-protocol idea must be reconciled with that, and the distinction is the
crux:

- **Permitted reading:** choosing BEMPIC vs. BEMPIC-S is a **deployment-/carrier-
  regime selection** made deliberately for a given band, not a per-connection
  negotiation or silent downgrade inside one deployment. That looks compatible
  with ADR-009's "deliberately select a plaintext deployment" clause.
- **The risk ADR-009 guards against:** a single personal-traffic deployment that
  can *downgrade or negotiate* to plaintext. BEMPIC-S must never fall back to
  BEMPIC on the same path; the selection must be fixed per deployment/carrier,
  not dynamic per connection.

**Open question for the owner / a future ADR:** is "run BEMPIC-S on encryption-
legal HF and BEMPIC on HAM" a *deliberate per-carrier deployment selection*
(allowed by ADR-009), or does operating both across carriers constitute the
kind of plaintext fallback/negotiation ADR-009 forbids for personal traffic?
Settle this — and the underlying encryption-feasibility finding — before any
BEMPIC/BEMPIC-S work is specified. Note too that ADR-009 keeps Bands 0/1/3
public (unencrypted) regardless; the encryption choice is specifically about
Band 2 personal traffic.

## Decision status

Frozen-BEMPIC reactivation remains gated (reactivate only if it beats the HERMES
`UUCP + uuxcomp` baseline under real constrained-link conditions — ADR-002 /
the pinned catalog-layer question). If pursued, this two-protocol framing, the
BEMPIC-S name, and the ADR-009 reconciliation above should drive to an
`oceanmail-project` ADR, not a code change.

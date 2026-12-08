# ADR-022 — Sealed-object cryptography and format for ADR-016

Status: ACCEPTED (owner chose option A on project issue #36, 2026-12-07 16:00 AKST: "written as a short ADR-016 follow-up before code").
Date: 2026-12-08
Authority: owner.
Builds on: ADR-016 (Station keys, sealed objects, Server-signed key directory), ADR-009 (encryption scope), ADR-021 (format versions).

Related: project issue #36 (the question), #35 (Station–Server contract, ADR-023), #38 (what an OCP item is), Station PR #50 (non-crypto parts of ADR-016).

## Context

ADR-016 fixed the design (one sealed object per message, its content key wrapped to every destination Station and the Server, a Server-signed offline key directory) but selected no algorithm or encoding. Per-recipient overhead matters: the measured lab HF link carries a few bytes per second.

## Decision

1. **Key wrap: HPKE** (RFC 9180), base mode, suite X25519 / HKDF-SHA256 / ChaCha20-Poly1305. Each recipient (destination Station, Server) gets its own wrap of one random 256-bit content key. Overhead per recipient is about 32 bytes (encapsulated key) + 32 bytes (wrapped key) + 16 bytes (tag), plus a short key id.
2. **Payload: ChaCha20-Poly1305** under the content key, one nonce per object.
3. **Sender signature: Ed25519** by the sending Station's signing key over the object header and ciphertext, so recipients and the Server can tell which Station sealed it.
4. **Key records:** each Station's X25519 encryption key and Ed25519 signing key are published in records signed by the Server's Ed25519 directory key, as ADR-016 says. A record carries at least: Station id, key ids, public keys, valid-from, valid-until, and a revoked flag or revocation reference.
5. **Encoding: CBOR** (RFC 8949), deterministic encoding for everything that is signed.
6. **Versioning and agility:** every sealed object and key record starts with a format version byte (ADR-021: format versions are their own). This ADR defines version 1 with exactly the suite above. Any other algorithm needs a new format version through an ADR; receivers reject unknown versions and never negotiate suites inside a version.
7. **Libraries:** small, maintained, audited Rust crates (for example the RustCrypto HPKE, `chacha20poly1305`, `ed25519-dalek`, `x25519-dalek`, `ciborium`); the exact crates are chosen in the implementing PR and pinned in `Cargo.lock`.

## Consequences

- Station and Server code for sealing, key records, notices and signature checks is unblocked (Station PR #50 left these out).
- Byte counts above are estimates from the specifications, not measurements; the implementing PR should measure them on real objects.
- Whether sealed objects may travel over a given HF band is still governed by ADR-009 and the HF regulatory research (research #4). This ADR chooses the format only; it does not decide where encryption is used on air.
- Key custody of the Server's directory key stays deferred (hosted HSM decision, Server key custody notes).

## Rejected

- **age** (`rage`): native multi-recipient, but larger text stanzas per recipient and no sender signature.
- **OpenPGP** (Sequoia, rPGP): larger packets and a much larger code and parsing surface.

# ADR-024 — Station hardware UID and name lock

Status: PROPOSED
Date: 2026-12-08
Authority: owner.
Builds on: ADR-013 (Station LAN CA), ADR-017 (`oceanmail.fyi` Station names), ADR-023 (Server-issued Station certificate, operator-approved registration).

Related: Station issue #53 (Station CA name constraints, answered option C on 2026-12-07 18:45 AKST).

## Context

The owner chose per-Station name constraints for the Station CA (#53, option C). The CA may sign only LAN addresses, `.local`, `home.arpa`, and its own `<station>.oceanmail.fyi`. That choice is safe only if a Station's name rarely changes, because a rename needs a new Station CA and every paired device must pair again. The owner's rule (2026-12-07 20:01 AKST): a Station name is locked. Unlocking it needs a code from OceanMail, which is issued only after the owner proves who they are. The Station must accept the code without Internet access. The Station has a UID that never changes with its name, like the MMSI of a DSC radio. The UID is bound to hardware and cannot be changed. The owner gave Sophos tamper protection as a model.

## Decision

1. **Station UID.** Each Station generates a non-exportable identity key inside a hardware root: a TPM 2.0 or a secure element. The UID is derived from that key's public half. Display form: a short numeric or base32 form for reading over a phone call, plus the full fingerprint. The UID never changes when the Station is renamed. The Server records it at registration (ADR-023), next to the Station certificate.
2. **Name lock.** After first registration the Station name is locked. The Station refuses a rename unless it is given a valid unlock code.
3. **Unlock code.** OceanMail issues the code from the Server. The code binds:
   - the UID,
   - the new name,
   - the Station's current rename counter.
   The Station verifies the code offline against the OceanMail rename public key, which is shipped in Station firmware. No secret needed to make codes is stored on the Station.
4. **One use, rotating.** A successful rename increments the counter, preferably a TPM NV monotonic counter. The same code never works twice, and an old code cannot be replayed after a rollback.
5. **Issuing.** The owner contacts OceanMail and proves who they are. An operator then issues the code, and the Server logs it in its audit log (UID, old name, new name, counter, operator, time).
6. **After a rename.** The Station creates a new Station CA under the new name's constraints (#53), and every device pairs again. The Server certificate is reissued for the new name. The UID stays the same.

## Consequences

- Hardware demand list: a TPM 2.0 or a secure element is a Station requirement. No board is chosen in this phase.
- Station needs: UID derivation, an unlock-code verifier, a protected counter, and a rename flow in the web UI and console.
- Server needs: rename signing key custody (same direction as the Server key HSM decision), an issuing tool, and the audit log.

## Open questions

- **No TPM.** Should Stations without a hardware root (some ARM boards, the standalone Station on laptops) be refused, or allowed with a weaker UID derived from hardware serials? A derived UID can be copied by anyone with root on the device.
- **Code length.** An Ed25519 signature is 64 bytes, about 103 base32 characters, which is too long to type reliably. Options:
  - (a) Signed token pasted, scanned as a QR code, or loaded as a file through the Station web UI. Recommended: nothing secret lives on the Station.
  - (b) A short code of about 16 characters: an HMAC over the same fields with a per-Station secret sealed in the TPM at registration, and lockout after failed attempts. Easy to read aloud over a satellite phone, but a hardware attack on the TPM would expose the secret.
  - Both could be supported.
- **Identity proof.** What does OceanMail accept? Examples: Server account login plus a callback to a registered phone, vessel documentation, or the original registration secret.

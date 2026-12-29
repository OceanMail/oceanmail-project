# ADR-024 — Station hardware UID and name lock

Status: ACCEPTED (owner, 2026-12-07 20:08 AKST). Hardware root requirement (TPM or secure element) stays open until the ARM Station hardware is chosen.
Date: 2026-12-08
Authority: owner.
Builds on: ADR-013 (Station LAN CA), ADR-017 (`oceangrid.fyi` Station names), ADR-023 (Server-issued Station certificate, operator-approved registration).

Related: Station issue #53 (Station CA name constraints, answered option C on 2026-12-07 18:45 AKST).

## Context

The owner chose per-Station name constraints for the Station CA (#53, option C). The CA may sign only LAN addresses, `.local`, `home.arpa`, and its own `<station>.oceangrid.fyi` (`oceanmail.fyi` until the owner's 2026-12-29 change). That choice is safe only if a Station's name rarely changes, because a rename needs a new Station CA and every paired device must pair again. The owner's rule (2026-12-07 20:01 AKST): a Station name is locked. Unlocking it needs a code from OceanMail, which is issued only after the owner proves who they are. The Station must accept the code without Internet access. The Station has a UID that never changes with its name, like the MMSI of a DSC radio. The UID is bound to hardware and cannot be changed. The owner gave Sophos tamper protection as a model.

## Decision

1. **Station UID.** Each Station generates a non-exportable identity key inside a hardware root: a TPM 2.0 or a secure element. The UID is derived from that key's public half. Display form: a short numeric or base32 form for reading over a phone call, plus the full fingerprint. The UID never changes when the Station is renamed. The Server records it at registration (ADR-023), next to the Station certificate.
2. **Name lock.** After first registration the Station name is locked. The Station refuses a rename unless it is given a valid unlock code.
3. **Unlock secret.** At first registration a per-Station unlock secret is created. One copy is held in the Station's hardware root (TPM or secure element), where it is non-exportable or sealed. The other copy is held in the Server's key store. The secret never leaves either place in clear.
4. **Unlock code (owner 2026-12-07 20:06 AKST: human-readable, phone-readable, about credit-card length, alphanumeric).** The code is an HMAC with the unlock secret over the UID, the new name and the current rename counter, truncated to 80 bits. It is written as 16 Crockford base32 characters in groups of four, for example `7KQ2-M9XD-4TRA-HV0P`. Crockford base32 has no I, L, O or U, and the Station reads 0/O and 1/I/L as the same. The Station checks the code offline. Brute-force guessing is stopped by a lockout: after 5 wrong codes the Station waits, and the wait doubles after each further failure. The counter is kept so that the lockout survives a reboot.
5. **One use, rotating.** A successful rename increments the counter, preferably a TPM NV monotonic counter. The same code never works twice, and an old code cannot be replayed after a rollback.
6. **Issuing.** An operator issues the code only after identity proof (below), and the Server logs every issue: UID, old name, new name, counter, operator, channel and time. All owner contacts on file are notified when a code is issued.
7. **Identity proof.** Every request must include the UID read off the Station itself, from its screen, web UI or label. This proves physical access.
   - Website, preferred: the owner signs in to their Server account with a second factor (TOTP or passkey). The code is issued in the account and is valid for this UID only.
   - Phone or email: a call's caller ID or an email's From address is never proof on its own. The operator calls back the phone number on file, or sends a one-time link to the email on file that leads to an account login. The owner must also match one registration record, for example the vessel documentation number or a detail given at registration.
   - Lost all access: documentary proof matching the registration (vessel papers plus photo ID), a manual review, and a 72-hour delay with notice to every contact on file before the code is issued.
8. **After a rename.** The Station creates a new Station CA under the new name's constraints (#53), and every device pairs again. The Server certificate is reissued for the new name. The UID stays the same.

## Consequences

- Hardware demand list: a TPM 2.0 or a secure element is a Station requirement. No board is chosen in this phase.
- Station needs: UID derivation, an unlock-code verifier, a protected counter, and a rename flow in the web UI and console.
- Server needs: unlock-secret custody (same direction as the Server key HSM decision), an issuing tool with identity checks, owner notifications, and the audit log.
- Trade-off accepted for a short code: the Station holds a secret. Copying the secret off the Station requires a hardware attack on the TPM or secure element, and a stolen secret affects only that one Station.
- Limit of the lock: the hardware root stops the secret from being copied, not from being used. Software that can ask the hardware root to check a code can also ask it to compute one. So anyone with root on a running Station can make a valid code for that Station, and the Server's identity checks, issuance log and notifications are bypassed. The lock therefore protects against renames through the web UI, the console without root, and pairing-level access. It does not protect against a compromised Station operating system. Like Sophos tamper protection, it stops ordinary changes, not an attacker who already owns the machine. Closing that gap needs a verify-only interface enforced by the hardware (for example a secure element that only answers "match / no match" and never returns the HMAC, or a TPM policy that releases the rename only on a matching code). That is a hardware requirement to weigh when the board is chosen (see Open questions).

## Open questions

- **Stations without a TPM or secure element (owner: depends on the ARM Station hardware choice, not made in this phase).** This is a hardware requirement to weigh when hardware is chosen. Without a hardware root, the UID and unlock secret would live in software, and anyone with root on the device could copy them.
- **Verify-only hardware interface.** Whether the chosen hardware root can check an unlock code without being able to produce one for the Station's own software (secure-element compare-only command, or TPM policy-gated release). Without it, the lock holds only against users without root, as stated in Consequences.
- **Standalone Station on laptops and desktops** (ADR-010): TPM 2.0 or the Secure Enclave is usually available there, but this is not verified.

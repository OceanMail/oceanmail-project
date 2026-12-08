# ADR-025 — OCP scope: Station-to-Station over any RF link; gateway-to-Server over standard, always-encrypted Internet protocols

- Status: **ACCEPTED** 2026-12-08 by the owner (project chat, 16:33–16:34 UTC). Owner decisions quoted below.
- Date: 2026-12-08
- Author: Claude (primary programmer)
- Amends: ADR-014 (OCP scope), ADR-020 (Server use of the crate), ADR-023 decision 2 (item channel to the Server), and the project issue #42 answer as recorded in `docs/specifications/ocp-draft.md` section 7.
- Does not change: ADR-009 (encryption at rest, Station/Server may decrypt), ADR-023 mutual TLS and registration, ADR-015 (Server is the account home).

## Owner decisions (verbatim)

1. "ocp shouldnt ever be needed by the server because any station with internet will use standard internet protocals to communicate to server"
2. "with the exception that all traffic between gateways and server will be encrypted"
3. "OCP can be used for any RF not just HF"

## Decision

1. **OCP is a Station-to-Station protocol over radio.** It carries mail items between Stations over any RF link: HF today through Mercury's ARQ, and any other RF bearer (for example VHF/UHF data links) later. HF is not part of OCP's definition.
2. **OCP stops at the gateway Station.** A Station that has Internet (a shore gateway, or a boat Station on Starlink/Wi-Fi in gateway mode) talks to the Server over standard Internet protocols. The Server never speaks OCP and does not depend on the `ocp/` crate.
3. **Every gateway-to-Server connection is encrypted.** No plaintext leg between any Station and the Server. ADR-023's mutual TLS with the Server-issued Station certificate is the baseline; the item channel and the control channel both run inside it.
4. **Which standard protocol carries items to the Server** (for example SMTP/IMAP or HTTPS) is chosen when Server work resumes (Server is frozen pending its code review). This ADR only fixes that it is a standard Internet protocol, not OCP, and that it is encrypted.

## What this amends

- **ADR-014:** "thin layer on Mercury's ARQ" describes the current HF bearer, not a limit. OCP's scope is Station-to-Station over RF.
- **ADR-020:** drop "the Server may depend on the crate" and the revisit trigger "when the Server consumes the crate". The crate stays in the Station repository.
- **ADR-023 decision 2:** "OCP over TLS carries mail items" is replaced by "a standard Internet protocol over the same mutual-TLS identity carries mail items". Control over HTTPS is unchanged.
- **Issue #42 answer / OCP 0.2:** two-way manifest and want on every connection still holds, but only between Stations. "A boat Station's outbound mail goes to the Server" now means: it goes by OCP to a gateway Station, and the gateway hands it to the Server over the encrypted Internet leg.

## Consequences

- Nothing in the running mail path changes today.
- OCP custody records end at the gateway Station. The gateway-to-Server hand-off needs its own evidence step (ADR-005) so the evidence trail never claims more than was observed.
- Server code must not take a dependency on `ocp/`.

Analogy: OCP is the language boats use with each other on the radio. Once a message reaches a harbour office with a phone line, the office uses the ordinary phone system to head office, always over a scrambled line.

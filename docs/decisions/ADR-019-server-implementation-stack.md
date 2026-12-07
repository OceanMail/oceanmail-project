# ADR-019 — Server implementation stack: Rust, axum, PostgreSQL

Status: PROPOSED. Owner confirmed the stack choice 2026-12-07 (AKST); acceptance of this record pending.
Date: 2026-12-07
Authority requested: owner.
Builds on:
- ADR-003 and the backend decomposition (six logical service domains, one deployable to start);
- ADR-006 (central Internet mail boundary on the Server);
- ADR-009 (Band 2 encrypted; the Server may decrypt; encrypted at rest; signed updates per project PR #28);
- ADR-014 (OCP; "same protocol over plain TCP" for gateway-to-Server).

Related: project issue #34 (stack question; owner answer recorded there 2026-12-07 04:39 UTC, confirmed by the owner in the project thread 2026-12-07 19:55 UTC), #35 (Station–Server contract, open), #39 (home of the Rust OCP code, open), #47 (Server integration items); Server PR #7 (skeleton on this stack).

## Context

`oceanmail-server` held documentation only. No ADR chose a language, framework or database, so any bootstrap code would pick them by default, and they are expensive to undo. The Station is Rust with axum; OCP has a Rust implementation in review (Station PR #49); ADR-016 sealing and key-record code will be needed on both Station and Server.

Options considered (project #34): A) Rust + axum + PostgreSQL; B) Rust + axum + SQLite first, PostgreSQL later; C) another language (Go or Python) for its SMTP ecosystem.

## Decision

1. **Language and HTTP stack: Rust and axum,** the same as the Station, with the same pinned toolchain policy and the same zero-tolerance CI (rustfmt, clippy with warnings denied, `cargo audit`).
2. **Database: PostgreSQL** from the start (no SQLite stage).
3. **Mail edge stays Postfix.** The public SMTP/MX edge is Postfix; the Rust service sits behind it (LMTP or a policy/milter hook). The exact hand-off is decided with the mail-path work, not here.
4. **One deployable first.** Modules map to the six logical service domains so they can be split later; no early microservices.
5. **Shared code with the Station** (OCP, ADR-016 sealing and key records) is allowed as shared crates; where that code lives is decided under #39.

## Not decided here

- The Station–Server contract and authentication (#35).
- Server key custody (hosted HSM direction, deferred) and therefore whether any signing or CA key may sit on the Server's disk.
- Encryption at rest for stored mail (ADR-009 applies; no Server code may store mail unencrypted on main).
- Hosting beyond the existing Hetzner VPS.

## Consequences

- Server PR #7 (skeleton) and #9 (accounts) fit this record and can merge once it is accepted.
- Server PRs that depend on the open items above (#10 Station registry and CA, #12 ADR-015 account home, #13 inbound mail storage, and their followers) stay held until those decisions exist.
- One language across Station and Server: shared review, shared tooling, shared crates.

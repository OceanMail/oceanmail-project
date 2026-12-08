# ADR-020 — The production Rust OCP is a workspace crate in the Station repository

Status: ACCEPTED (owner chose this option 2026-12-07 11:54 AKST in the project thread).

Amended by [ADR-025](ADR-025-ocp-scope-rf-only-and-encrypted-gateway-server-leg.md) (2026-12-08): the Server does not use the OCP crate; Server references below are void.
Date: 2026-12-07
Authority: owner.
Builds on:
- ADR-014 (OCP is the transport layer; its Acceptance leaves "the production Rust implementation and its repository" to its own ADR);
- ADR-019 (the Server is Rust too, so Station and Server can share crates).

Related: project issue #39 (the question), Station PR #49 (Rust OCP 0.1, off by default) and #60 (conformance and damage tests, stacked on #49), `docs/specifications/ocp-draft.md`.

## Context

The Rust OCP 0.1 started as module `src/ocp` inside the Station daemon crate. ADR-014 required a decision on where the production implementation lives before it lands. Options (project #39): A) a module in the Station crate; B) a workspace crate in the Station repository; C) a separate repository.

## Decision

1. OCP lives in the Station repository as its own workspace crate, `ocp/` (package `oceanmail-ocp`).
2. The Station daemon depends on it and re-exports it as `oceanmail_station::ocp`; the Server (ADR-019) and any future tool may depend on the crate without pulling in the Station daemon.
3. The workspace's default members include the crate, so the Station's existing CI (build, tests, clippy, audit) covers it.
4. OCP stays a 0.x prototype until the owner declares 1.0 (ADR-014 versioning). Switching the Station from C1 to OCP remains a separate step.
5. Revisit a separate repository when the Server consumes the crate and cross-repository version pinning becomes a real cost.

## Consequences

- Station PRs #49 and #60 are restructured accordingly and may merge.
- One repository while the spec still changes: a spec change and its code change land together.
- The Server will depend on the crate by git path or tag until the revisit point above.

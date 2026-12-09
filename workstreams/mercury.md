# Mercury Workstream

## Purpose

Use and validate the upstream Mercury HF modem as OceanMail 0.2's constrained-link foundation, without creating an unnecessary permanent downstream fork.

## Primary repository

`OceanMail/oceanmail-station`

## Current state

HERMES and UUCP are gone from OceanMail. The owner dropped UUCP and NNCP on 2026-12-07 ([DECISIONS.md](../DECISIONS.md), [ADR-014](../docs/decisions/ADR-014-thin-framing-custody-layer-on-mercury-arq.md)), and Station PR #94 removed the HERMES/UUCP path, its pins and the laboratory HERMES patch on 2026-12-08. Only Mercury remains upstream.

OCP (OceanMail Custody Protocol) is the transport on Mercury. It talks to Mercury's existing TCP TNC interface (control and data ports), with no Mercury fork or change, and relies on Mercury's ARQ for in-session delivery and ordering ([ADR-014](../docs/decisions/ADR-014-thin-framing-custody-layer-on-mercury-arq.md), [OCP draft](../docs/specifications/ocp-draft.md)). OCP runs Station-to-Station over RF only ([ADR-025](../docs/decisions/ADR-025-ocp-scope-rf-only-and-encrypted-gateway-server-leg.md)). Exact Mercury pins and harnesses are component-local Station truth.

Evidence so far is simulated or laboratory only (Mercury simulated constrained transport, S0 simulator). Physical-radio validation is still deferred; see `CURRENT_STATE.md` and the [regulatory workstream](regulatory-compliance.md).

## Policy

- upstream first;
- exact accepted pins;
- explicit, narrow, auditable downstream deltas;
- preserve upstream licenses;
- contribute upstream where practical;
- do not vendor/fork implementation merely for convenience;
- no second reliability layer above Mercury's ARQ (ADR-002, ADR-014).

## Upstream relationship

Mercury, like HERMES, comes from Rhizomatica. On 2026-09-08 Rhizomatica maintainer Rafael Diniz invited OceanMail to contribute generally useful changes through upstream pull requests and issues, confirmed that maritime/mobile operation is of interest, and named automatic gateway selection as a wanted capability. This is a collaboration opening, not acceptance of any OceanMail behavior as upstream architecture. Preferred collaboration is written and asynchronous (focused GitHub issues/pull requests and email); a live call is not a project dependency.

## M4P reference assessment

Written while HERMES/UUCP was the baseline (checked 2026-09-11). Read "HERMES/UUCP" below as the former path; the reasoning about not duplicating link reliability now applies to OCP on Mercury ([ADR-014](../docs/decisions/ADR-014-thin-framing-custody-layer-on-mercury-arq.md)).

M4P is not part of the active OceanMail 0.2 stack. The former mandatory `OceanMail -> BEMPIC -> M4P -> DataLink` architecture is superseded, and later upstream M4P progress does not displace the proven HERMES/Mercury/Taylor UUCP baseline.

Useful M4P design inputs for later OceanMail work include:

- knowledge-driven dissemination, freshness, spacing, and redundant-advertisement suppression for possible GRID / CONTROL state;
- a typed link contract in which adapters report medium facts such as endpoint sets, collision domains, send outcomes, delivery confirmation, and payload-budget opportunities while higher layers own belief and policy;
- strict evidence separation: link acceptance (`sent`) is not peer delivery, peer receipt is not far-side mailbox acceptance, and none of those is human-read proof;
- the principle that prolonged silence must not deadlock future link attempts.

Two M4P ideas remain **unresolved OceanMail candidates**, not accepted behavior:

- origin-authored permitted-transport constraints that intermediates may narrow but never widen;
- adapting silent-link scheduling fallback to future Station rendezvous/call policy.

M4P fragment spacing, transmission receipts, and retransmission machinery are not to be duplicated above Mercury/HERMES/UUCP. Mercury and the connected link own modem/ARQ behavior; Taylor UUCP and the mail path own durable multi-day work and interruption recovery; Station correlates policy and evidence around those authoritative stores.

### Requirements not supplied by the active lower-layer baseline

HERMES/Mercury does not itself define OceanMail's future open-network identity, independently administered trust/federation, service and gateway discovery, relay selection, reputation, or opportunistic multi-hop policy. These remain GRID / CONTROL questions, and global multi-hop remains deferred until measured need justifies it.

M4P does not currently remove those questions for OceanMail. Its public specification uses persistent global UIDs mapped to compact deployment-local 8/16-bit addresses inside a static `network_id`; it describes network coordination rather than a global routing protocol. Cross-`network_id` federation, independently verifiable public identity/admission, rolling wire-protocol evolution, and application Message Type coordination are not defined for OceanMail's prospective public-network scope. Its approximately 7.4-hour maximum packet TTL is also a poor fit for some multi-day maritime contacts, while the current UUCP baseline naturally retains durable work longer.

### Historical public-network requirements retained for evaluation

The OMGP-era concept remains requirements evidence, not a current implementation plan. If broader GRID / CONTROL scope is reopened, evaluate whether a proposal can support independently administered vessels, shore stations, buoys, relays, and autonomous systems that encounter one another without shared advance provisioning; operate across radio, connected HF, acoustic, IP, or multiple modalities; retain useful work through multi-day contact gaps; coexist across upgrade schedules; discover suitable services/gateways rather than require one fixed destination; age stale reachability quickly and suppress redundant signaling; and preserve very low constrained-link overhead. This does not authorize speculative worldwide mesh implementation before the project's evidence gate is met.

A two-level federation model remains a candidate, not a decision: persistent cryptographically derived global identity for discovery/trust plus compact temporary aliases within a neighborhood, realm, or contact session. Any future scope translation must preserve original source/message identity, deduplication, and security context rather than merely rewrite a short address; no OceanMail identity, address, discovery, or wire format has been selected.

### Verified upstream snapshot

As checked on 2026-09-11:

- M4P specification `main` includes the merged knowledge-driven forwarding/DataLink/receipt work at `2eca9e8`; release `v0.3` predates that merge.
- [PR #3](https://github.com/Poseidons-Forge/m4p-spec/pull/3), the no-wire-change silent-link scheduling fallback, remains open.
- The public specification is CC BY 4.0. Its README describes the separate software implementation as Apache 2.0; M4P is not AGPL. The referenced `m4p-rs` implementation was not publicly accessible for independent inspection.
- OceanMail's broader design feedback was posted in the maintainer-requested [OceanSoft forum thread](https://forum.oceansoft.org/t/introducing-m4p-an-open-protocol-for-delay-tolerant-maritime-mesh-networking/46/3).

Revalidate all upstream state, licenses, releases, and implementation availability before any future dependency decision.

## Outstanding work

- keep Mercury pins current and any downstream delta explicit, narrow and provenance-tracked;
- raise generally useful Mercury findings from OCP work upstream through focused issues/pull requests;
- security/account/API work before broader LAN/product exposure;
- later physical-radio validation;
- measure other transports where justified (OCP on RF bearers other than HF is Future under ADR-025);
- design GRID / CONTROL identity, federation, service/gateway discovery, and relay policy only in bounded evidence-gated phases;
- resolve end-to-end permitted-transport and silent-link attempt semantics before implementation;
- revisit M4P or other multi-hop layers only if measured limitations justify added complexity and the ADR-002 evaluation gate is satisfied. BEMPIC no longer resumes as its own protocol: since 2026-12-06 (ADR-014) its requirements are candidate later OCP versions.

## History: HERMES/UUCP (retired 2026-12-08)

This page was the HERMES / Mercury Integration Workstream (`workstreams/hermes-mercury.md`) until project issue #81.

- **2026-09-03:** OceanMail 0.2 adopted HERMES/Mercury upstream-first (ADR-002). The path was Postfix → HERMES `uuxcomp` → Taylor UUCP → HERMES `uucpd`/`uuport` → Mercury.
- **Through Phase 4I:** Station proved the no-radio path (standard mail, Postfix, HERMES compression/UUCP, Taylor UUCP, Mercury simulated transport, remote mailbox receipt evidence, returned receipt correlation). The mail-compression lab also pinned `spmfilter/libcmime` 0.2.2 with a small build-time edit.
- **Phase 4I defect:** the pinned HERMES VARA/Mercury bridge let retired UUCP tail bytes survive into the next session (`OOOOOO` where Taylor's `Shere` greeting belonged). OceanMail carried a tracked laboratory patch draining that tail at old-session cleanup ([Station PR #3](https://github.com/OceanMail/oceanmail-station/pull/3), 2026-09-26). The fix was never accepted upstream; with HERMES removed, upstreaming it is no longer OceanMail work.
- **2026-09-08:** upstream exchange with Rhizomatica (above), which also covered the `hermes-gui` (Angular) versus `hermes-frontend` (Next.js) transition.
- **2026-12-06/07:** OCP chosen as the transport on Mercury (ADR-014); UUCP and NNCP dropped.
- **2026-12-08:** Station PR #94 removed the HERMES/UUCP path.

The full former text is in Git history of `workstreams/hermes-mercury.md`.

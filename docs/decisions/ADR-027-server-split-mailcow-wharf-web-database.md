# ADR-027 — Server split: mailcow, the Wharf, web server and database

Status: **ACCEPTED** 2026-12-29 (owner, Q92). Ten items below are owner decisions (1 to 6 on 2026-12-09, 7 to 10 on 2026-12-20). Proposed 2026-12-09.
Date: 2026-12-09
Related: project issue [#112](https://github.com/OceanMail/oceanmail-project/issues/112) (owner direction and answers 2026-12-09, Q26c findings), owner question Q25 (Server keys on disk), project issue [#35](https://github.com/OceanMail/oceanmail-project/issues/35) (Station–Server contract, decided in ADR-023), oceanmail-server issues #20 to #28.
Owner record: decisions 1 to 4 are recorded on project #112. Decisions 5 and 6 and the per-user auth note were given to the coordinator after #112 and were first posted on the squad-ops owner log (squad-ops #2, a private operations repository, now retired). Their text is kept in [`docs/history/squad-ops-record.md`](../history/squad-ops-record.md): decision 5 (R1), decision 6 (R2), per-user auth note (R3).
Builds on / amends (see "What this amends"): ADR-006, ADR-009, ADR-011, ADR-015, ADR-016, ADR-017, ADR-019, ADR-023, ADR-025.

## Context

Until now the project treated the Server as one Rust service behind a Postfix mail edge (ADR-019). On 2026-12-09 the owner described the Server as several parts (project #112, Jurgen 05:56Z, verbatim):

> "the server is now multiple parts, mailcow is the internet email box for oceanmail.fyi Wharf or The Wharf is the server that communicates directly with the gateway stations, and sits between mailcow and the grid. and then the webserver, and the database."

This ADR records that split and the owner decisions made with it, including where the never-deleted copy lives (decision 5) and how the Wharf reaches mailcow mail (decision 6). Other points of the Server design stay listed under "Other open points".

## Components

| Component | Role |
|---|---|
| **mailcow** | The Internet mailbox for `oceanmail.fyi`: public SMTP/MX in and out, and Internet-side mailboxes. |
| **The Wharf** | The service that talks directly to gateway Stations, between mailcow and the Grid. Today's `oceanmail-server` code is the Wharf. |
| **Web server** | Public web role. Its scope is not decided here. |
| **Database** | PostgreSQL (ADR-019). The never-deleted mail copy is in mailcow, not here (decision 5). |

## Decided (owner, 2026-12-09)

1. **mailcow is the Internet mailbox for `oceanmail.fyi`.** (Owner 05:56Z.) `oceanmail.fyi` is the mail-address domain "for now": current and revisitable (owner 05:59Z; consistent with ADR-011's working domain). **Changed 2026-12-29 (owner, Q93):** the mail-address domain is `omail.fyi`; `oceanmail.fyi` is for the website and servers.
2. **The Wharf talks to the gateway Stations.** The Wharf is the Station-facing service and sits between mailcow and the Grid (owner 05:56Z). Station-to-Server in ADR-023 and gateway-to-Server in ADR-025 now mean Station-to-Wharf. The Wharf never speaks OCP (ADR-025 unchanged).
3. **Server keys on disk are lab only (Q25).** The existing Station CA key, the key directory signing key and any at-rest mail key may sit on Server disk only as an interim: owner-only `0600` files checked at start (the same rule ADR-013 set for the Station's own LAN CA key; the Server's Station CA here is the one from ADR-023 §1), lab and development only. No production Server until the HSM custody decision (owner 05:59Z, project #112).
4. **Strict mailcow filtering happens before the Wharf.** mailcow does very strict spam filtering, virus scanning and content scrubbing before any mail reaches the Wharf (owner 06:04Z, REQUIRED). This replaces the earlier wording that spam filtering is Server-only by placing it in mailcow. The scrubbing scope is open (see "Other open points").
5. **The never-deleted copy lives in the mailcow mailbox.** (Owner 21:54Z, squad-ops #2; [`docs/history/squad-ops-record.md`](../history/squad-ops-record.md) R1.) ADR-015's Server copy of each user's mail, never deleted by delivery, is that user's mailcow mailbox. Stations hold synced replicas, and the Wharf is the sync conduit between them. This settles the question the owner leaned on at 06:04Z (mailcow) and matches the coordinator's working direction (06:24Z).
6. **Q26c: the Wharf reads mailcow over IMAP as a Dovecot master user, and mailcow stays unmodified.** (Owner 21:54Z, squad-ops #2; [`docs/history/squad-ops-record.md`](../history/squad-ops-record.md) R2.) The question (owner 06:43Z) was whether the Wharf can get full mail access to mailcow and whether mailcow should be modified. Findings (project #112, 11:09Z, mailcow-dockerized tag `2026-11b`): the mailcow REST API has no route to list, read, flag or delete messages; Dovecot master-user IMAP is supported. Decided:
   - mailcow is used **unmodified** as a component. OceanMail settings go only in update-safe override files, not in mailcow's tracked files.
   - **Wharf message access** is Dovecot master-user IMAP, with TLS whenever it crosses hosts. This replaces the earlier proposal (05:59Z) of "no IMAP between them", and one master-user credential is used rather than per-user app passwords.
   - The master-user credential is a Server key under decision 3 (Q25): lab-only on disk until the HSM custody decision.
   - **Per-user auth: revisit only if needed (decision 10, 2026-12-20).** Earlier note: (Owner 21:56Z, recorded by the coordinator on squad-ops #2; [`docs/history/squad-ops-record.md`](../history/squad-ops-record.md) R3, with the questions to bring back.) The master user is the decided access method for now; whether the Wharf should instead authenticate per user is to be revisited near Wharf 1.0 and is not decided here.
   - Working design under this decision, for review rather than separately decided: the mailcow REST API for provisioning only (accounts, mailboxes, transports, spam scores). Mail paths between mailcow and the Wharf are now settled by decision 8 and the 2026-12-17 ruling in `DECISIONS.md` (new mail reaches the Wharf only over IMAP after mailcow files it; the LMTP intake carries no user mail in production).

## Decided (owner, 2026-12-20)

7. **Client access ashore goes through the Wharf, with OceanMail's own apps only.** (Owner Q30, 2026-12-11 18:07Z to 18:11Z; reconciled here 2026-12-20.) Users with Internet access reach their mailcow mailbox through the Wharf, the same way they reach mail through a Station on the Grid. No generic mail apps, no mailcow webmail, no per-device login. The Wharf reuses the Station's client-facing mail-access code, so clients speak one interface to either endpoint, and the custom client handshake lives there (it deters generic apps; it is not a security control). Any future webmail to mailcow also goes through the Wharf. Option A (dual IMAP, direct mailcow access) is not taken. **Amended by ADR-029 (2026-12-20):** clients talk only to Stations; users ashore use an Internet Station, which reaches mailcow through the Wharf.
8. **Wharf to mailcow for Internet-bound mail is authenticated SMTP submission.** (Owner 2026-12-20 22:05Z.) The Wharf submits as a dedicated relay account. Internet-bound mail is the simplest path: the Wharf's only job there is to turn OMail into standards-compliant email; mailcow does the rest.
9. **HSM custody is deferred to Server version 0.5.** (Owner 2026-12-20 22:05Z.) Decision 3 (keys on disk, lab only) stands until then.
10. **The Dovecot master user stays.** (Owner 2026-12-20 22:05Z.) Per-user Wharf authentication is no longer scheduled for Wharf 1.0; it is revisited only if a need appears. This replaces the "revisit near Wharf 1.0" note in decision 6.

## Other open points (listed, not decided)

- **Content scrubbing scope.** Which content mailcow scrubs (for example active content, macros, remote content, attachment types). The Q26c findings note that mailcow scores, rejects, quarantines or tags mail but does not strip or rewrite content, so real scrubbing would need a Wharf-side step or an added filter. Also to settle: which direction of mail is filtered where, since mail the Wharf submits as an authenticated account gets weaker checks.
- **Client access design.** Settled by ADR-029 (Internet Station).
- **Web server scope**, including whether a public (web) key directory endpoint is needed beside the Wharf's Station-facing one, and which component would own it.
- The owner's delete and tombstone rules from project #112 (06:24Z to 06:36Z) are not restated here; recording them where they belong is follow-up work.

## What this amends

Each amendment takes effect when this ADR is accepted. ADR-019, ADR-009/ADR-015, ADR-023/ADR-025 and ADR-017 are the amendments named in project #112; ADR-006, ADR-011 and ADR-016 are added by this draft for review.

- **ADR-019** (one Rust binary behind a Postfix edge): the Postfix edge becomes mailcow; the Rust service is the Wharf.
- **ADR-006** (central public Internet mail boundary): the boundary is mailcow.
- **ADR-009 / ADR-015** (Server copy and at-rest encryption): the Server copy is the user's mailcow mailbox (decision 5). How that copy is protected at rest, in the Wharf or moved to mailcow, is still to be settled under oceanmail-server #22.
- **ADR-023 / ADR-025** (Station↔Server, ADR-023 deciding project #35): read as Station↔Wharf.
- **ADR-016** (Server-signed key directory): the Wharf serves it to Stations; its signing key falls under Q25.
- **ADR-011 / ADR-017**: superseded 2026-12-29 by the owner's domain decision (Q93): `omail.fyi` addresses, `oceanmail.fyi` website and servers, `oceangrid.fyi` Stations.

## Effect on oceanmail-server issues

Drafter's assessment for review, not a decision:

- Wharf work: the key directory (#21; keys under Q25), Station certificate renewal (#24), and the delivery queue following grant changes (#26).
- Unblocked by decision 5: at-rest mail encryption (#22, in the Wharf or moved to mailcow) and protecting the Server copy (#25), which now concern the copy in the mailcow mailbox.
- Already Wharf code, unchanged by the split: #23 (addressed by oceanmail-server PR #29) and the Station disable/enable command and test gaps (#28).
- Docs (#27) follow this ADR once accepted.

## Consequences

- `oceanmail-server` is the Wharf. Public SMTP, Internet mailboxes and spam/virus filtering move to mailcow rather than being built in Rust.
- mailcow is run unmodified (decision 6), so mailcow updates stay routine.
- Until the HSM decision, any Server with keys on disk is lab only.

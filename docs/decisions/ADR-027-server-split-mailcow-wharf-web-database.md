# ADR-027 — Server split: mailcow, the Wharf, web server and database

Status: **PROPOSED** 2026-12-09. Four items below are owner decisions; two questions are OPEN with current recommendations. Nothing here is accepted as a whole until the owner accepts this ADR.
Date: 2026-12-09
Related: project issue [#112](https://github.com/OceanMail/oceanmail-project/issues/112) (owner direction and answers 2026-12-09, Q26c findings), owner question Q25 (Server keys on disk), oceanmail-server issues #20 to #28.
Builds on / amends (see "What this amends"): ADR-006, ADR-009, ADR-011, ADR-015, ADR-016, ADR-017, ADR-019, ADR-023, ADR-025.

## Context

Until now the project treated the Server as one Rust service behind a Postfix mail edge (ADR-019). On 2026-12-09 the owner described the Server as several parts (project #112, Jurgen 05:56Z, verbatim):

> "the server is now multiple parts, mailcow is the internet email box for oceanmail.fyi Wharf or The Wharf is the server that communicates directly with the gateway stations, and sits between mailcow and the grid. and then the webserver, and the database."

This ADR records that split, the owner decisions made with it, and the two questions still open. It does not settle the Server's storage design; that is left to a larger Server design discussion.

## Components

| Component | Role |
|---|---|
| **mailcow** | The Internet mailbox for `oceanmail.fyi`: public SMTP/MX in and out, and Internet-side mailboxes. |
| **The Wharf** | The service that talks directly to gateway Stations, between mailcow and the Grid. Today's `oceanmail-server` code is the Wharf. |
| **Web server** | Public web role. Its scope is not decided here. |
| **Database** | PostgreSQL (ADR-019). Which component's data lives where depends on open question 2. |

## Decided (owner, 2026-12-09)

1. **mailcow is the Internet mailbox for `oceanmail.fyi`.** (Owner 05:56Z.) `oceanmail.fyi` is the mail-address domain "for now": current and revisitable (owner 05:59Z; consistent with ADR-011's working domain).
2. **The Wharf talks to the gateway Stations.** The Wharf is the Station-facing service and sits between mailcow and the Grid (owner 05:56Z). Station-to-Server in ADR-023 and gateway-to-Server in ADR-025 now mean Station-to-Wharf. The Wharf never speaks OCP (ADR-025 unchanged).
3. **Server keys on disk are lab only (Q25).** The existing Station CA key, the key directory signing key and any at-rest mail key may sit on Server disk only as an interim: owner-only `0600` files checked at start (as the ADR-013 Station CA), lab and development only. No production Server until the HSM custody decision (owner card, 05:58Z).
4. **Strict mailcow filtering happens before the Wharf.** mailcow does very strict spam filtering, virus scanning and content scrubbing before any mail reaches the Wharf (owner 06:04Z, REQUIRED). This replaces the earlier wording that spam filtering is Server-only by placing it in mailcow. The scrubbing scope is open (see "Other open points").

## OPEN questions (owner to decide)

### Q26c — How the Wharf gets mail access

Question (owner 06:43Z): can the Wharf get full mail access to mailcow, and should mailcow be modified or used as a Wharf component?

Findings (project #112, 11:09Z, checked against mailcow-dockerized tag `2026-11b`): the mailcow REST API covers administration and provisioning only and has no route to list, read, flag or delete mailbox messages. Dovecot master-user IMAP is supported by mailcow. A doveadm HTTP API is not set up by mailcow.

**Current recommendation (PROPOSED, not decided):**

- Use mailcow **unmodified** as a component. OceanMail settings go only in update-safe override files, not in mailcow's tracked files.
- **Wharf message access:** Dovecot master-user IMAP, with TLS whenever it crosses hosts. This revises the earlier proposal (05:59Z) of "no IMAP between them".
- **mailcow → Wharf (grid-bound mail):** a Postfix transport to the Wharf mail intake: LMTP when both run on the same host and private network, SMTP with TLS when they are on separate hosts. mailcow's filtering runs at intake, before routing, so this mail is filtered before the Wharf sees it (decision 4).
- **Wharf → mailcow (mail to the Internet):** authenticated SMTP submission with a dedicated relay account.
- **mailcow REST API:** provisioning only (accounts, mailboxes, transports, spam scores).

Still open inside Q26c: one master-user credential that covers every mailbox (it then falls under Q25 key custody) or narrower per-user app passwords (the Wharf would hold each user's secret).

### Where the never-deleted copy lives

ADR-015 keeps a Server copy of every message that is never deleted by delivery, only when the user flags it. With the Server split, the question is where that copy lives: in mailcow, in the Wharf database, or both.

**Current recommendation (owner leaning, not final):** mailcow (owner 06:04Z). The owner placed this question in a larger Server design discussion (05:59Z); this ADR lists it and does not decide it. The coordinator's working direction (06:24Z, not accepted) is consistent with it: mailcow holds the real mailbox, the Station holds a synced replica, and the Wharf is the sync conduit.

## Other open points (listed, not decided)

- **Content scrubbing scope.** Which content mailcow scrubs (for example active content, macros, remote content, attachment types). The Q26c findings note that mailcow scores, rejects, quarantines or tags mail but does not strip or rewrite content, so real scrubbing would need a Wharf-side step or an added filter. Also to settle: which direction of mail is filtered where, since mail the Wharf submits as an authenticated account gets weaker checks.
- **Client access.** Whether users with occasional Internet access reach their mailbox directly in mailcow or through the Wharf, and the owner's client access options (A dual IMAP; B via Station or Wharf, with B.1 the Wharf holding all mail or B.2 the Wharf as a conduit to mailcow) from project #112 (06:24Z).
- **Web server scope** and which component owns the key directory endpoint and its storage.
- The owner's delete and tombstone rules from project #112 (06:24Z to 06:36Z) are not restated here; recording them where they belong is follow-up work.

## What this amends

Each amendment takes effect when this ADR is accepted. ADR-019, ADR-009/ADR-015, ADR-023/ADR-025 and ADR-017 are the amendments named in project #112; ADR-006, ADR-011 and ADR-016 are added by this draft for review.

- **ADR-019** (one Rust binary behind a Postfix edge): the Postfix edge becomes mailcow; the Rust service is the Wharf.
- **ADR-006** (central public Internet mail boundary): the boundary is mailcow.
- **ADR-009 / ADR-015** (Server copy and at-rest encryption): where the Server copy lives and is encrypted follows open question 2.
- **ADR-023 / ADR-025** (Station↔Server): read as Station↔Wharf.
- **ADR-016** (Server-signed key directory): the Wharf serves it to Stations; its signing key falls under Q25.
- **ADR-011 / ADR-017**: `oceanmail.fyi` is now also the mail-address domain for now, not only the web and Station certificate domain.

## Effect on oceanmail-server issues

Drafter's assessment for review, not a decision:

- Independent of the two open questions: the key directory (#21; keys under Q25), Station certificate renewal (#24), and the delivery queue following grant changes (#26) are Wharf work.
- Depend on open question 2: at-rest mail encryption (#22, in the Wharf or moved to mailcow) and protecting the Server copy (#25).
- Docs (#27) follow this ADR once accepted.

## Consequences

- `oceanmail-server` is the Wharf. Public SMTP, Internet mailboxes and spam/virus filtering move to mailcow rather than being built in Rust.
- mailcow is run unmodified if the Q26c recommendation is accepted, so mailcow updates stay routine.
- Until the HSM decision, any Server with keys on disk is lab only.

# ADR-029: Internet Station, Harbormaster, and the Wharf as middle man and translator

Status: **PROPOSED** 2026-12-20. All points below are owner decisions made 2026-12-20 in the project thread "Discuss the Wharf design" (21:05 to 22:49Z). The ADR as a whole is accepted when the owner accepts it.

## Context

ADR-027 decision 7 (Q30) put shore client access through the Wharf, with the Wharf reusing the Station's client-facing code. The owner then proposed a simpler shape (22:19Z): clients never talk to the Wharf. They always talk to a Station: aboard, the boat's Station over local Wi-Fi; ashore, an **Internet Station**. The Internet Station and all gateway Stations reach mailcow only through the Wharf. The Wharf's primary purpose is to be the middle man between gateways and mailcow, plus converting regular email into OMail.

Analogy: mailcow is the warehouse, the Wharf is the loading dock, Stations are the shops. Customers only ever walk into a shop. The Internet Station is a shop on land with no boat.

## Decisions

1. **Clients only talk to Stations.** OceanMail clients (Desktop, phone, any later webmail) connect to a Station, never to the Wharf or mailcow. This supersedes the "through the Wharf" wording of ADR-027 decision 7. Its other parts still hold: OceanMail's own apps only, no generic mail apps, no mailcow webmail, no per-device login.
2. **The Internet Station** is a Station that is always online and has no radio. It is the shore door for all users with Internet access. It is a gateway-class Station and talks to the Wharf over the same encrypted gateway protocol (ADR-025) as any gateway.
3. **Online mode.** The Internet Station holds no full mailbox replicas. It fetches each message from mailcow through the Wharf when a client asks, and keeps only a small cache. A boat Station with a good Internet link may use the same mode.
4. **One now, ready for several.** One Internet Station runs at first. No state may live only on it, so more can be added later behind one name without redesign.
5. **Hosting.** It starts on the same Hetzner server as mailcow and the Wharf. It reaches the Wharf only over the gateway protocol: no shared filesystem, socket or database, so it can move to its own machine with no design change (the same rule as Wharf and mailcow in `DECISIONS.md`, 2026-12-17).
6. **Conflict rule (SYNC.md open question 5).** When one message is changed in two places before syncing, a delete or a folder move wins over flag changes. Between two changes of the same kind, the one that reaches mailcow last wins. Flags merge where possible (read anywhere means read).
7. **The Wharf translates both ways, as an integral part of the Wharf.** Email to OMail: it strips HTML, all font and styling information, large signatures, contact cards and headers the Grid does not need. OMail is plain text, at least to start: email converted into telegrams (owner 23:04Z). Images are heavily reduced in pixel size. Attachments keep download size options, as in email: each attachment is offered as its own item, with a reduced version where one applies. OMail to email: Internet-bound mail goes to mailcow by authenticated SMTP submission (ADR-027 decision 8). One rulebook for everyone, in the Wharf, not at each gateway and not in mailcow, which stays unmodified and does not rewrite content. The code stays together with the rest of the Wharf, kept in its own source folder with its own tests only as normal code hygiene. It is not a separate service.
8. **Two versions per message; the Station picks.** For each message the Wharf can serve the **Original** (as in mailcow) and the **OMail** version (trimmed). Each is its own item with its own content-fingerprint item ID. The manifest lists both, with sizes. A Station asks for a version with a normal OCP want. There is no trim flag: choosing a version is choosing an item. The OMail version is built on request from the Original by repeatable rules, so the Wharf stores no extra copy.
9. **Defaults follow the link.** A Station on radio wants the OMail version. The Internet Station, or a boat Station on an Internet link, wants the Original. Users can override per message. A trimmed message says so, with the Original's size, and can be **upgraded** later: when the user's Station has Internet, it fetches the Original and replaces the trimmed copy. The approve step and budgets use the size of the version chosen.
10. **Full recipient mailbox: mail waits in mailcow, not the Wharf.** (Owner 23:12Z; amends Q50.) The Wharf hands all mail to mailcow, grid-to-grid included, since every message must land in the recipient's mailcow mailbox anyway. If that mailbox is full, mailcow's own queue holds the message and retries (tunable; recommended Postfix default 5 days), then bounces with 5.2.2. The sender's own copy stays in their mailcow Sent folder. The Wharf passes mailcow's delay notice on as a status amendment. The Q50 Wharf hold (100 messages / 50 MB / 14 days) is dropped. Quota warnings at 80/95%, sender cancel and the final 5.2.2 note stay. The Wharf stores no mail at all.
11. **Harbormaster is the user portal: website and customer database combined.** (Owner 23:12Z.) It is the source of truth for users, usernames, plans and options, budgets, vessels and Station grants, and is where users log in to manage their accounts. It pushes changes to mailcow (through the mailcow API) and to the Wharf. Mailbox provisioning moves there from the Wharf (ADR-027 working design). It replaces ADR-027's separate "web server" and "database" components. It starts on the same server as mailcow, the Wharf and the Internet Station, and is built to be separable: it talks to the others only over network APIs, with no shared filesystem, socket or database. The split of roles and tasks between Harbormaster and the Wharf is still to be discussed.

## Consequences

- The Station's client-facing code is the only client door. Nothing of it is ported into the Wharf.
- The Wharf's jobs: gateway Station sessions and certificates, the key directory, per-Station delivery queues and manifests, sender status confirmations, tombstone agreement, IMAP sync with mailcow, SMTP submission out, and translation.
- SYNC.md open question 7: the Wharf keeps no transient body copy (`mailbox_messages`); it reads from mailcow on request.
- OCP manifests carry two item IDs per message where the versions differ. The OCP and manifest specs need that addition.
- ADR-027 decision 7 is amended by decision 1 here; ADR-027's web server and database components become Harbormaster (decision 11). Q50 (in `DECISIONS.md` via PR #148) is amended by decision 10.

## Open

- The exact trimming rules (which HTML, signature length, attachment types, header allow-list).
- Whether Sent and other folders reach the Internet Station (SYNC.md open question 2).

# ADR-011 — Mail addressing and Station naming

Status: ACCEPTED (owner decisions 2026-12-04 in the "Decide domains and naming" discussion). Working domain oceanmail.fyi; open items below are deferred, not blocking.
Date: 2026-12-04
Authority: owner's 2026-12-04 addressing decisions.
Refines: [`accounts-identities-and-mailboxes.md`](https://github.com/OceanMail/oceanmail-desktop/blob/main/docs/design/accounts-identities-and-mailboxes.md) (personal identity moves with the person; vessel account is separate). Consistent with ADR-003 (boundaries), ADR-004 (STORE/TRANSPORT vs GRID/CONTROL) and ADR-006 (Server is the only public SMTP/MX boundary).

## Context

Nothing in the repositories chose a mail domain or an address format; every address is a `.test` placeholder. Three formats were considered for a crew member Bob on the vessel *Sea Witch*:

1. `bob@seawitch` — not an Internet address at all.
2. `bob.seawitch@<maildomain>` — the boat is baked into the person's name.
3. `bob@seawitch.<maildomain>` — one subdomain per boat (the HERMES model: each HERMES station has an installer-set mail domain, and `hermes.radio` is the central Internet-mail door).

Formats 2 and 3 tie a person to a hull. Bob changes boats, goes ashore, or the boat is sold or renamed, and his address breaks. Boat names are also not unique. Analogy: putting your hotel room number in your passport.

The HERMES mail path OceanMail uses (Postfix, UUCP) routes by destination name, so the Station still needs a per-Station routing name. The question was whether users need to see it.

## Decision

### 1. Two layers: public address and Grid address

- **Public address** — what people give out and what the Internet sees: `<name>@<maildomain>`. Flat, one domain, no boat in it. Permanent for personal accounts.
- **Grid address** — internal routing name used on the constrained network: `<mailbox>@<station>`. Analogy: the public address is a PO box that forwards; the Grid address is the street address where you are staying this month.

The Server maps between them in both directions (ADR-006): inbound Internet mail to a public address is delivered to the mailbox's current Grid address; outbound mail is rewritten so `From` carries the public address, and replies keep reaching the person after they change boats.

Grid addresses are never published in public DNS and are not reachable from the Internet. Users normally do not see them; the client may show `bob@WKRP` as Grid shorthand.

### 2. Station name = ship call sign

A Station's Grid name is the vessel's radio call sign. It is unique, public, already licensed for maritime operation, and survives renaming the boat. The same string is used as the UUCP node name and any internal DNS label, so it must satisfy both: stored lowercase, `[a-z0-9-]`, 1–32 characters; displayed uppercase. The name stays with the vessel when Station hardware is replaced. Gateway/coast Stations use their own station call signs.

Interim rule for a vessel with no call sign (owner decision 2026-12-04): Grid name = boat name plus 4 random characters, for example `seawitch-7k2q`. Normalize the boat name to `[a-z0-9]`, truncate it so the whole name fits 32 characters, add a hyphen and 4 characters drawn from lowercase letters and digits without look-alikes (no `0`/`o`, `1`/`l`/`i`), so the suffix can be spelled over voice radio. The hyphen keeps it from looking like a call sign. A permanent assignment scheme comes later.

### 3. Vessel accounts

- A vessel's public address is its call sign: `WKRP@<maildomain>`. A human-friendly boat-name alias (for example `seawitch@<maildomain>`) may be registered on a first-come basis; the call sign is canonical.
- The vessel mailbox's Grid address is `ship@<callsign>` (`ship@wkrp`).
- Vessel and personal accounts share one namespace. Call-sign-shaped names are reserved for vessels so a person cannot register `wkrp` and a vessel cannot take `bob`.

### 4. Plus-addressing behaves as it does at Gmail

`+tag` is an ordinary sub-address everywhere: mail to `x+tag@<maildomain>` is delivered to `x@<maildomain>`. There is no special role syntax.

Crew roles are filters on the vessel mailbox. `WKRP+bosun@<maildomain>` arrives in the vessel mailbox; the holder of vessel communication authority (normally the captain, which is distinct from Station administration per the accounts design) assigns who the bosun is, and a rule files or forwards that tag to the assignee's personal inbox. When the assignee is aboard the same Station this is local delivery and costs no airtime. Consequence to state in the UI: role mail lands in the vessel mailbox first, so vessel-account holders can see it.

### 5. No source routing in addresses

Addresses name only the destination. UUCP bang paths and their dotted equivalent (`ship@WKRP.DNKP.GHST`) are rejected: routes go stale before replies return, the sender would have to know the topology, dotted order reads as DNS hierarchy (WKRP inside GHST), and a sender could force relays to carry traffic their policy refuses. Path knowledge ("last heard via GHST, then DNKP") is dynamic GRID/CONTROL routing-table state held by Stations, used as a hint with fallback. Multi-hop capability itself is required (2026-12-04 decision, ADR-012); this ADR only says where path knowledge lives, not whether multi-hop is used.

### 6. Server-less routing to a public address

Offshore, a Station may have no Server to ask where `bob@<maildomain>` currently is. It uses a cached, signed public→Grid directory distributed as GRID/CONTROL data, and the explicit Grid form (`bob@wkrp`) is always accepted as a fallback. A stale directory entry delays mail; it must never misdeliver it (delivery evidence rules in ADR-005 apply).

### 7. Domains

- **Decided (owner, 2026-12-29, Q93):** `omail.fyi` for mail addresses, `oceanmail.fyi` for the website and servers, `oceangrid.fyi` for Stations. In this ADR `<maildomain>` now reads as `omail.fyi`. The domains stay settings, never hard-coded. The next two points are the earlier position, kept as history.
- Working domain (owner decision 2026-12-04): **`oceanmail.fyi`** for the website and, provisionally, mail. Examples in this ADR using `<maildomain>` read as `oceanmail.fyi` for now. Code and config must take the domain as a setting, never hard-code it, so other domains can be added later.
- Recommended before public mail launch: move mail to a separate domain so a spam-complaint hit to mail reputation does not take the website down with it. `omail.fyi` is the leading candidate (short, easy to spell over voice radio). Not decided.
- `bempic.org` stays with the protocol research.
- Avoid cheap generic TLDs with poor abuse reputation (for example `.link`) for mail.

## Consequences

- Server owns the public↔Grid address map, From-rewriting, plus-address handling for public ingress, and namespace/reservation rules.
- Station owns the Grid name (= call sign), local role filters/forwards, and the cached directory.
- Station setup must take the call sign at install time and treat it as fixed thereafter (HERMES treats its UUCP name and mail domain the same way).
- Desktop shows public addresses by default and Grid shorthand only where useful.
- Placeholder test domains (`station.test`, `stationa.test`) stay valid for tests.

## Open items

- Owner: trademark/collision clearance of "OceanMail"/"OMail".
- Vessels without a call sign (for example Canadian vessels that are licence-exempt when operating solely in Canadian waters): permanent assignment scheme to replace the interim boat-name-plus-4 rule.
- Exact internal Postfix/UUCP form of Grid addresses (bare `user@node` vs a non-public internal suffix); must not invent a public TLD.
- Directory format, signing, size and refresh policy (GRID/CONTROL).
- Personal `+tag` and vessel role tags on the same syntax: confirm no collision with reserved local-parts (`ship`, `postmaster`, `abuse`).
- Desktop open question "OceanMail Lite vs OceanMail Mobile" is unaffected and still open.

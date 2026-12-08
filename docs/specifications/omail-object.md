# OMail object format

Status: **PROPOSED** (draft for review, project #69). Nothing here is accepted or implemented. The OCP wire format is unchanged by this document.

Analogy: OCP is the van's packing list and signature sheet. An OMail object is the box itself: what is written on the outside, and what is sealed inside.

## 1. Purpose and what already exists

[#38](https://github.com/OceanMail/oceanmail-project/issues/38)'s accepted target **B** makes every OCP item a full OMail object with the [ADR-005](../decisions/ADR-005-delivery-evidence-and-repair.md) logical identity inside it. The Station today sends stage **C**: `OCEANMAIL-MAIL 1`, a text header (`from`, `rcpt`) followed by RFC 5322 (station `src/bin/oceanmail-ocp.rs`; compression is station #111).

Already decided elsewhere, and only linked here:

| Topic | Source |
|---|---|
| Item fingerprint = first 16 bytes of SHA-256 over the item as sent | [ocp-draft §2](ocp-draft.md) |
| One stable logical identity per message across retries, routes and transports | [ADR-005](../decisions/ADR-005-delivery-evidence-and-repair.md) decision 3; [delivery evidence spec](delivery-evidence-and-repair.md) |
| Logical message ID and component IDs as logical terms; RFC Message-ID is correlation only | Station `docs/AVAILABLE_MANIFEST_ACCOUNT_CONTRACT.md` |
| One sealed object per message, content key wrapped to each destination Station and the Server; immutable across hops and retries | [ADR-016](../decisions/ADR-016-station-keys-and-boat-to-boat-delivery.md) §3 |
| Sealed-object crypto: HPKE X25519/HKDF-SHA256/ChaCha20-Poly1305 wraps, ChaCha20-Poly1305 payload, Ed25519 sender signature, deterministic CBOR, leading format version byte | [ADR-022](../decisions/ADR-022-sealed-object-cryptography-and-format.md) |
| Personal Band 2 content **and metadata** encrypted; minimized clear outer envelope; compress before encrypt | [ADR-009](../decisions/ADR-009-personal-traffic-and-encryption.md) |
| Notices, approval, transit (pull model) | [ADR-016](../decisions/ADR-016-station-keys-and-boat-to-boat-delivery.md) §4 |
| Receipts and delivery evidence are Band 2 control; Emergency's stay in Band 0 | [delivery evidence spec](delivery-evidence-and-repair.md), [ADR-008](../decisions/ADR-008-four-band-scheduling-and-channel-use.md) |
| Grid addresses `<mailbox>@<station>`; public addresses mapped by the Server | [ADR-011](../decisions/ADR-011-addressing-and-naming.md) |
| Format versions are SemVer, each format versioned on its own; only MAJOR.MINOR on the wire | [ADR-021](../decisions/ADR-021-versioning-and-compatibility.md) §3 |
| OCP never claims delivery; custody is "next hop holds a verified durable copy" | [ADR-014](../decisions/ADR-014-thin-framing-custody-layer-on-mercury-arq.md), ocp-draft §1 rule 7 |

Owner decisions of 2026-12-08, recorded on [station #105](https://github.com/OceanMail/oceanmail-station/issues/105) and not yet in an ADR:
- **R1, receipts.** The sender needs to know only that the **Server** received the message, not where it is between hops. The Server needs to know whether the **destination Station** received it.
- **R2, retention.** A Station keeps everything it carried until the Server has confirmed that it holds it.
- **S1, sealing.** Build sealing now with lab-only keys. No personal mail on air until then.

## 2. Object kinds

Every OMail object is one OCP item. The kind is fixed per object.

| Kind | Carries | Band | Sealed? | Source |
|---|---|---|---|---|
| `mail` | one message: envelope, body and attachments | 2 (Ordinary) or 0 (Emergency) | Band 2: always. Band 0: no, because ADR-009 makes Bands 0, 1 and 3 public | ADR-009, ADR-016 §3 |
| `notice` | sender, size, attachment sizes, the `mail` object's fingerprint | same band as its `mail` | same rule as `mail` | ADR-016 §4 |
| `receipt` | evidence about one logical message (§6) | 2, or 0 for Emergency | yes in Band 2 (it is personal metadata) | delivery evidence spec, ADR-009, R1 |
| `decline` | recipient's decline of a notice | 2 | yes | ADR-016 §4.3 |

Key records and revocations (ADR-016 §2, ADR-022 §4) are public Band 1 objects with their own format and are out of scope here.

OPEN-1: is `decline` its own kind, or a `receipt` with a decline status? (ADR-016 says the notice "records the decline as evidence" but names no object.)

## 3. Layout

```text
OMail object (CBOR, deterministic, ADR-022 §5)
├── version      format MAJOR.MINOR (ADR-021 §3; first byte(s), ADR-022 §6)
├── kind         mail | notice | receipt | decline
├── outer        clear, non-personal fields only (§4)
└── inner        Band 2: ADR-022 sealed structure (wraps, ciphertext, signature)
                 Band 0/1/3: the plain inner map, then the sender signature
```

- **Fingerprint input.** The OCP fingerprint covers the whole encoded object, exactly as sent: version, kind, outer and inner (ocp-draft §2). Any change to any byte is a new item.
- **Immutability.** The object never changes after it is sealed (ADR-016 §3, ADR-022). Hop count, route, attempt or epoch, and local queue IDs therefore live **outside** the object, in Station transfer records, never inside it.
- **Encoding.** ADR-022 fixes deterministic CBOR for everything signed. OPEN-2: use CBOR for unsealed objects too (suggested, so there is one parser), or allow a lighter encoding for Band 0/1/3.

## 4. Outer (clear) fields

ADR-009 allows only a minimized, non-personal outer envelope. The proposed fields:

| Field | Meaning | Source |
|---|---|---|
| `band` | 0–3. Must equal the OCP OFFER entry's band | ADR-008, ocp-draft §3 |
| `class` | `emergency` or `ordinary` | Available contract |
| `dest_stations` | Grid names of the destination Stations, for GRID/CONTROL next-hop choice | ADR-014 decision 5, ADR-016 §3 |
| `created` | creation time, coarse | delivery evidence spec (patience, backoff) |

OPEN-4: does `dest_stations` belong in the clear? Relays need some destination for next-hop choice (ADR-014 decision 5), but destination Station call signs show who talks to whom. ADR-009 leaves "detailed field classification" to protocol design. Alternatives: destination Stations in the clear (suggested; they are public call signs), only "toward the Server" in the clear, or a routing hint per hop.

OPEN-5: is `created` needed in the clear, or only inside? The suggestion is inside only, plus an optional coarse expiry in the clear for relay cache rules (ADR-005 decision 7, ADR-015 §5).

The sender Station is **not** an outer field. It is the ADR-022 signer and is visible through the signature key id. OPEN-6: is that acceptable, or must the key id also be hidden?

## 5. Inner fields (`mail`)

Inside the seal for Band 2 (ADR-009: content **and** metadata):

| Field | Meaning | Source |
|---|---|---|
| `msg_id` | OceanMail logical message ID, stable across retries | ADR-005 decision 3, Available contract |
| `from` | envelope sender: a Grid address, or an Internet address for mail that entered at the Server | ADR-011, ADR-006 |
| `to` | envelope recipients, one or more, each a Grid address or an Internet address; includes Bcc recipients | ADR-011, ADR-006 |
| `components` | list of body and attachment components: component id, media type, size before compression | Available contract, ADR-016 §5 (attachment sizes) |
| `body` | the RFC 5322 message, compressed | ADR-009, ADR-014 Consequences |
| `compression` | algorithm id | ADR-014 Consequences |
| `rfc_message_id` | copy of the RFC Message-ID, if any; correlation only | Available contract |

- OPEN-7, **`msg_id` format.** The Available contract leaves the format, collision and origin binding open. Suggested: the origin Station's Grid name plus 128 random bits. It is unique without coordination and tied to the signer.
- OPEN-8, **compression algorithm.** Stage C uses xz preset 9 extreme (station #111, matching S0's `uuxcomp_like`). Confirm for target B, and set a maximum decompressed size.
- OPEN-9, **one object per message, or per component.** ADR-016 and ADR-022 say one sealed object per message. The Available contract allows selecting individual attachments. Suggested: one `mail` object per message for now, with per-component selection deferred, as ADR-014 defers difference discovery.
- `from` and `to` are the **envelope** (RFC 5321 sense), not copies of the `From`/`To` headers. `to` carries every recipient, Bcc included, so the body's headers never need to list Bcc recipients.
- Each address is tagged as Grid (`<mailbox>@<station>`) or Internet (any other RFC 5321 mailbox). Mail to or from the Internet crosses the boundary only at the Server (ADR-006). An Internet recipient is delivered by the Server, so the object carries the Server as its destination for that recipient. Public-address and `From` rewriting stays at the Server (ADR-011).
- Recipients on several Stations get one wrap per Station (ADR-016 §3).
- OPEN-15, **Internet recipients and Bcc privacy.** How the outer fields name the Server as a destination for Internet recipients, and whether each wrap should list only the recipients it serves, so a destination Station or the Server cannot see Bcc recipients meant for others. Suggested: one wrap per destination (each Station, plus the Server for all Internet recipients), each with its own `to` subset.

## 6. Receipts

A receipt is an ordinary OMail object carried by OCP like any other item. OCP itself never infers delivery (ocp-draft §5, ADR-005).

| Field | Meaning | Source |
|---|---|---|
| `msg_id` | the logical message the receipt is about | ADR-005 |
| `mail_fp` | fingerprint of the `mail` object it covers | ocp-draft §2 |
| `status` | `server_stored` or `destination_station_stored` (R1). Later statuses only through a format version | R1, delivery evidence spec |
| `issuer` | Server, or the destination Station's Grid name | R1 |
| `at` | time the issuer stored it | delivery evidence spec |
| signature | issuer's Ed25519 signature | ADR-022 §3 |

Flow, following R1:
1. The **Server** issues `server_stored` when it durably holds the object. It goes to the **originating Station**, sealed to that Station and signed by the Server. That receipt is what the sender is shown as "received by OceanMail".
2. The **destination Station** issues `destination_station_stored` to the **Server** when it holds the complete object. The sender isn't sent this one under R1.
3. Per-hop OCP custody stays local evidence on each Station. It is never shown to the sender as delivery.

- OPEN-10, **Server receipt signing key.** ADR-022 defines Station signing keys and the Server's directory key. It doesn't say which Server key signs receipts. Suggested: a dedicated Server receipt key, published in a directory record, not the directory key itself.
- OPEN-11, **how carrying Stations learn of the Server's confirmation (R2).** R2 has every Station keep what it carried until the Server confirms it. Relays can't open a receipt sealed to the origin. Suggested: alongside the sealed receipt, the Server issues a compact `stored` tombstone keyed only by `mail_fp`, a 16-byte hash that shows no personal data, signed by the Server. Any Station that holds that fingerprint may then drop its copy. This is the "long-lived delivery tombstone" of the delivery evidence spec. Its band (2 as control, or 1 as public state) is part of the question.
- OPEN-12, **a boat that can't reach the Server.** Under R2, storage on an isolated boat grows without bound. Is there a storage ceiling or emergency eviction rule, and what evidence does eviction leave?

## 7. Size limits

- The OCP item size limit is a Station setting (station #110). The object format sets no larger limit of its own.
- ADR-016's auto-approve sizes are network tuning, not format limits.
- OPEN-13: a format-level maximum for each kind (for example a small cap on `notice` and `receipt`, so control traffic stays microtraffic).

## 8. Versioning

- The first element is the format version, MAJOR.MINOR (ADR-021 §3, ADR-022 §6). This document proposes `omail-object` **0.1.0**.
- A receiver rejects an unknown MAJOR.MINOR. It doesn't negotiate. A new algorithm or field meaning needs a new version (ADR-022 §6).
- The format version is independent of OCP's version. OCP 0.2 can carry objects of any format version, because to OCP an item is opaque bytes with a fingerprint.
- Stage C `OCEANMAIL-MAIL 1` (and the station #111 successor) stays readable by Stations during migration. OPEN-14: the migration rule, meaning when a Station stops sending stage C.

## 9. Not covered here

OCP wire changes, Station code, Server ingest, key records and revocation format, the read-receipt feature (delivery evidence spec: optional, separate), and relay responsibility leases (delivery evidence spec, evidence-gated).

## 10. Open questions for the owner (summary)

| ID | Question | Suggested |
|---|---|---|
| OPEN-1 | `decline` as its own kind or a receipt status | receipt status |
| OPEN-2 | CBOR for unsealed objects too | yes |
| (OPEN-3) | withdrawn: Band 0 is clear under ADR-009 | — |
| OPEN-4 | destination Stations in the clear | yes (public call signs) |
| OPEN-5 | creation time in the clear | inside only, plus optional coarse expiry outside |
| OPEN-6 | signer key id visible | accept |
| OPEN-7 | logical message ID format | origin Grid name + 128 random bits |
| OPEN-8 | compression algorithm and maximum decompressed size | xz as stage C, with a fixed bound |
| OPEN-9 | per-message or per-component objects | per message for now |
| OPEN-10 | Server key that signs receipts | dedicated receipt key in the directory |
| OPEN-11 | how relays learn of Server confirmation | signed fingerprint-only tombstone |
| OPEN-12 | storage ceiling for an isolated boat under R2 | owner decision |
| OPEN-13 | per-kind size caps | small caps on notice and receipt |
| OPEN-14 | when Stations stop sending stage C | after target B is implemented and measured |
| OPEN-15 | routing Internet recipients via the Server, and hiding Bcc recipients per wrap | one wrap per destination, each with its own `to` subset |

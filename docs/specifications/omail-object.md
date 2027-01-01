# OMail object format

Status: **PROPOSED** (project #69). The owner decided on 2026-12-09 (Q22) that it merges as PROPOSED, with acceptance later. Nothing here is accepted or implemented. The OCP wire format is unchanged by this document.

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

Under D2 below, "the Server" in R1 and R2 is the Wharf; D3 refines R2 for relays.

Owner decisions of 2026-12-09, recorded in the linked product issues and pull requests:
- **D1, recipients** ([PR #74](https://github.com/OceanMail/oceanmail-project/pull/74#issuecomment-7540518226)). `To` is limited to one recipient. `Cc` and `Bcc` have no recipient-count limit. Full copies for `Cc` and `Bcc` recipients, and their onward delivery, go via the Wharf, even when the recipient is on a boat. The composer must make the routing clear before the sender sends. D2 adds direct manifests for known `Cc` recipients.
- **D2, the Wharf** ([PR #74](https://github.com/OceanMail/oceanmail-project/pull/74#issuecomment-7541628428)). The **Wharf** is the OceanMail service that talks to Stations, resolves public OceanMail addresses in the registry and manages Available. Public SMTP and web are separate roles; the names don't prescribe separate machines (component split: [#112](https://github.com/OceanMail/oceanmail-project/issues/112), ADR-027). Every Station-originated message sends its full copy to the Wharf. The sender's Station may also send a **manifest only** directly to a known boat for known `To`/`Cc` recipients; one manifest can serve several recipients on that Station. Unknown OceanMail recipients are reached by the Wharf, which resolves the registry, places the item in Available and sends the manifest. Internet recipients are reached via public SMTP. A recipient Station may pull the full message from the sender's Station only while the two are in direct contact; if reaching the sender needs any relay, it requests the message from the Wharf. Boat-to-boat exchange is direct only, and there is no serverless mail through v1.0. Inbound Internet mail goes from public SMTP to the Wharf, which resolves the public address to a Grid mailbox and Station (for example `bob@omail.fyi` to `bob@seawitch` on `WKRP.oceangrid.fyi`) and addresses the package to that Station.
- **D3, Wharf-bound relay retention** ([station #117](https://github.com/OceanMail/oceanmail-station/issues/117#issuecomment-7541871725), [PR #74](https://github.com/OceanMail/oceanmail-project/pull/74#issuecomment-7541873418)). Retry, deletion and reconciliation rules for relay copies headed to the Wharf; they refine R2 and replace #117's earlier 7-day and 30-day defaults for this flow. Applied in §7.
- **D4, Q22 sub-decisions** ([PR #74](https://github.com/OceanMail/oceanmail-project/pull/74#issuecomment-7542828018)). (1) Destination call signs in the clear: yes (closes OPEN-4). (2) Signer key id visible: accept (closes OPEN-6). (3) Storage, applied as written in §7. (4) Bcc list sealed to the Wharf only: yes (closes OPEN-15 (a)).
- **D5, same-boat mail** (owner Q76, 2026-12-29). A message is free of the sender's budget only when every `To`, `Cc` and `Bcc` recipient is aboard the same Station. One recipient elsewhere makes the whole message ordinary mail, charged and scheduled as usual. The Station checks this from the full recipient list when the message is submitted, `Bcc` included. The full copy to the Wharf (D2) still goes for free same-boat mail, as **shore copy** traffic. It goes over the Internet whenever the Station has it. By radio it has the lowest priority: it is sent only when the Station is at most two hops (one relay) from a gateway and nothing else is waiting. *Proposed details:* its airtime counts against the Station's airtime budget, not a person's; a relay also sends it last; it stops when other traffic arrives and resumes later; and a recipient whose leave date has passed counts as elsewhere (ADR-015).

Terminology: this document says **Wharf** where earlier drafts said "the Server", for the Station-facing role (D2). ADRs written before D2 still say Server; where the Server copy is stored is open in #112.

## 2. Object kinds

Every OMail object is one OCP item. The kind is fixed per object.

| Kind | Carries | Band | Sealed? | Source |
|---|---|---|---|---|
| `mail` | one message: envelope, body and attachments | 2 (Ordinary) | always | ADR-009, ADR-016 §3, ADR-030 decision 6 |
| `notice` | the **manifest** of D2: sender, size, attachment sizes, the `mail` object's fingerprint and `msg_id`, and the recipients it notifies on the addressed Station | same band as its `mail` | same rule as `mail` | ADR-016 §4, D2 |
| `receipt` | evidence about one logical message (§6), or about one `emergency` object (§12.4) | 2, or 0 for Emergency | yes in Band 2 (it is personal metadata); never in Band 0 | delivery evidence spec, ADR-009, R1 |
| `emergency` | one OceanMail Emergency message or follow-up (§12). Not mail | 0 | never: Band 0 is public | ADR-030 decisions 6, 11 and 12 |
| `decline` | recipient's decline of a notice | 2 | yes | ADR-016 §4.3 |

ADR-016 and this document call the manifest object a `notice`. It is a different thing from the relay's **reconciliation manifest** in §7, which is a local list of carried items and never an OMail object.

Key records and revocations (ADR-016 §2, ADR-022 §4) are public Band 1 objects with their own format and are out of scope here.

OPEN-1: is `decline` its own kind, or a `receipt` with a decline status? (ADR-016 says the notice "records the decline as evidence" but names no object.)

## 3. Layout

```text
OMail object (CBOR, deterministic, ADR-022 §5)
├── version      format MAJOR.MINOR (ADR-021 §3; first byte(s), ADR-022 §6)
├── kind         mail | notice | receipt | decline | emergency
├── outer        clear, non-personal fields only (§4)
└── inner        Band 2: ADR-022 sealed structure (wraps, ciphertext, signature)
                   └── wharf_only   `mail` with Bcc only: `bcc`, sealed to the Wharf alone
                                    (D4 (4); encoding OPEN-17)
                 Band 0/1/3: the plain inner map, then the sender signature
```

- **Fingerprint input.** The OCP fingerprint covers the whole encoded object, exactly as sent: version, kind, outer and inner (ocp-draft §2). Any change to any byte is a new item.
- **Immutability.** The object never changes after it is sealed (ADR-016 §3, ADR-022). Hop count, route, attempt or epoch, and local queue IDs therefore live **outside** the object, in Station transfer records, never inside it. `dest` (§4) is inside, so a copy headed somewhere else is a different object (§5 "Identity across routes").
- **Signature coverage.** The sender signature covers `version`, `kind` and `outer` as well as `inner`, for sealed and unsealed objects alike (ADR-022 decision 3 signs "the object header and ciphertext"). A relay can't change `dest` or `band` without breaking the signature.
- **Key commitment (Band 2, proposed).** The sealed map also carries `kc`, 32 bytes: SHA-256 over a fixed label and the content key. The sender signature covers it. Before it decrypts, a recipient recomputes the hash over the label and the content key from its own wrap, compares it with `kc`, and refuses the object if they differ. ChaCha20-Poly1305 doesn't commit to its key, so without `kc` a dishonest sender could wrap a different key for each recipient and make one signed object that opens as one message at the Wharf and another at the destination Station. The cost is 37 bytes per object. ADR-022's suite is unchanged. Found in the crypto review of the lab code ([station #803](https://github.com/OceanMail/oceanmail-station/issues/803)).
- **Encoding.** ADR-022 fixes deterministic CBOR for everything signed. OPEN-2: use CBOR for unsealed objects too (suggested, so there is one parser), or allow a lighter encoding for Band 0/1/3.

## 4. Outer (clear) fields

ADR-009 allows only a minimized, non-personal outer envelope. The proposed fields:

| Field | Meaning | Source |
|---|---|---|
| `band` | 0–3. Must equal the OCP OFFER entry's band | ADR-008, ocp-draft §3 |
| `class` | `emergency` or `ordinary` | Available contract |
| `dest` | where this object is headed, for GRID/CONTROL next-hop choice: the Wharf, or one Station's Grid name. A Station-originated `mail` object is always headed to the Wharf (D2). A direct `notice` names the one known boat it notifies. Objects the Wharf sends name the recipient's Station | ADR-014 decision 5, D2 |
| `created` | creation time, coarse | delivery evidence spec (patience, backoff) |

A direct pull (D2) needs no `dest`: it happens only in direct contact, so there is no next hop to choose.

**`dest` is in the clear (D4 (1), closes OPEN-4).** Relays need a destination for next-hop choice (ADR-014 decision 5), and Station call signs are public. Under D2 every Station-originated `mail` object shows only "toward the Wharf"; only a direct `notice` or a Wharf-sent object names a boat.

OPEN-5: is `created` needed in the clear, or only inside? The suggestion is inside only, plus an optional coarse expiry in the clear for relay cache rules (ADR-005 decision 7, ADR-015 §5).

The sender Station is **not** an outer field. It is the ADR-022 signer and is visible through the signature key id, which is accepted (D4 (2), closes OPEN-6).

## 5. Inner fields (`mail`)

Inside the seal for Band 2 (ADR-009: content **and** metadata):

| Field | Meaning | Source |
|---|---|---|
| `msg_id` | OceanMail logical message ID, stable across retries | ADR-005 decision 3, Available contract |
| `from` | envelope sender: a Grid address, or an Internet address for mail that entered through public SMTP and the Wharf | ADR-011, ADR-006 |
| `to` | the one `To` envelope recipient (D1): a Grid address or an Internet address | ADR-011, ADR-006, D1 |
| `cc` | the `Cc` envelope recipients, any number, each a Grid or Internet address | D1, D2 |
| `bcc` | the `Bcc` envelope recipients, any number. Never in the shared inner map: only in a part sealed to the Wharf alone (D4 (4)) | D1, D2 |
| `components` | list of body and attachment components: component id, media type, size before compression | Available contract, ADR-016 §5 (attachment sizes) |
| `body` | the RFC 5322 message, compressed | ADR-009, ADR-014 Consequences |
| `compression` | algorithm id | ADR-014 Consequences |
| `rfc_message_id` | copy of the RFC Message-ID, if any; correlation only | Available contract |

- OPEN-7, **`msg_id` format.** The Available contract leaves the format, collision and origin binding open. Suggested: the origin Station's Grid name plus 128 random bits. It is unique without coordination and tied to the signer.
- OPEN-8, **compression algorithm.** Stage C uses xz preset 9 extreme (station #111, matching S0's `uuxcomp_like`). Confirm for target B, and set a maximum decompressed size.
- OPEN-9, **one object per message, or per component.** ADR-016 and ADR-022 say one sealed object per message. The Available contract allows selecting individual attachments. Suggested: one `mail` object per message for now, with per-component selection deferred, as ADR-014 defers difference discovery.
- `from`, `to`, `cc` and `bcc` are the **envelope** (RFC 5321 sense), not copies of the `From`/`To`/`Cc` headers. Bcc recipients appear only in `bcc`, so the body's headers never list them.
- Each address is tagged as Grid (`<mailbox>@<station>`) or Internet (any other RFC 5321 mailbox). Mail to or from the Internet crosses the boundary only at the Wharf through public SMTP (ADR-006, D2). Public-address and `From` rewriting stays at the Wharf side (ADR-011).

**Routing (D2).** For a Station-originated message:

| Recipient | Full copy | Manifest (`notice`) | Body pull |
|---|---|---|---|
| Known `To`/`Cc` recipient on a known boat | to the Wharf | direct from the sender's Station, one per boat for all its known recipients; the Wharf also gets the message | from the sender's Station in direct contact, otherwise from the Wharf (OPEN-16 for `Cc`) |
| Unknown OceanMail recipient | to the Wharf | from the Wharf, after it resolves the registry and places the item in Available | from the Wharf |
| `Bcc` recipient | to the Wharf | from the Wharf | from the Wharf |
| Internet recipient | to the Wharf | none | public SMTP delivers it |

"Known" means the sender's Station has a valid key record for that boat and its directory shows the recipient active there (ADR-016 §2–3, ADR-015). Without one, the recipient is unknown and only the Wharf can reach them, as ADR-016 §3 already says for a missing key record. Example from D2: one manifest to `BDDY.oceangrid.fyi` notifies Joe (`To`) and Clark (`Cc`); Frank (unknown) and the Bcc recipients are reached by the Wharf; Herman (Internet) by public SMTP.

- **Wraps.** The object is sealed once, so it carries the Wharf's wrap plus one wrap for each known boat that gets a direct manifest. A known boat can then open a copy it pulls directly. Bcc recipients' Stations get no wrap from the sender; the Wharf serves them (OPEN-15 (b)).
- **Identity across routes.** A directly pulled copy is the original object, with `dest` naming the Wharf; that is harmless, because a direct pull has no next hop to choose. A copy the Wharf sends to a boat names that boat in `dest`, so it is a different object with a different fingerprint, even where it carries the same content. The receiving Station therefore recognises a message it already holds by `msg_id`, the ADR-005 logical identity that is stable across routes, not by fingerprint. The fingerprint stays what ocp-draft §2 makes it: the identity of one item as sent, for custody and resume. Moving the transport destination out of the object (for example into the OCP OFFER entry) would keep one fingerprint but is an OCP wire change, out of scope here.
- **No serverless mail.** A recipient Station never fetches a body from the sender's Station through a relay, and no Station delivers a full message to a boat on the sender's behalf. Relays carry only objects headed to or from the Wharf, plus direct manifests.
- **Inbound Internet mail (D2).** Public SMTP hands the message to the Wharf. The Wharf resolves the public address to the Grid mailbox and its Station, builds a `mail` object with `dest` set to that Station, and seals it to that Station. Who signs that object is part of OPEN-15 (b).
- **Bcc privacy.** The `To` and `Cc` recipients' Stations must never learn who the Bcc recipients are, and a Bcc recipient must never learn of other Bcc recipients. Bcc recipients never get a direct manifest. The Wharf necessarily sees all `bcc` recipients, because it reaches them.
- **Bcc sealed to the Wharf only (D4 (4), closes OPEN-15 (a)).** ADR-016 §3 seals one payload to every wrap, so a `bcc` list in the shared inner map would be readable by every known boat that pulls the object. The `bcc` list is therefore carried in a Wharf-only inner section of the same object, sealed to the Wharf's key alone and covered by the sender signature.
- OPEN-17, **encoding the Wharf-only section.** ADR-022 decision 2 has one payload under one content key and one nonce per object, wrapped to every recipient (decision 1), and decision 3 signs one header and ciphertext. A section only the Wharf can open needs a second content key wrapped to the Wharf alone, its own nonce, and a signature over both ciphertexts. That needs an ADR-022 amendment or a version-1 clarification; tracked with the other follow-ups in [#113](https://github.com/OceanMail/oceanmail-project/issues/113). Alternative that needs no amendment: a separate small Wharf-only object naming the `msg_id` and the Bcc recipients.
- OPEN-15, **encoding the recipient split.** D1, D2 and D4 settle routing and Bcc sealing; these points stay open:
  - (b) **Copies the Wharf sends.** How the Wharf serves unknown and Bcc recipients and inbound Internet mail: forward the original object (only possible where it already carries the right wrap) or seal a new object to the recipient's Station; how the recipient checks the original sender's signature; and that each Bcc copy names only its own recipient. `Cc` recipients may share a copy; a Bcc recipient may not.
  - (c) **Mail with no `To`.** Whether a message may have only `Cc`/`Bcc` recipients, so `to` is absent.
  - (d) **Recipient roles from SMTP.** An SMTP envelope doesn't say which recipient is `To`, `Cc` or `Bcc`. The Station must derive roles at submission (`To`/`Cc` headers; envelope recipients absent from the headers are Bcc), and decide what it does when a stock IMAP/SMTP client (ADR-017 point 3) submits more than one `To` recipient: reject, or treat the extras as `Cc`.
- OPEN-16, **direct body pull for a `Cc` recipient.** D2 lets "the recipient Station" pull from the sender in direct contact after a manifest, and allows direct manifests for known `Cc` recipients, but also keeps D1's rule that `Cc` full copies go via the Wharf. Suggested: the direct pull applies to every recipient named in a direct manifest, `To` or `Cc`, because the sender doesn't push it; the D1 rule governs what the sender pushes. Owner to confirm.
- **Composer requirement (D1, D2).** Before the sender sends, every OceanMail composer must make the routing clear and must hold `To` to one recipient. The notice must say: the full message always goes to OceanMail (the Wharf); a known `To` or `Cc` recipient on a known boat is also notified directly and may fetch the message straight from this boat while the two are in direct contact; every other recipient, including every `Bcc` recipient, is reached through the Wharf; Internet recipients get it by ordinary email. This applies to OceanMail Desktop (`oceanmail-desktop`) and to Station webmail (ADR-017 point 3). Stock IMAP/SMTP clients can't show this notice; see OPEN-15 (d). Tracked in [desktop #76](https://github.com/OceanMail/oceanmail-desktop/issues/76) and [station #194](https://github.com/OceanMail/oceanmail-station/issues/194).

## 6. Receipts

A receipt is an ordinary OMail object carried by OCP like any other item. OCP itself never infers delivery (ocp-draft §5, ADR-005).

| Field | Meaning | Source |
|---|---|---|
| `msg_id` | the logical message the receipt is about | ADR-005 |
| `mail_fp` | fingerprint of the `mail` object it covers | ocp-draft §2 |
| `status` | `wharf_stored` or `destination_station_stored` (R1). Later statuses only through a format version | R1, delivery evidence spec |
| `issuer` | the Wharf, or the destination Station's Grid name | R1 |
| `at` | time the issuer stored it | delivery evidence spec |
| signature | issuer's Ed25519 signature | ADR-022 §3 |

Flow, following R1 and D2:
1. The **Wharf** issues `wharf_stored` when it durably holds the object. It goes to the **originating Station**, sealed to that Station and signed by the Wharf. That receipt is what the sender is shown as "received by OceanMail". It is also the **Wharf confirmation** of §7.
2. The **destination Station** issues `destination_station_stored` to the **Wharf** when it holds the complete object, whether it pulled the body directly from the sender or from the Wharf. The sender isn't sent this one under R1.
3. Per-hop OCP custody, including a confirmed hand-off to another relay, stays local evidence on each Station. It is never shown to the sender as delivery and never counts as Wharf confirmation (§7).

- OPEN-10, **Wharf receipt signing key.** ADR-022 defines Station signing keys and the Server's directory key. It doesn't say which Wharf key signs receipts. Suggested: a dedicated Wharf receipt key, published in a directory record, not the directory key itself. The owner approved disk-held keys for lab use only (Q25). Placement across the components is open in [Project #112](https://github.com/OceanMail/oceanmail-project/issues/112).
- OPEN-11, **how a relay learns of Wharf confirmation.** D3 has the relay reconcile its manifest on next Wharf contact (§7), but a relay can't open a receipt sealed to the origin. Suggested: the Wharf answers reconciliation with a signed, fingerprint-only list (`mail_fp`, a 16-byte hash that shows no personal data) of items it holds. The same signed record can travel as the "long-lived delivery tombstone" of the delivery evidence spec, so a relay that hears it before its own Wharf contact may drop its copy. Its band (2 as control, or 1 as public state) is part of the question.

## 7. Retention

R2 keeps every carried object until the Wharf confirms it. For relay copies headed to the Wharf, D3 sets the rules. Each step below keeps a log entry keyed by `mail_fp`.

| Event | Stored copy | Log |
|---|---|---|
| Confirmed full hand-off to another relay (OCP custody) | **kept**, pending Wharf confirmation | `handed_off`, with the next hop and time |
| Wharf confirmation (§6 flow 1, or the signed list of OPEN-11) | **deleted at once** | `confirmed_at_wharf` |
| No Wharf confirmation | look for a new route to a gateway and retry every 12 hours, for three days | each retry |
| Three days without Wharf confirmation | **deleted** | `deleted_unconfirmed`; the log entry stays |

- **Hand-off is not confirmation.** A hand-off moves custody one hop (ADR-014) and changes nothing for the sender. Only Wharf confirmation deletes a copy early or counts as "received by OceanMail".
- **Reconciliation on next Wharf contact.** The relay sends any mail still pending and reconciles its reconciliation manifest with the Wharf. It reports items still incomplete, items it deleted for lack of confirmation, and items confirmed at the Wharf. Confirmed entries then leave the active manifest. The log is kept after the item bytes are deleted, so the relay can still report a deleted item.
- **Full buffer.** If the relay buffer is full of mail younger than 12 hours, the relay refuses new mail until space clears. It doesn't evict young mail to make room.

**Storage (D4 (3), owner text applied as written).**
- **Local mail has priority.** Local mail always has drive-space priority. Relay mail has a capped share, so it can't crowd out local mail.
- **Sizing.** Mail space is about 2× a month's sendable volume. The relay cap is about 1× or 0.5× that.
- **Expiry.** Local mail has **no** expiry. Only relayed mail expires (the D3 rules above).
- **Local mail that has left the Station** is expunged after a receipt from the recipient Station or the Wharf (`destination_station_stored` or `wharf_stored`, §6). Until then the originating Station keeps it, which also serves direct pulls (D2). Once `wharf_stored` arrives the origin may expunge it, so a known boat that asks later is told to fetch the body from the Wharf; the manifest flow must not assume the sender still holds the body.
- Items a Station is the final destination for are local mail and are never purged by the relay rules (#117 AC 2).
- OPEN-12, **what D3 and D4 leave open.** (a) Whether a relay that deletes an unconfirmed copy also sends a failure notice to the sender's Station, as #117 had for its old 30-day expiry, or only reports it at reconciliation (suggested: report only, since the Wharf learns it and the relay can't open the object to find the sender). (b) How long the log itself is kept. (c) How a recipient Station's receipt reaches the originating Station: R1 sends `destination_station_stored` to the Wharf, so the origin would learn of it through the Wharf, or directly after a direct pull (suggested: both; the sender is still shown only `wharf_stored`). (d) Whether "1× or 0.5×" is a Station setting or one fixed value.

## 8. Size limits

- The OCP item size limit is a Station setting (station #110). The object format sets no larger limit of its own.
- ADR-016's auto-approve sizes are network tuning, not format limits.
- OPEN-13: a format-level maximum for each kind (for example a small cap on `notice` and `receipt`, so control traffic stays microtraffic).

## 9. Versioning

- The first element is the format version, MAJOR.MINOR (ADR-021 §3, ADR-022 §6). This document proposes `omail-object` **0.1.0**.
- A receiver rejects an unknown MAJOR.MINOR. It doesn't negotiate. A new algorithm or field meaning needs a new version (ADR-022 §6).
- The format version is independent of OCP's version. OCP 0.2 can carry objects of any format version, because to OCP an item is opaque bytes with a fingerprint.
- Stage C `OCEANMAIL-MAIL 1` (and the station #111 successor) stays readable by Stations during migration. OPEN-14: the migration rule, meaning when a Station stops sending stage C.

## 10. Not covered here

OCP wire changes, Station code, Wharf ingest and the public SMTP interface (#112), key records and revocation format, the read-receipt feature (delivery evidence spec: optional, separate), and relay responsibility leases (delivery evidence spec, evidence-gated).

## 11. Open questions for the owner (summary)

The lab codec on `main` in oceanmail-station uses the suggestions for OPEN-2, 5, 7, 8 and 13, and leaves Bcc to a separate Wharf-only object that is not built yet (OPEN-17) ([project #163](https://github.com/OceanMail/oceanmail-project/issues/163), rulings R3 and R4). Its size limits are 32 MiB for a decompressed message, 33 MiB for a whole `mail` object, 4 KiB for a `notice` and 1 KiB for a `receipt`. These are lab choices that can change without migration (R8). They don't answer the questions for the owner.

| ID | Question | Suggested |
|---|---|---|
| OPEN-1 | `decline` as its own kind or a receipt status | receipt status |
| OPEN-2 | CBOR for unsealed objects too | yes |
| (OPEN-3) | withdrawn: Band 0 is clear under ADR-009 | — |
| ~~OPEN-4~~ | destination in the clear | **decided** (D4 (1)): yes |
| OPEN-5 | creation time in the clear | inside only, plus optional coarse expiry outside |
| ~~OPEN-6~~ | signer key id visible | **decided** (D4 (2)): accept |
| OPEN-7 | logical message ID format | origin Grid name + 128 random bits |
| OPEN-8 | compression algorithm and maximum decompressed size | xz as stage C, with a fixed bound |
| OPEN-9 | per-message or per-component objects | per message for now |
| OPEN-10 | Wharf key that signs receipts | dedicated receipt key in the directory |
| OPEN-11 | how relays learn of Wharf confirmation | Wharf-signed fingerprint-only list at reconciliation, also usable as a tombstone |
| OPEN-12 | what D3 and D4 leave open: relay failure notice, log lifetime, how the recipient's receipt reaches the origin, relay cap setting | report at reconciliation only; receipt via the Wharf or directly; rest owner decision |
| OPEN-13 | per-kind size caps | small caps on notice and receipt |
| OPEN-14 | when Stations stop sending stage C | after target B is implemented and measured |
| OPEN-15 | recipient split: (a) **decided** (D4 (4)): `bcc` sealed to the Wharf only; open: copies the Wharf sends, mail with no `To`, roles from SMTP | one copy per Bcc recipient; rest owner decision |
| OPEN-16 | direct body pull for a `Cc` recipient | yes, for any recipient named in a direct manifest |
| OPEN-17 | encoding the Wharf-only `bcc` section (needs an ADR-022 amendment) | second content key and nonce wrapped to the Wharf, one signature over both; or a separate Wharf-only object |
| Q86, Q87 (§12.6) | Emergency: the first radio forward, and a signer the Station does not know | helm confirms the first radio forward; no radio forward for an unknown signer, Wharf hand-off marked unverified |

## 12. Emergency objects (ADR-030)

Status: PROPOSED, from the design accepted on [station #823](https://github.com/OceanMail/oceanmail-station/issues/823). 1.0 Stations must receive, check and forward these, and 2.0 sends them from the OceanMail Emergency app (ADR-030, "What ships when"). Owner questions Q86 and Q87 are open (§12.6).

### 12.1 What an `emergency` object is

- **Not mail** (ADR-030 decision 6). It is never delivered to a mailbox, and it never becomes a `mail` object.
- **Band 0, never sealed** (decision 11, ADR-009). Anyone in range can read it.
- **Signed once per object** by the sending Station's signing key (ADR-022 §3), over `version`, `kind`, `outer` and `inner`, as §3 says for every unsealed object. A Station knows another Station's signing key from the key directory v2 record's `signing_key` (server #163, station #833); "holds the signer key" below means that record. One signature per object, not per radio frame, costs about one FEC shard (station `lab/s0-sim/grid/ONE2MANY.md` §6).
- **Outer fields** (§4): `band` 0, `class` `emergency`, `dest` the Wharf (decision 12: addressed to the Wharf, useful to everyone who hears it).

### 12.2 Inner fields

Map keys are text, encoded as §3 says (deterministic CBOR, ADR-022 §5). "Req." is required, "opt." optional; a required field that is missing, or a field of the wrong type, makes the object malformed (§12.3).

| Field | CBOR type and limits | Req. | Meaning | Source |
|---|---|---|---|---|
| `em_id` | byte string, exactly 16 bytes, chosen at random (CSPRNG) by the Station that sends the `alert` | req. | the emergency this message belongs to: set by the first message, the same in every follow-up | decisions 8 and 13 |
| `seq` | unsigned integer, < 2^32 | req. | the sending Station's number for this message within `em_id`: 0 for the `alert`, then +1 per message it sends for that `em_id`. Another Station's messages for the same `em_id` (`responding`, `responding_withdrawn`, `authorities_contacted`) number their own from 0 | |
| `type` | text, one of the values in "Meaning", at most 32 bytes | req. | `alert` (the first message, with its kind of emergency), `position_update`, `pob_update`, `responding`, `responding_withdrawn`, `authorities_contacted`, `false_alarm` or `cancel` | ADR-030 "What ships when" (1.0 list) |
| `alert_kind` | text, at most 32 bytes | req. in `alert`, absent otherwise | the kind of emergency: one of the values listed below the table | decision 16 |
| `created` | unsigned integer, Unix seconds UTC | req. | when the sending Station made it | |
| `pos` | position (below) | opt. | the boat's position when the Station has one. A missing position never blocks a message | decision 7 |
| `pob_pos` | position (below) | opt.: only in `alert` with `alert_kind` `person_overboard` and in `pob_update`, and there whenever the Station had a fix when the button was pressed | the person's position, fixed when the button was pressed. Like `pos`, a missing fix never blocks the message: the alert goes out without it | decisions 7 and 8 |
| `about` | unsigned integer, < 2^32 | opt. | in a follow-up: the `seq` of the message it answers or replaces. That `seq` is always in the numbering of the Station that signed the `alert`: its own follow-ups replace its own messages, and a `responding` answers one of them | |
| `speed` | unsigned integer, < 1,000 | opt.: only in `responding`, and there whenever the helper's Station has it | the helper's speed over ground, in 0.1 knot (so at most 99.9 kn). A missing speed never blocks the message | decision 17 |
| `eta` | unsigned integer, Unix seconds UTC | opt.: only in `responding`, and there whenever the helper's Station can estimate it | when the helper expects to reach the position it is responding to: the latest `pob_pos` it holds for the `em_id`, else the latest `pos`. Straight-line distance ignores land (decision 16), so the helm shows it as an estimate. A missing estimate never blocks the message | decision 17 |
| `text` | text, valid UTF-8, at most 1,536 bytes | opt. | short text | grid accounting spec, "Emergency exception" |


**`alert_kind` values** (ADR-030 decision 16). The known values are these, in lowercase ASCII as written, and a receiver compares them byte for byte. Each falls in one row of decision 16's alarm table. The table's limits stay in the ADR, at the helm, outside this format.

| `alert_kind` | Row of decision 16's table |
|---|---|
| `medical`, `fire`, `flooding`, `collision`, `person_overboard`, `abandoning_vessel` | Medical, fire, flooding, collision, person overboard, abandoning vessel |
| `grounding`, `disabled`, `security` | Grounding, disabled, security |
| `severe_weather`, `other` | Severe weather, other |

A sender uses only these values, and `other` for anything that fits no other row. Any other value is an unknown `alert_kind` (§12.3): forwarded unchanged, with a general notice. A later version may add values to this list. It never renames a value or moves it to another row, because a 1.0 Station keeps the meaning it shipped with.

A **position** is a map of three unsigned or negative integers: `lat` and `lon` in units of 10^-5 degree (about 1.1 m at the equator; `lat` from -9,000,000 to 9,000,000, `lon` from -18,000,000 to 18,000,000, east and north positive), and `fix`, the Unix time in seconds UTC of the fix the position came from. A sender rounds to the nearest unit; it never sends more precision than its fix has.

**Size budget** (deterministic CBOR with these keys; the numbers are upper bounds, so the 2 KiB cap of §12.3 can be checked):

| Part | At most |
|---|---|
| `version`, `kind` and their keys | 20 B |
| `outer` (`band`, `class`, `dest`) | 64 B |
| `inner` without `text`: `em_id` 23, `seq` 9, `type` 38, `alert_kind` 44, `created` 17, `pos` 36, `pob_pos` 40, `about` 11, `speed` 9, `eta` 13, map header 1 | 241 B |
| signer key id, signature and their framing | 100 B |
| **everything but `text`** | **425 B** |
| `text` with its key and header | 1,544 B |
| **whole object** | **1,969 B**, under 2,048 |

### 12.3 Size and forwarding unknown things

- **2 KiB for the whole object**, signature and position included. A receiver checks the size before anything else. When the object does not fit, the sender shortens `text`. It never drops the position (Commodore on station #823, point 3).
- **Over 2 KiB, or malformed: dropped.** An `emergency` object over 2,048 bytes, or one whose frame or required fields (§12.2) don't parse, is dropped and logged. It is never forwarded, by radio or to the Wharf, and the unknown-things rule below does not apply to it.
- **Forward the bytes received.** A Station forwards exactly the bytes it rebuilt, never a re-encoding, so the signature still verifies at the next Station.
- **Unknown `type`, `alert_kind` or field.** A Station forwards the object unchanged and shows a general notice at the helm. It does not refuse it. This is the rule §9 gives for every other kind turned around: 1.0 Stations must carry what 2.0 Stations send.
- **Unknown version.** The frame does not change between versions: `version`, `kind`, `outer` with `band` 0 and `dest`, the signer key id and the signature, and the signature input is the `version`, `kind`, `outer` and `inner` bytes **as received**. So a 1.0 Station checks the signature of a later version's object without parsing its `inner`. After that check, an unknown version is treated like any other object: verified, it is forwarded unchanged; signed by a key the Station doesn't hold, or failing its check, Q87 decides (§12.6). The unknown-things rules never forward an object whose signature failed.

### 12.4 Receipts in Band 0

- **What cancels a radio forward.** A `receipt` (§6) with status `wharf_stored`, **not sealed**, with `mail_fp` set to the `emergency` object's fingerprint and `msg_id` to its `em_id`, signed by the Wharf receipt key (OPEN-10).
  - **It must verify first.** A receipt whose signature doesn't verify against a Wharf receipt key the Station holds cancels nothing, is not counted (below), and is not forwarded by radio (the Q87 rule for an object a Station can't verify). A forged unsealed receipt can therefore not silence a real distress call at a Station that holds the key.
  - **Where the key comes from.** The Wharf receipt key is installed at Station setup with the directory key, and replaced through the key directory as the directory key is (OPEN-10). A Station without it treats every receipt as unverified: it keeps forwarding the `emergency` object until the emergency is handled.
  - It is the same object and status as §6 flow 1. The only difference is that it is unsealed, because every relay must read it.
  - Stations repeat it on the air as they repeat the `emergency` object.
  - Hearing another Station forward the object is **not** a receipt. A Station that hears one holds its own copy, and tries again if no receipt follows (decision 14).
- **Forwarding vs. handled.**
  - A receipt stops the forwarding of **that object**.
  - The emergency as a whole (`em_id`) is handled only on `authorities_contacted`, `false_alarm` or `cancel` (decision 13). Until then a new follow-up is forwarded again.
- **Who may end an emergency.** A message ends an `em_id` only when it verifies and comes from a signer allowed to end it:
  - `false_alarm` and `cancel`: signed by the **same key** as that `em_id`'s `alert`. A Station that hasn't heard the `alert` can't check this, so for it nothing ends the `em_id` until it has.
  - `authorities_contacted`: signed by **any key the Station holds**. That covers the `alert`'s key, a helper Station whose helm pressed "I have contacted the Coast Guard" (decision 17), and the Wharf receipt key. Decision 13 makes a person's confirmed contact the end, whoever's helm it came from. An `authorities_contacted` signed by a key the Station doesn't hold is unverified: Q87 applies, and it ends nothing.
  - A `false_alarm` or `cancel` from any other signer is forwarded like any follow-up but **ends nothing**. A helper takes back its own response with `responding_withdrawn` (below), not with `cancel`. Whether a rescue authority's or a coast station's key may end one is open in ADR-030.
  - **What this leaves open.** A Station whose key the receiver holds can still end an `em_id` with a false `authorities_contacted`. That is decision 13 as written: a person's confirmation counts. The helm shows who confirmed (the signer's Station name), and the boat in distress sees it with the count below.
- **What the boat in distress is shown** (decision 14), for its `em_id`:
  - the number of **helpers responding**: distinct signers, other than the `alert`'s, whose latest verified `responding` or `responding_withdrawn` for the `em_id` (highest `seq`) is a `responding`;
  - **Withdrawing a response** (decision 17: responding "can be withdrawn"). A helper sends `responding_withdrawn`, signed by the same key as its `responding`, numbered in its own `seq` like that `responding`. It takes that signer out of the count, and a later `responding` from it puts it back. It ends nothing and is forwarded like any follow-up. One from a signer with no earlier `responding` changes nothing;
  - separately, yes or no: **the Wharf has it** (at least one verified `wharf_stored` receipt). Every receipt is signed by the Wharf, so receipts are never added to the helper count.

### 12.5 On the air

The radio carriage is in the station issues, not in this format: a `CQFRAME`, then the object as OCP broadcast FEC (ocp-draft §10), passes repeated until a receipt comes. The radio is used only after the voice-busy check (decision 15). The rebuilt object's signature makes it authentic, which ocp-draft §10.5 leaves to the broadcast design (AUTH-7).

### 12.6 Open, for the owner

- **Q86, the first radio forward.** ADR-030 decision 13 makes forwarding automatic. The US legality record (`docs/research/one-to-many-transmission-legality-2026-12.md` §4 row 4b) reads automatic relay by an unattended Station as not allowed on the present read. The proposal is a Station setting, `confirm_first_forward`, on by default:
  - a person at the helm confirms a Station's first **radio** forward of an `emergency` object;
  - handing it to the Wharf over the Internet never waits for a person;
  - the simulator shows no lost deliveries with this gate (`ONE2MANY.md`, Anders 3).
- **Q87, a signer the Station does not know.** The proposed default:
  - an object whose signer key the Station doesn't hold is **not forwarded by radio**;
  - a Station with Internet hands it to the Wharf marked unverified;
  - an object whose signature fails is dropped.
  - **Cost:** a real distress from a boat whose key this Station doesn't hold is not passed on by radio. So the helm must show "unverified emergency heard" at once.
- Repeat rates and how far each kind travels stay open in ADR-030. The alarm limits by kind are its decision 16 (owner Q91, 2026-12-29), at the helm and outside this format. The `alert_kind` values that name those kinds are in §12.2.

Test vectors for this section are station #838 (Q106).

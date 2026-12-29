# ADR-009 — Personal-traffic placement and encryption boundaries

Date: 2026-09-22
Status: ACCEPTED DESIGN; implementation and production security validation remain outstanding.
Authority: owner's 2026-09-22 band-placement and encryption-boundary decisions.

## Decision

Band 1 coordinates shared network access and reachability. Band 2 performs ordinary personal mail service, including the metadata and control needed to discover, request, transfer, and reconcile mail. Band 0 retains Emergency payload and its associated control. Band 3 carries ordinary public background updates.

Public HF traffic in Bands 0, 1, and 3 is unencrypted. Owner direction (2026-12-05): personal Band 2 traffic must be encrypted. Legal, operational, technical, and cost feasibility remain production gates, not permission for plaintext fallback. It is not a user choice or a per-connection negotiation between plaintext and encryption.

All personal Band 2 content and metadata must be encrypted from the originating ship Station to the OceanMail Server, and from the Server to the receiving ship Station. Relays and gateways carry ciphertext without access to personal plaintext. The deployed personal-traffic path must have no plaintext transmission capability, fallback mode, downgrade setting, or negotiation outcome.

The earlier unresolved deployment choice is superseded by the owner's 2026-12-05 encryption direction. If encrypted operation proves impractical or impermissible, return the issue to the owner for a separate decision; do not silently introduce a plaintext deployment or fallback.

## Band placement

| Band | Included traffic |
| --- | --- |
| 0 — Emergency | Emergency announcements, coordination, payload, receipts, duplicate suppression, stop-flow, and tombstones. Public over HF. |
| 1 — Shared network coordination | Station discovery/presence, contact requests, relay/gateway availability, reachability advertisements, route establishment and repair, public Grid state, Station-level channel/time negotiation and airtime grants, shared-broadcast announcements, and authenticated Server-promoted urgent public updates. Public over HF. |
| 2 — Ordinary mail service | Personal manifests/Available metadata, retrieval requests, message/component inventories, partial/resume state, custody evidence, destination receipts, repair/status probes, ordinary stop-flow and delivery tombstones, mailbox and usage-accounting reconciliation, bodies, and selected attachments. Both local-account and third-party relay service remain here. |
| 3 — Public background | Ordinary shared datasets, configuration, software, firmware, and other public background updates. Public over HF; eligible urgent updates may be promoted by the Server to Band 1. |

Classification follows purpose: network-level route repair belongs in Band 1; repair of a particular ordinary message delivery belongs in Band 2. Station-level access negotiation belongs in Band 1; account-specific work selection belongs in Band 2. Public control must not expose personal manifests merely to simplify coordination.

Only authenticated, authorized Server designations may promote shared public updates. Important remains message metadata, not sender-controlled transport precedence. Promotion does not make an update Emergency or grant the route-establishment exception.

## Band 2 internal scheduling

The band assignments and confidentiality boundaries are the operating baseline. Detailed in-band ordering and batching remain subject to later refinement; the following records current scheduling intent.

Within a Band 2 opportunity:

1. Process compact delivery evidence, stop-flow, and tombstones that can suppress unnecessary work.
2. Exchange enough authorized manifests, requests, and resume state to select useful transfers.
3. Transfer bounded payload batches.
4. Exchange resulting custody/progress evidence and reconsider pending control between batches.

This is not a requirement to complete every manifest before any payload moves. An account may synchronize Available metadata and finish without requesting content. Ordinary content still requires recipient selection; metadata synchronization does not authorize automatic download.

New stop-flow or delivery evidence must receive expedited processing at the next safe transport boundary rather than wait behind a large attachment or a later lease while redundant data continues to be sent.

Essential link acknowledgments and safe teardown remain part of the exchange they support. Transport-owned framing, ARQ, resume, and authoritative payload stores remain with HERMES/Mercury/UUCP or the accepted transport. This decision does not create a second reliability protocol.

Account-specific metadata consumes the relevant account's airtime share; relay-specific metadata consumes the relevant relay share. This does not automatically debit user payload-byte quotas. Local/relay fairness, account/peer fairness, and truthful Station airtime accounting remain required.

Band 1 retains its normal cap and necessary route-establishment exception; Band 2 uses the available remainder; Band 3 has no reserved share; Band 0 preempts ordinary work. Lease duration and normal Band 1 cap are independent configurable inputs. Ten/four minutes were arithmetic examples, not selected defaults or a fixed ratio.

## Encryption connections and trusted endpoints

| Connection | Accepted policy |
| --- | --- |
| Client ↔ own ship Station | Always application-connection encrypted and authenticated over Wi-Fi, Ethernet, or another local network. Local-network security alone is insufficient. |
| Client ↔ OceanMail Server directly over Internet | Always application-connection encrypted and authenticated, including hosted/Station-less operation. |
| Ship Station ↔ OceanMail Server over an HF/relay/gateway path | Personal content and metadata remain encrypted through intermediaries. Encryption terminates at the Station and Server, not at a forwarding gateway. |
| Gateway ↔ Server over Internet | Always an authenticated encrypted connection; it can carry the already-encrypted personal objects. |
| Server ↔ external mail provider | A separate SMTP transport-security boundary. Encryption depends on destination support and delivery policy; universal encrypted external delivery is not claimed. |
| External recipient ↔ their provider | Controlled by that provider and the recipient's client. |

The client, own ship Station, OceanMail Server, and relevant external mail provider can process plaintext. Relay Stations and gateways do not receive personal decryption keys merely because they carry traffic. This is not user-to-user E2EE excluding the OceanMail Server or own ship Station.

The Station and Server can prepare/compress content before encryption on their respective outgoing protected paths. Forwarding nodes do not need plaintext for carriage. Packet framing, nonpersonal routing fields, and visible traffic patterns require a minimized outer envelope; detailed field classification remains protocol design work. No claim of anonymity or hidden RF activity is made.

For direct native Station-to-Station delivery, [ADR-016](ADR-016-station-keys-and-boat-to-boat-delivery.md) defines sealing to the authorized destination Station keys and to the Server copy. Relays carry the ciphertext, and delivery need not wait for the Server if a valid destination key record is available.

## Failure and independent security requirements

Missing/untrusted keys, unsafe nonce/random state, encryption errors, or incompatible security formats block personal transmission. Corrupt or unauthentic ciphertext is rejected. Recovery is queueing, retry, repair, or an explicit error—not plaintext transmission.

Radio disconnection is a transport failure. Already-sealed objects may be retained and retransmitted/resumed without plaintext exposure. Key recovery, authenticated key distribution, rotation, offline validity, replay protection, and safe storage remain security design requirements.

Authentication, integrity, authorization, and replay protection are required independently of confidentiality. Public messages cannot confer mailbox authority. Reusable passwords, private keys, and long-lived bearer secrets must not be sent over shared plaintext HF links.

Public Emergency traffic retains existing technical, legal, and authentication/authorization gates. Public bands do not imply permission for arbitrary transmitters to issue trusted commands.

## Supersession and implementation

This decision supersedes ADR-008's original ordinary-manifest/receipt/control placement and the earlier proposal for runtime plaintext/encrypted selection. ADR-008 and the privacy, delivery-evidence, and accounting specifications are reconciled with this decision. Component traffic classification, private-control formats, key management, and security enforcement remain implementation work; existing laboratory evidence does not prove these requirements. ADR-016 defines the native direct-delivery boundary. The cryptographic suite and operational key handling remain open. No physical RF authorization or production cryptography is selected here.

## Owner decisions and security design follow-up (2026-12-05)

### Accepted: public authenticated software updates

- Station software and firmware updates remain public, unencrypted Band 3 objects, with authenticated Server promotion to Band 1 under ADR-008.
- Require a digitally signed release manifest containing SHA-256 hashes of update artifacts. Stations must verify the manifest against a trusted release-signing public key and verify the artifact hash before installation, regardless of transport. Reject invalid or missing signatures and mismatched hashes. An unauthenticated hash alone cannot prevent malicious replacement of both package and hash.
- Signature algorithm, manifest format, trust-root provisioning, signing-key custody/rotation/revocation, anti-rollback/replay protection, and installation/recovery mechanics remain open. Separation of release-signing authority from operational Server authority is a recommendation, not a selected implementation.

### OCP and encrypted objects

OCP framing stays cleartext. The preferred design for evaluation is to compress where appropriate, seal/authenticate each transfer object once, keep ciphertext immutable across relay hops and retries, and resume using existing OCP byte ranges. Mercury owns in-session ARQ; do not introduce a second retransmission protocol or a key exchange per fragment. Whole-object authentication does not independently authenticate partial byte ranges; evaluate authenticated chunks only if justified. Object granularity, cryptographic suite and offline key distribution remain open.

### Unresolved: relay-actionable ordinary tombstones

ADR-005 requires compact delivery evidence to suppress redundant forwarding, but relays cannot act on entirely sealed tombstones whose targets they cannot identify. Investigate minimal authenticated relay-actionable fields, potentially a stable opaque relay-visible reference bound to authorized receipt/stop-flow evidence, distinct from the sealed logical ID. OCP ciphertext fingerprints identify particular objects, not necessarily all attempts/components of a logical message. Resolve destination authority, scope, replay/freshness, correlation leakage and retention before destructive actions. No identifier format, wire format, band reassignment or authorization mechanism is approved. Custody is not final delivery. Emergency control remains Band 0.

### Other open security work

*Owner, 2026-12-29 (Q90): whether a Station unlocks its encrypted drive by itself after a power cut, or waits for a passphrase, is a Station admin setting. See `DECISIONS.md`.*

Implement the ADR-016 trust boundary. Choose the cryptographic suite, sealed-object encoding and operational details for key distribution, rotation, revocation, recovery and storage. Distinguish hostile relays, compromised Station hosts and ordinary Station administrators. Existing at-rest and per-user authorization requirements remain unchanged.

Restricting customer OS root/shell access is tabled by the owner, particularly because standalone Stations on owner-controlled laptops make a universal prohibition impractical (ADR-010). This does not relax existing application authentication, authorization or storage-security requirements.

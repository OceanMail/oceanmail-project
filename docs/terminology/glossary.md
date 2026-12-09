# OceanMail Shared Terminology

Status: CURRENT

- **OceanMail Desktop** — current desktop client product, built on a pinned Thunderbird foundation.
- **OceanMail Station** — persistent onboard/edge communications service that may run headless and serve multiple clients.
- **OceanMail Server** — hosted Internet-side application/service boundary.
- **OMail** — native OceanMail message/mail semantics; not synonymous with conventional Internet email or an external service such as Winlink/SailMail.
- **Grid** — user-facing term for OceanMail's constrained/intermittent communications environment and the Station observations/control state associated with it. Use `Grid` in product UI and current documentation rather than introducing a separate `OceanNet` network brand. `Grid` does **not** imply that OceanMail requires or already implements a global multi-hop mesh; direct Station/gateway/service operation is valid and multi-hop remains evidence-gated.
- **Logical OMail message ID** — durable application identity for one OMail message across retries, lower-layer job-ID changes, relay handoffs, and later repair attempts. An RFC `Message-ID` may be correlation evidence but is not sufficient authorization or globally trustworthy logical identity by itself.
- **Available** — private account-scoped metadata describing content held elsewhere before constrained-link payload retrieval; not an IMAP folder and not already-local message content.
- **Delivery receipt** — returned evidence that the applicable authoritative destination has durably accepted/stored the message to the level claimed. It is not the same as transport/session success, an intermediate relay handoff, or proof that a human read the message.
- **Delivery tombstone** — compact, longer-lived record that a logical message has already reached its authoritative destination, retained to suppress stale re-injection after larger payload/cache state has expired.
- **Relay responsibility** — future Grid/control state in which a Station agrees to actively attempt to advance eligible traffic. It is not final-delivery evidence and does not automatically require the source or other holders to delete their copies. Multi-hop execution remains evidence-gated.
- **Emergency** — exceptional user-originated traffic class that may change transport precedence under accepted safeguards/policy.
- **Ordinary** — normal user mail traffic. There is no current sender-selectable ordinary transport Priority class.
- **Important** — conventional/interoperable message metadata. It does not buy or grant RF/Station/relay precedence, gateway/path preference, credits, or quota class.
- **STORE / TRANSPORT Plane** — Station term for durable holding/movement of accepted traffic and transport/receipt evidence.
- **GRID / CONTROL Plane** — Station term for Grid observations, topology, relay/gateway policy, telemetry/reputation inputs, OChat Grid behavior, and future selection/routing intelligence.
- **Eager relay** — relay mode that advertises/volunteers broadly subject to resource controls.
- **Reluctant relay** — non-advertising/fallback relay behavior for Emergency or stranded/stalled ordinary work according to accepted policy; not relay Off.
- **Full Gateway** — normally offers ordinary third-party gateway service.
- **Minimal Gateway** — normally does not offer ordinary third-party service but may be used by accepted Grid fallback policy for stranded/stalled ordinary traffic.
- **Gateway Off** — no ordinary third-party gateway service; Emergency may remain eligible when technically, legally, and operationally permitted.
- **OMGP** — historical clean-sheet OceanMail protocol concept for a worldwide, multi-modal, independently administered maritime grid. Its requirements may inform future GRID / CONTROL work, but OMGP is not a current protocol, dependency, or synonym for the current GRID / CONTROL plane.
- **BEMPIC** — frozen protocol research for compact/interruption-tolerant application synchronization; not an active mandatory OceanMail 0.2 layer.
- **M4P** — external Multi-Modal Maritime Mesh Protocol researched during OceanMail 0.1. It is tabled for 0.2 and may be used as prior art; it is not an active dependency or the current OceanMail transport architecture.
- **HERMES/Mercury** — current upstream-first constrained-communications foundation used by Station integration.

## OCP terms

- **OCP (OceanMail Custody Protocol)** — OceanMail's thin framing and custody layer inside one link session. It runs Station-to-Station over any RF link (HF through Mercury's ARQ today) and relies on the link for in-session delivery and ordering. The Server never speaks OCP. OCP is a 0.x prototype until the owner declares 1.0. See [ADR-014](../decisions/ADR-014-thin-framing-custody-layer-on-mercury-arq.md), [ADR-025](../decisions/ADR-025-ocp-scope-rf-only-and-encrypted-gateway-server-leg.md) and the [OCP draft](../specifications/ocp-draft.md).
- **Custody (not delivery)** — an OCP record that the next hop holds a verified, durable copy of an item (CUSTODY status 0). It never means delivery to a mailbox or that a person read the message; that evidence is an OMail receipt (ADR-005). An item without custody stays queued and is offered again. See [OCP draft §1 rule 7](../specifications/ocp-draft.md#1-rules-carried-from-adr-014-these-hold-for-every-version) and [ADR-014](../decisions/ADR-014-thin-framing-custody-layer-on-mercury-arq.md).
- **Item** — the unit OCP carries, identified on the wire by its fingerprint (first 16 bytes of SHA-256 over the bytes as sent). The item is opaque to OCP. The accepted target is a full OMail object; today the Station mail path carries a mail-shaped item. See [OCP draft §1–§2](../specifications/ocp-draft.md#2-encoding).
- **Offer / want** — the OFFER message lists the items a side has to send (fingerprint, size, band, flags). The WANT message answers with the byte ranges the receiver still needs, so a partial item resumes from its stored length. In OCP 0.2 both sides offer and want in every session. See [OCP draft §3](../specifications/ocp-draft.md#3-messages-01) and [§7.2](../specifications/ocp-draft.md#72-session-02).
- **PROGRESS** — OCP 0.2 message in which a receiver reports how many bytes of an item it now holds durably. It is a liveness and diagnostics signal that refreshes the sender's guard timer. It is never custody and never causes a resend. See [OCP draft §7.1](../specifications/ocp-draft.md#71-new-message).
- **Gateway Station** — a Station with Internet (a shore gateway, or a boat Station on Starlink or Wi-Fi in gateway mode). OCP stops there: the gateway talks to the Server over a standard, always-encrypted Internet protocol, and that hand-off needs its own evidence step. See [ADR-025](../decisions/ADR-025-ocp-scope-rf-only-and-encrypted-gateway-server-leg.md).
- **Relay Station** — a Station that takes custody of an item and then becomes the caller toward the next hop, which GRID / CONTROL chooses. The item and its fingerprint stay unchanged end to end, and handing on is never deletion. Relays do not get personal decryption keys by carrying traffic. See [OCP draft §5](../specifications/ocp-draft.md#5-multi-hop) and [ADR-009](../decisions/ADR-009-personal-traffic-and-encryption.md).

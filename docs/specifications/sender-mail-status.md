# Sender mail status

Status: **PROPOSED** (owner requirement 2026-12-16 16:56 AKST; labels and mapping not yet accepted).

## Requirement

Jurgen, 2026-12-16: senders should see the status of mail they have sent: queued, in progress, sent, delivered, received, or rejected with a code (for example mailbox full, or refused by recipient).

## Rules this must keep

- ADR-005: an intermediate hand-off is not delivery. "Delivered" needs returned evidence from the authoritative destination. Missing evidence means unknown, not failed. Reading is separate.
- Station status API (`oceanmail-station` `docs/STATION_STATUS_API.md`): a later step never fills an earlier empty one. The label shown is driven by the strongest recorded step only.
- ADR-016: boat-to-boat delivery is notice, then approval, then transit. Each is its own step.
- DECISIONS 2026-09-11: no user-facing Outbox. Status lives on the Sent message.

## Labels and the evidence each needs

One label per message, from the strongest evidence held. Each label has a detail line saying what was proven, by whom, and when.

| Label | Shown when | Evidence (recorder) | Does not mean |
| --- | --- | --- | --- |
| Queued | The sender's Station holds the message durably and is waiting for a link or schedule. | `accepted_into_station_postfix` (later: OMail object store accept). | It has left the boat. |
| In progress | Work has started but no next hop holds a copy yet: link session open, notice offered, bytes moving, or a temporary failure being retried. Detail shows which, and the retry reason/code for temporary failures (4.x.x). | Link attempt records; OCP offer/want. `left_postfix_queue` alone counts here, never as Sent. | Anything reached the next hop. |
| Sent | The next hop holds a verified durable copy: another Station (OCP custody) or the Wharf over the encrypted gateway leg. | `ocp_custody_received_by_next_hop`; Wharf accept (no recorder yet). | The destination has it. A message can stay Sent for days; that is unknown, not failed. |
| Delivered | The authoritative destination for the recipient holds it. OceanMail recipient: the recipient's mail home (Server mailbox, ADR-015) stored it and returned a receipt. Internet recipient: the recipient's mail server accepted it (SMTP 250 to the final MX, reported back from mailcow). | `remote_mailbox_receipt_observed` / `returned_remote_receipt_observed` (no recorders yet); mailcow delivery result (no path yet). | Internet: the recipient's server may still filter or forward it. Nobody read it. |
| Received | OceanMail recipients only: the message reached the recipient's own Station or device (approved and transferred, ADR-016 transit), proven by a returned receipt. Never shown for Internet recipients: there is no evidence for it. | Destination Station receipt item (no recorder yet). | Read. See owner question Q46. |
| Rejected (code) | Explicit negative evidence from an authoritative party. Final; no automatic retry. | Postfix/mailcow 5.x.x bounce or DSN; Station or Server policy refusal; recipient decline (pending Q47). | — |

"Read" is not a sender status in this proposal (owner question Q46).

## Rejection codes

Show a plain-language reason, with the raw code in the detail line. The code is the enhanced status code (RFC 3463) when one exists, otherwise an OceanMail code.

| Reason shown | Typical source and code |
| --- | --- |
| Recipient's mailbox is full | SMTP 5.2.2 (4.2.2 is temporary: In progress, retrying) |
| No such recipient | SMTP 5.1.1; OceanMail directory: unknown address |
| Refused by the recipient's server (policy/spam) | SMTP 5.7.x |
| Too large | SMTP 5.3.4; OceanMail item over the radio maximum (256 KiB, Q38) or the hard attachment maximum (Q4) |
| Gave up after retrying | Postfix queue lifetime expired; OceanMail repair limit (ADR-005 rule 6) |
| Declined by the recipient | ADR-016 decline (only if Q47 = show) |
| Refused by your Station or OceanMail | Quota, budget, or policy refusal at submission |

Temporary failures (4.x.x, link down, budget exhausted) never become Rejected by themselves. They stay In progress with the reason, until a final bounce or the repair limit.

## What is missing today

- No recorder for `sent_over_link`, the Wharf accept, the mailbox receipt, the returned receipt, or the destination Station receipt.
- No path for mailcow delivery results and DSNs to travel back to the sender's Station (Wharf → gateway Station → OCP item to the sender's Station).
- No receipt item format (ADR-005 compact receipt; the OMail object format is not decided).
- Desktop Sent column (mockup `DesktopSent`) reads `strongest_recorded_step` from `/api/v1/accounts/{account_id}/sent`; it needs the label mapping above.

## Cost

Receipts and bounces are small control items and suppress retransmission (ADR-005), so they ride as high-value microtraffic. Each label above Sent costs at least one return item per message over radio. Whether every message gets a Delivered receipt over HF, or only on request, is not decided here.

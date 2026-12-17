# Sender mail status

Status: **ACCEPTED labels** (owner 2026-12-17 07:42 AKST); evidence mapping and rejection codes PROPOSED ("a good start").

## Requirement

Jurgen, 2026-12-16: senders should see the status of mail they have sent: queued, in progress, sent, delivered, received, or rejected with a code (for example mailbox full, or refused by recipient).

## Rules this must keep

- ADR-005: an intermediate hand-off is not delivery. "Delivered" needs returned evidence from the authoritative destination. Missing evidence means unknown, not failed. Reading is separate.
- Station status API (`oceanmail-station` `docs/STATION_STATUS_API.md`): a later step never fills an earlier empty one. The label shown is driven by the strongest recorded step only.
- ADR-016: boat-to-boat delivery is notice, then approval, then transit. Each is its own step.
- DECISIONS 2026-09-11: no user-facing Outbox. Status lives on the Sent message.

## Labels and the evidence each needs

Owner defined the labels 2026-12-17 07:42 AKST. One label per message, from the strongest evidence held. Each label has a detail line saying what was proven, by whom, and when.

| Label | Owner definition | Evidence (recorder) | Does not mean |
| --- | --- | --- | --- |
| Queued | My local Station has it. | `accepted_into_station_postfix` (later: OMail object store accept). | It has left the boat. |
| In progress | Transmitting to the next hop or gateway. Temporary failures (4.x.x, link down, budget) stay here with the reason shown. | Link attempt records; OCP offer/want. `left_postfix_queue` alone counts here, never as Sent. | Anything reached the next hop. |
| Sent | In transit to the Server: a next hop (relay or gateway Station, or the Wharf) holds a verified durable copy. | `ocp_custody_received_by_next_hop`; Wharf accept (no recorder yet). | The destination has it. A message can stay Sent for days; that is unknown, not failed. |
| Delivered to Mailbox | The recipient's mailbox on the Server has it (ADR-015 mail home), proven by a returned receipt. If the recipient's Station receives it first, this step is recorded silently and the sender sees Received. | `remote_mailbox_receipt_observed` / `returned_remote_receipt_observed` (no recorders yet). Internet recipient: see Q48. | Anyone read it. |
| Received | The recipient's Station has received it (ADR-016 approval and transit), proven by a returned receipt. OceanMail recipients only; never shown for Internet recipients. | Destination Station receipt item (no recorder yet). | Read. |
| Rejected (code) | Explicit final negative evidence from an authoritative party. No automatic retry. | Postfix/mailcow 5.x.x bounce or DSN; Station or Server policy refusal. Never a recipient refusal (see below). | — |

Ordering: a label never moves backwards, and a later label is never inferred from an earlier one. "Delivered to Mailbox" being silent when Received arrives first is a display rule only; both receipts are kept as evidence.

## Recipient refusal

Owner 2026-12-17 07:43 AKST: no notice to the sender when the recipient refuses a message (ADR-016 decline). The sender's status stays at the strongest delivery label it reached; refusal is never shown as Rejected.

## Read receipts

Owner decision 2026-12-17:

- The sender may request a read receipt per message. Compose shows a notice that it costs part of the sender's budget.
- The sender of the original mail pays the full transit cost of the read receipt. The recipient pays nothing.
- Recipients can set "reject all read receipts" in Desktop or Station settings. A rejected request returns nothing; the sender's status stays at the strongest delivery label.
- A read receipt is shown as a separate "Read" line, not as a delivery label.

Open: the budget metric. Owner: cost needs a full metric, not bytes alone; likely airtime too, because relays spend their airtime and need compensation, such as extra airtime allowance. This is its own discussion (Q49) and belongs with the grid accounting spec (`grid-accounting-metering-and-service-policy.md`).

## Rejection codes

Show a plain-language reason, with the raw code in the detail line. The code is the enhanced status code (RFC 3463) when one exists, otherwise an OceanMail code.

| Reason shown | Typical source and code |
| --- | --- |
| Recipient's mailbox is full | SMTP 5.2.2 (4.2.2 is temporary: In progress, retrying) |
| No such recipient | SMTP 5.1.1; OceanMail directory: unknown address |
| Refused by the recipient's server (policy/spam) | SMTP 5.7.x |
| Too large | SMTP 5.3.4; OceanMail item over the radio maximum (256 KiB, Q38) or the hard attachment maximum (Q4) |
| Gave up after retrying | Postfix queue lifetime expired; OceanMail repair limit (ADR-005 rule 6) |
| Refused by your Station or OceanMail | Quota, budget, or policy refusal at submission |

Temporary failures (4.x.x, link down, budget exhausted) never become Rejected by themselves. They stay In progress with the reason, until a final bounce or the repair limit.

## What is missing today

- No recorder for `sent_over_link`, the Wharf accept, the mailbox receipt, the returned receipt, or the destination Station receipt.
- No path for mailcow delivery results and DSNs to travel back to the sender's Station (Wharf → gateway Station → OCP item to the sender's Station).
- No receipt item format (ADR-005 compact receipt; the OMail object format is not decided).
- Desktop Sent column (mockup `DesktopSent`) reads `strongest_recorded_step` from `/api/v1/accounts/{account_id}/sent`; it needs the label mapping above.

## Cost

Receipts and bounces are small control items and suppress retransmission (ADR-005), so they ride as high-value microtraffic. Each label above Sent costs at least one return item per message over radio. Whether every message gets a Delivered receipt over HF, or only on request, is not decided here.

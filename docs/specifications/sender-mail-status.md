# Mail status: outbound (sender) and inbound (recipient)

Status: **ACCEPTED labels** (owner 2026-12-18 09:55 AKST; earlier answers 2026-12-17). Evidence mapping and amendment wording PROPOSED.

## Requirement

Senders see the status of each message they sent. The full status from start to end is for grid-to-grid mail. For Internet recipients the sender only needs to know the mail left our mail server.

## Rules this must keep

- ADR-005: an intermediate hand-off is not delivery. Missing evidence means unknown, not failed.
- Station status API (`oceanmail-station` `docs/STATION_STATUS_API.md`): a later step never fills an earlier empty one.
- ADR-016: boat-to-boat delivery is notice, then approval, then transit.
- No user-facing Outbox folder on the client (DECISIONS 2026-09-11). "Outbox" in these labels means the Server's outgoing stage, not a client folder.

## Outbound labels (sender)

These labels are for outbound mail only. "Outbox" is a status of outbound mail, not a folder in Desktop.

One label per message, from the strongest evidence held. A label never moves backwards.

| Label | Meaning | Evidence |
| --- | --- | --- |
| Queued | Waiting on my local Station for airtime. | Station accepted the message (`accepted_into_station_postfix`; later the OMail object store). |
| Transmitting | Being transmitted to the next hop or gateway. | Link session / OCP offer-want for this item. |
| In Transit | Has left my Station and is en route to the Server. | `ocp_custody_received_by_next_hop` (next hop holds a verified copy). |
| Delivered to Outbox | The Server has it. | Wharf receipt to the sender (see Return path). |
| Left Outbox | Grid recipient: the Server filed it in the recipient's mailbox. Internet recipient: it left our mail server for the Internet. Shown in a different color from Delivered to Outbox. | Wharf notice (mailcow filed it, or mailcow handed it off to the Internet). |
| Received | Grid recipients only: the recipient's Station has it. | Recipient's Station notifies the Server; the Server tells the sender in its next manifest delivery. |

Internet recipients stop at Left Outbox. There is no status for "accepted by the recipient's mail server": many servers send nothing back.

The Server's two outbox steps are silent work: it either places the mail in the recipient's mailbox (grid user) or sends it on to the Internet (email user). If the recipient's Station receives the mail before the sender hears Left Outbox, the sender's status goes straight to Received.

## Sent folder layout (Desktop)

Owner 2026-12-20 10:18 AKST: the Sent folder is dual purpose, like a game launcher's download view.

- **Queue section (top):** the user's outbound mail that has not left their Station (Queued, Transmitting). The user can reorder it: drag, or "send next". Reordering only changes the order within the user's own queue, never ahead of other users' mail (no sender Priority, DECISIONS 2026-09-06); Emergency mail and Station scheduling rules still apply.
- **Sent section (below):** once a message has left the Station (In Transit onward), it moves here, like a completed-downloads list.
- Both sections show each message's status and its hover amendment.
- This is still one Sent folder, not an Outbox folder (DECISIONS 2026-09-11 stands).
- Proposed: an opened sent message shows the same status line in its header, with a link to the full evidence trail.

## Inbound labels (recipient)

Inbound mail has its own statuses. The user gets a manifest listing the mail waiting for them and chooses what to download and in what order (ADR-016 notice, approval, transit; auto-approve rules may pre-select).

| Label | Meaning |
| --- | --- |
| Available | Listed in the manifest, not yet chosen. Can be deferred (not now, for example not over radio) or hidden; neither is a refusal. |
| Queued | The user chose to download it; waiting its turn. |
| Downloading | Being transferred to the user's Station. |
| Received | The user's Station has it. |

Mail from Internet senders gets these same inbound statuses; the outbound labels never apply to inbound mail.

## Inbox layout (Desktop)

Owner 2026-12-20 20:02 AKST: the Inbox mirrors the Sent layout. This replaces the separate "Available Mail" view of the earlier UI design (`USER-INTERFACE-DESIGN.md`, traceability UI-31; ADR-017's Available view becomes this section).

- **Available section (top):** every manifest item not yet downloaded. Each row shows sender, subject, the sizes of both versions (OMail and Original, ADR-029) and status (Available, Queued, Downloading). Actions: download, choose the version, reorder (drag or "get next"), **defer**, **hide**, refuse, block sender. Auto-approved mail goes straight to Queued.
- **Defer** is not a refusal, block or delete: it declines the download for now, for example "not over radio, fetch when on Internet". The item stays Available.
- **Hide** removes an item from the Available list without refusing it; "unhide" shows all hidden items again.
- **Condensed:** the section collapses to a summary line ("12 waiting, 340 KB") when it is empty or long, so it does not push received mail off the screen.
- **Received section (below):** downloaded mail, threaded as usual. A trimmed message shows that the Original is available, for a later upgrade.
- Desktop 1.0 views: Inbox, Sent, Trash. No user folders in 1.0.

## Trash folder (Desktop)

Owner 2026-12-20 10:45 AKST. Amends DECISIONS 2026-09-11 (Trash as a normal IMAP `\Trash` folder): the user cannot empty the Trash.

- Deleting a message moves it to Trash and queues a delete notice (or tombstone) on the user's Station. In Trash it looks like a normal message.
- While the delete notice is still on the Station, the user can pull the message back out; that cancels the notice.
- Once the notice has left the Station, the message is **locked** in Trash: shown light gray / partly transparent with a lock mark, and it can no longer be restored.
- When the Server confirms the deletion (or that it received the tombstone), the message disappears from Trash.
- Each Trash item shows a status like Sent and Inbox:

| Label | Meaning | Restorable |
| --- | --- | --- |
| In Trash | Delete notice queued on my Station, waiting for airtime. | Yes |
| Deleting | Delete notice being transmitted. | Yes, until it has left the Station |
| Locked | Notice has left my Station, waiting for the Server's confirmation. | No |
| (gone) | Server confirmed deletion or tombstone. | — |

Consistent with "the Server never deletes a user's mail until the user flags it": the delete notice is that flag. A delete that reaches the Wharf before the mail does deletes the Sent copy only (owner 2026-12-09).

## Status amendments (no Rejected status)

There is no separate Rejected label. A problem is shown as an amendment on the current label, visible on hover. Examples:

- Delivered to Outbox: "no confirmation of transmission to recipient".
- Left Outbox (Internet): "returned by recipient's server: mailbox full (5.2.2)" when a bounce does come back.
- Queued or Transmitting: "retrying: no link" or "waiting: budget".

Proposed amendment reasons, plain words first, code in the detail:

| Reason | Source and code |
| --- | --- |
| Recipient's mailbox is full | SMTP 5.2.2 (4.2.2 = still retrying) |
| No such recipient | SMTP 5.1.1; OceanMail directory: unknown address |
| Refused by recipient's server (policy/spam) | SMTP 5.7.x |
| Too large | SMTP 5.3.4; over the radio maximum (256 KiB) or the hard attachment maximum |
| Gave up after retrying | Mail server queue lifetime expired; OceanMail repair limit (ADR-005 rule 6) |
| Refused by your Station or OceanMail | Quota, budget or policy refusal at submission |

A recipient's refusal of a message (ADR-016 decline) is never shown to the sender.

## Recipient mailbox full

Owner 2026-12-20 10:37 AKST (Q50), amended 2026-12-20 14:12 AKST (ADR-029 decision 10): the Wharf stores no mail, so there is no Wharf hold. All limits are tunable named defaults.

- **Grid mail for a full OceanMail mailbox:** the Wharf hands it to mailcow like all mail. mailcow's own queue keeps it and retries (recommended Postfix default about 5 days), then returns "mailbox full (5.2.2)". The sender's copy stays in their mailcow Sent folder.
- Sender sees Delivered to Outbox with the amendment "recipient's mailbox is full, retrying until <date>" (from mailcow's delay notice) and can cancel the send.
- Recipient gets one manifest notice "mail waiting, mailbox full", not one per message, plus quota warnings at 80% and 95%.
- Retry window over: final amendment "mailbox full (5.2.2)".
- **Internet mail to a full OceanMail mailbox:** mailcow answers temporary 4.2.2; the sending server keeps and retries it (its usual ~5 days). OceanMail stores none of it.
- **OceanMail mail to a full Internet mailbox:** standard retry on 4.2.2, stop on 5.2.2; shown as an amendment on Left Outbox.

## Read receipts

- Off by default. The sender may request one per message; compose warns that it costs part of the sender's budget.
- The sender of the original mail pays the full transit cost of the receipt; the recipient pays nothing.
- Recipients can set "reject all read receipts" in Desktop or Station settings. Then nothing comes back and the sender's status is unchanged.
- A read receipt is a separate "Read" line, not a delivery label.

## Return path

- The Wharf confirms Delivered to Outbox and Left Outbox to the sender by any route, not necessarily through the gateway that carried the mail in. The gateway logs its own work but does not notify the sender of its own accord.
- The recipient's Station notifies the Server that it received the mail. The Server tells the sender in its next manifest delivery.
- Bounces that mailcow receives become amendments through the same Wharf notice path.

## Budgets

- Users have byte budgets. Receipts and read receipts are charged as bytes to the user who caused them.
- Each Station manages its airtime as its own budget, separate from users' budgets. A Station sharing its radio with voice and distress listening may only spend so much time per hour on data, as the law requires. A Station with a radio dedicated to OceanMail is the exception.
- Each Station also has a Station byte budget (relay and housekeeping traffic).
- Relays do not earn extra airtime for relay work: that would push shared radios toward the legal limit.
- Nobody calculates which Stations along a path have dedicated radios.

Details belong in `grid-accounting-metering-and-service-policy.md`.

## What is missing today

- No recorder or item for: the Wharf receipt to the sender, the Left Outbox notice, the recipient Station's receipt to the Server, the manifest notice to the sender, or bounce amendments.
- No item format for receipts and notices (waits on the OMail object format).
- Desktop Sent column reads `strongest_recorded_step` from `/api/v1/accounts/{account_id}/sent`; it needs these labels.

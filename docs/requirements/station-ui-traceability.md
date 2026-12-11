# Station UI traceability matrix

Status: **WORKING MATRIX, IN REVIEW.** Owner answers to Q1, Q2, Q4, Q5 and Q6 (2026-12-11) are folded in. Every remaining "retire-candidate" and every open question below needs an owner decision before it changes the design.

## Purpose

This file traces each requirement of the accepted 2026-09-02 OceanMail user-interface design to the current product. That design was written for the 0.1 prototype's single Station Suite application. The current product is a headless Station with a web app for phones and tablets ([ADR-017](../decisions/ADR-017-phone-and-tablet-client-station-web-ui.md)), plus a Thunderbird-based Desktop. OCP carries mail between Stations over radio ([ADR-025](../decisions/ADR-025-ocp-scope-rf-only-and-encrypted-gateway-server-leg.md)).

No requirement is dropped silently. Each one has a row, and each conflict or unclear scope points to a numbered question.

## Sources

All requirement sources are in the archived, read-only 0.1 prototype repository at commit `5761fdf`, cited as `0.1-prototype@5761fdf:docs/<file>:<line>`. Row IDs use these prefixes:

| Prefix | Source file | Rows |
|---|---|---|
| UI | `docs/USER-INTERFACE-DESIGN.md` | 70 |
| TR | `docs/OMAIL-TRANSFER-AND-RETRIEVAL-UX.md` | 27 |
| ACC | `docs/STATION-USERS-ACCOUNTS-AND-PRIORITY.md` | 12 |
| QS | `docs/OMAIL-QUOTAS-EMERGENCY-AND-SYNC-PRIORITY.md` | 10 |
| OC | `docs/OCHAT-DESIGN.md` | 19 |
| GR | `docs/OCHAT-GROUP-REGISTRY-AND-DISCOVERY.md` | 14 |
| LT | `docs/OCEANMAIL-LITE-AND-CLIENT-CONNECTIVITY.md` | 10 |
| LOC | `docs/CONSENSUAL-LOCATION-SHARING.md` | 6 |
| X | `docs/TEXT-LANGUAGE-AND-PRESENTATION.md` | 9 |
| A11Y | `docs/ACCESSIBILITY-DESIGN.md` | 9 |
| AUD | `docs/UI-DESIGN-DECISION-AUDIT-2026-08-31.md` | 6 |

The archived Station and Desktop mockups are in [`docs/history/station-ui-mockups/`](../history/station-ui-mockups/README.md). The September screens there are marked superseded, and they illustrate rather than add requirements. Two missing sources: `USER-INTERFACE-DESIGN.md` and the audit cite `OMAIL-TRANSFER-SCHEDULER-AND-GRID-BUDGET.md`, `TRUSTED-TIME-CONFLICTS-AND-REGULATORY-UPDATES.md`, `EMERGENCY-OMAIL-DESIGN.md`, `OMAIL-PRIORITY-AND-RELAY-SCHEDULING.md`, `EAGER-RELAY-INCENTIVES-AND-REPUTATION.md` and `POTENTIAL-FEATURES.md`. Those six were not in the source set for this cut, so any requirement that exists only there is not traced yet (question Q23).

## Current decisions used

[ADR-003](../decisions/ADR-003-client-station-server-boundaries.md) boundaries, [ADR-004](../decisions/ADR-004-station-store-transport-grid-control.md) Grid/Control and OChat placement, [ADR-005](../decisions/ADR-005-delivery-evidence-and-repair.md) evidence, [ADR-006](../decisions/ADR-006-centralized-public-internet-mail-boundary.md) Internet mail boundary, [ADR-007](../decisions/ADR-007-hf-link-capacity-tiers-and-survival-mode.md) capacity tiers, [ADR-008](../decisions/ADR-008-four-band-scheduling-and-channel-use.md) four bands, [ADR-009](../decisions/ADR-009-personal-traffic-and-encryption.md) encryption, [ADR-010](../decisions/ADR-010-station-deployment-model.md) deployment, [ADR-013](../decisions/ADR-013-station-lan-api-authentication.md) LAN authentication, [ADR-015](../decisions/ADR-015-account-home-crew-join-leave-and-purge.md) account home, [ADR-016](../decisions/ADR-016-station-keys-and-boat-to-boat-delivery.md) notice/approval and auto-approve, [ADR-017](../decisions/ADR-017-phone-and-tablet-client-station-web-ui.md) Station web app, [ADR-025](../decisions/ADR-025-ocp-scope-rf-only-and-encrypted-gateway-server-leg.md) OCP scope, and the [grid accounting](../specifications/grid-accounting-metering-and-service-policy.md) and [delivery evidence](../specifications/delivery-evidence-and-repair.md) specifications.

## Columns

- **Target**: `Station web` (the ADR-017 PWA), `Desktop` (Thunderbird plus the OceanMail extension), `both`, or `conflict` (it conflicts with a current decision, or the client is undecided).
- **Status**: `keep` (holds as written), `adapt` (holds in changed form), `retire-candidate` (superseded or prototype-only; needs confirmation), `retired` (decided: no longer a requirement), `deferred` (decided: not built now, not retired; revisit later).
- **Q**: the questions the row depends on.

**Totals:** 192 rows. Status: keep 94, adapt 41, deferred 43, retired 7, retire-candidate 7. Target: both 129, conflict 51, Station web 10, Desktop 2.

## Matrix


### UI: `USER-INTERFACE-DESIGN.md`

| ID | Source | Requirement | Target | Adaptation to OCP and the Station/Desktop split | Status | Q |
|---|---|---|---|---|---|---|
| UI-01 | `USER-INTERFACE-DESIGN.md:8` | Familiar desktop mail-client experience that makes intermittent, constrained, local-first communication explicit. | both | Desktop gets this from Thunderbird (Desktop decision 0005). Station web is a small PWA (ADR-017), so it carries the "make constraints explicit" half: Available, Sent evidence, link status. | keep |  |
| UI-02 | `USER-INTERFACE-DESIGN.md:23` | Light, mainly light-blue visual identity. | both | The current brand direction is navy, cyan/teal and white (`docs/specifications/visual-identity.md`). Thunderbird keeps its own theme, with OceanMail branding only in the extension. | adapt | Q20 |
| UI-03 | `USER-INTERFACE-DESIGN.md:24` | Desktop mail-client layout, not a radio-terminal UI. | both | Unchanged. Radio detail stays in the Station status views. | keep |  |
| UI-04 | `USER-INTERFACE-DESIGN.md:25` | Dense enough for serious Station use without exposing protocol machinery. | both | Unchanged. OCP, Mercury and band details stay out of mail views. | keep |  |
| UI-05 | `USER-INTERFACE-DESIGN.md:26` | Resizable panes and conventional desktop navigation. | Desktop | Thunderbird provides this. Station web is responsive and does not need resizable panes. | keep |  |
| UI-06 | `USER-INTERFACE-DESIGN.md:27` | Dark/night mode is required. | both | Thunderbird has dark themes. Station web needs a dark/night mode, which matters on a boat at night. | keep | Q20 |
| UI-07 | `USER-INTERFACE-DESIGN.md:28` | The full suite stays mouse/keyboard oriented, and touch use goes through OceanMail Lite. | both | "Lite" is now the Station web PWA on phones and tablets (ADR-017). Desktop stays mouse and keyboard. | adapt | Q10 |
| UI-08 | `USER-INTERFACE-DESIGN.md:32` | Primary navigation: Mail, Calendar, Contacts, Chat, Station. Settings is separate. | conflict | Desktop: Thunderbird already has Mail, Calendar and Contacts, and the extension adds the Station space. There is no Chat today. Station web has Available, Sent, status and webmail, but no Calendar, Contacts or Chat. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2, Q3, Q13 |
| UI-09 | `USER-INTERFACE-DESIGN.md:34` | Persistent, collapsible far-left navigation. Expanded shows icons and labels, collapsed shows icons. Focus, shortcuts, tooltips and accessible names are kept in both states, and the choice persists. | both | Desktop: Thunderbird's Spaces toolbar is the far-left panel, with OceanMail as a space. Station web needs its own nav that collapses on wide screens and becomes a bottom bar or drawer on phones. | adapt |  |
| UI-10 | `USER-INTERFACE-DESIGN.md:38` | Compact/watch layout and nav collapse are independent choices. | both | Applies wherever compact mode lives (UI-60). | keep | Q15 |
| UI-11 | `USER-INTERFACE-DESIGN.md:40` | Do not repeat mailbox-tree destinations as toolbar buttons. Context toolbars hold only actions valid for the selection. | both | Thunderbird mostly follows this already. Station web follows it in Available and Sent. | keep |  |
| UI-12 | `USER-INTERFACE-DESIGN.md:47` | Several OMail accounts on one Station appear in one application shell, not separate workspaces. | conflict | The Station is headless and mounted (ADR-010). Each person uses their own paired device (ADR-013), with account grants per device. A shared console showing every onboard account is no longer the model. | retire-candidate | Q9 |
| UI-13 | `USER-INTERFACE-DESIGN.md:49` | A locked account shows only identity, locked state and new-message count until unlocked. | conflict | Only meaningful on a shared console (UI-12). On a personal device, other people's accounts are not shown at all (ADR-013 account grants, ADR-015 "admin can never read"). | retire-candidate | Q9 |
| UI-14 | `USER-INTERFACE-DESIGN.md:51` | User-set inactivity auto-lock. Background sync continues, but reading or sending needs re-authentication. | both | Maps to device-side session expiry and the ADR-013 short-lived tokens. A device lock is the phone's or laptop's own. Background sync continues on the Station. | adapt | Q9 |
| UI-15 | `USER-INTERFACE-DESIGN.md:57` | Whether general Internet email belongs in the app is tabled. | both | Now resolved. The Server is the only public Internet mail boundary (ADR-006), Station webmail ships (ADR-017), and accounts live on the Server (ADR-015). Internet mail reaches OMail accounts through the Server. | retire-candidate | Q18 |
| UI-16 | `USER-INTERFACE-DESIGN.md:59` | Winlink interoperability and SailMail integration stay strategic. | both | There is no current ADR or task for either. ADR-012 references SailMail only as a radio-sharing case. | keep | Q18 |
| UI-17 | `USER-INTERFACE-DESIGN.md:63` | OceanMail Lite is a touch-first iOS/Android OMail/OChat client, not a reduced suite. | Station web | Replaced by the Station-served PWA (ADR-017). Native apps are not planned. | adapt | Q10 |
| UI-18 | `USER-INTERFACE-DESIGN.md:65` | Lite does no Station management, RF, routing, gateway or relay work. | Station web | Still true: a client is never a Station (ADR-003, ADR-010). Station web may show Station status, but it is not a Station. | keep |  |
| UI-19 | `USER-INTERFACE-DESIGN.md:69` | Lite can use the phone's own Internet directly, or a nearby Station as an authenticated local relay or proxy. | Station web | Through the Station: the PWA on the boat LAN (ADR-017). Directly: no hosted web client is decided yet. Any IMAP/SMTP app can reach the Server. | adapt | Q10 |
| UI-20 | `USER-INTERFACE-DESIGN.md:82` | Every OMail compose surface and every OChat window shows a non-dismissible notice that all OMail and OChat traffic is public radio. | conflict | Personal Band 2 OMail content and metadata are now encrypted Station to Server (ADR-009). The notice is false for ordinary OMail. Bands 0, 1 and 3 (Emergency, network coordination, public updates) stay public. The mockup archive marks this model superseded. **For now, compose says nothing** about public radio or encryption (owner, 2026-12-11 06:41Z). Whether it should say anything is a deferred owner question. | deferred | Q1 |
| UI-21 | `USER-INTERFACE-DESIGN.md:84` | No privacy language or lock imagery for OMail/OChat. | conflict | Encryption now protects personal OMail from other radio listeners, but not from the Server or the own Station (ADR-009: "not user-to-user E2EE"). Wording must not over-claim either way. **For now, compose says nothing** about public radio or encryption (owner, 2026-12-11 06:41Z). Whether it should say anything is a deferred owner question. | deferred | Q1 |
| UI-22 | `USER-INTERFACE-DESIGN.md:88` | Learn that mail is waiting without downloading whole messages over a constrained link. | both | This is the ADR-016 notice → approval → transit model and Band 2 Available metadata (ADR-009). OCP carries the notice and want between Stations (ADR-025). | keep |  |
| UI-23 | `USER-INTERFACE-DESIGN.md:92` | OMail bodies are text-only. | both | See TR-01. | keep |  |
| UI-24 | `USER-INTERFACE-DESIGN.md:93` | A system-wide automatic-delivery threshold lets cheap OMail flow automatically. | conflict | Replaced by the recipient's four auto-approve checkboxes, which are all off by default and include "message under the size limit" (ADR-016 §5). The grid-accounting spec says small size alone never authorizes automatic download. **Retired** (owner, 2026-12-11 06:41Z) in favour of the ADR-016 per-user auto-approve checkboxes. | retired | Q4 |
| UI-25 | `USER-INTERFACE-DESIGN.md:94` | Larger content is manifest-first and selectively retrieved on constrained links. | both | Generalised. All ordinary content is notice-first and needs approval (ADR-016, grid-accounting spec). | adapt | Q4 |
| UI-26 | `USER-INTERFACE-DESIGN.md:95` | Attachments have a system-wide maximum size. | both | Owner (2026-12-11 06:41Z): keep a separate hard maximum attachment size. Oversized attachments are refused at send. The value is admin-set and not chosen yet. | keep |  |
| UI-27 | `USER-INTERFACE-DESIGN.md:96` | When Internet is available, permitted OMail content is retrieved automatically. | both | Owner (2026-12-11 06:42Z): with Internet up, the Station fetches all permitted mail without asking. Approve-before-transit applies only over radio. Mail fetched over Internet does not count against the HF budget. | keep |  |
| UI-28 | `USER-INTERFACE-DESIGN.md:97` | The user orders the selected constrained-link downloads. | both | Owner (2026-12-11 06:42Z): the user's selection order is the RF transfer order inside the OCP want. | keep |  |
| UI-29 | `USER-INTERFACE-DESIGN.md:98` | Byte budget and approximate transfer time are first-class UI information. | both | Keep. Station link-capacity tiers (ADR-007) feed time estimates. | keep | Q7 |
| UI-30 | `USER-INTERFACE-DESIGN.md:99` | Degradable attachments such as images offer byte and quality options. | both | OCP items would need representations. Band 0 keeps images layered (ADR-008). Nothing for ordinary mail is specified. | keep | Q19 |
| UI-31 | `USER-INTERFACE-DESIGN.md:101` | A dedicated Available Mail view instead of pretending remote messages are in the Inbox. | both | Exists in the design: Available view in Station web (ADR-017) and the Desktop Station space. | keep |  |
| UI-32 | `USER-INTERFACE-DESIGN.md:103` | Available is metadata-only, supports multi-select and reprioritisation, and recalculates bytes, Grid cost, budget and credit live. It fails closed past the hard budget, and earned-credit use needs explicit per-batch approval. Only Emergency may bypass quota. | both | Metadata-only and approval match ADR-016. Budget and credit figures depend on Station metering (grid-accounting spec). Station web and Desktop must show the same numbers from the same Station API (ADR-017 §4). "Reprioritise" becomes ordering only (see Q6). Priority clauses retired (decided, Q6). "Reprioritise" means ordering only. | adapt | Q6, Q7 |
| UI-33 | `USER-INTERFACE-DESIGN.md:118` | OMail compose has a concise, transmission-aware "radiogram" character. | both | Desktop composes in Thunderbird, so the extension can only add cues (size estimate, notice). Station webmail compose is ours (ADR-017 option A), so it can follow this fully. | adapt | Q3 |
| UI-34 | `USER-INTERFACE-DESIGN.md:120` | The user does not pick the transport (PACTOR, VARA, ARDOP, IP, routing) when composing. | both | Unchanged. The Station chooses, with OCP over Mercury today (ADR-014, ADR-025). | keep |  |
| UI-35 | `USER-INTERFACE-DESIGN.md:122` | Use "Queue OMail" rather than a misleading "Send" when the action only queues locally. | both | Desktop: Thunderbird's Send button hands mail to the Station SMTP, and the evidence vocabulary keeps that distinct (left_postfix_queue ≠ sent). Station web compose can label it "Queue". | adapt | Q8 |
| UI-36 | `USER-INTERFACE-DESIGN.md:124` | Compose shows a live size estimate, Grid cost, remaining daily send budget and earned credits, labelled as an estimate. The auto-delivery threshold is not exposed. | both | The estimate stays. Thunderbird compose needs an extension panel. "Priority" no longer affects cost (Q6). The threshold no longer exists (Q4). Priority clauses retired (decided, Q6). "Reprioritise" means ordering only. | adapt | Q4, Q6, Q7 |
| UI-37 | `USER-INTERFACE-DESIGN.md:133` | Outbox is first-class, and local submission is not delivery. | both | The core evidence rule (ADR-005, delivery-evidence spec). Sent evidence views exist in Station web and Desktop. | keep |  |
| UI-38 | `USER-INTERFACE-DESIGN.md:135` | Exact stages: queued, transmitting, transmitted, representation committed, application accepted, application delivered, rejected. Cancellation, pause and budget block are separate. | both | Use the current evidence words instead: left_postfix_queue, sent, delivered and read are distinct (ADR-005), and notice delivered, approved, transferred and read are separate (ADR-016). The "BEMPIC application profile" stages are gone. | adapt | Q8 |
| UI-39 | `USER-INTERFACE-DESIGN.md:144` | Incoming and outgoing work use parallel lists: direction, priority, state, progress, bytes, ETA, next action. Pause, resume, cancel, retry, restart and reorder all work without drag-and-drop. | both | Keep the lists and controls. Drop "priority" as a user class (Q6). Priority clauses retired (decided, Q6). "Reprioritise" means ordering only. | adapt | Q6 |
| UI-40 | `USER-INTERFACE-DESIGN.md:148` | Scheduler order: Emergency, outgoing Priority, incoming Priority, outgoing Normal, incoming Normal, with aging and per-user fairness. | conflict | Superseded by four bands: 0 Emergency, 1 coordination, 2 ordinary mail, 3 background (ADR-008). Sender-selectable Priority was removed (ADR-004 note 2), and fairness lives in Band 2. **Retired**: sender Priority was removed (ADR-004 note 2, ADR-008; confirmed 2026-12-11). | retired | Q6 |
| UI-41 | `USER-INTERFACE-DESIGN.md:152` | Active transfer direction uses arrows plus OUTGOING, INCOMING or RECEIVING text, not colour only. | both | Unchanged. | keep |  |
| UI-42 | `USER-INTERFACE-DESIGN.md:155` | A budget-blocked row offers Resume or Cancel, not Pause. A no-progress opportunity persists and explains that no remote transfer occurred. | both | Keep, with Station metering as the source. | keep | Q7 |
| UI-43 | `USER-INTERFACE-DESIGN.md:159` | A direct receipt satisfies local delivery, and a later gateway advert of the same message does not cause a duplicate download. | both | Matches stable logical identity (ADR-005) and boat-to-boat delivery (ADR-016). OCP "have" and "want" dedupe. | keep |  |
| UI-44 | `USER-INTERFACE-DESIGN.md:163` | OChat is live and ephemeral: direct and group chat, no store-and-forward. | conflict | OChat is a Grid/Control service (ADR-004). No current client or Station contract exists, and CURRENT_STATE lists "later real OChat/Station contracts". Which client shows Chat is undecided. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| UI-45 | `USER-INTERFACE-DESIGN.md:165` | If a direct-chat recipient is unreachable, offer "Send OMail Instead" and never silently queue. | conflict | Keep the rule, pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| UI-46 | `USER-INTERFACE-DESIGN.md:167` | Group discovery is location-informed. @mentions are plain text with local notification. Chronological, no threads. | conflict | Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| UI-47 | `USER-INTERFACE-DESIGN.md:169` | Emoji are ordinary text, with no stickers, GIFs or reaction payloads. | conflict | Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| UI-48 | `USER-INTERFACE-DESIGN.md:173` | Minimize keeps chatter flowing into the local buffer. Close stops showing and logging. Block/mute suppresses locally without claiming the RF transmission was prevented. | conflict | Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| UI-49 | `USER-INTERFACE-DESIGN.md:179` | Recently Seen stations and users, with freshness and Add Contact. | conflict | Presence and discovery are Band 1 public coordination (ADR-009). Desktop Contacts is Thunderbird's address book, and Station web has no Contacts. | keep | Q3, Q17 |
| UI-50 | `USER-INTERFACE-DESIGN.md:181` | Unknown-sender OMail presentation and filtering is user-configurable. | both | Overlaps the ADR-016 auto-approve rules: an unknown sender is not in the address book or the auto-approve group. | adapt | Q4 |
| UI-51 | `USER-INTERFACE-DESIGN.md:185` | Calendar invites to OMail users and to email addresses where interoperable, with per-invitee Pending until a compact accept or decline. | Desktop | Thunderbird Calendar sends iTIP over the mail path. "Compact" responses need checking against OMail size. Station web has no calendar. | adapt | Q3 |
| UI-52 | `USER-INTERFACE-DESIGN.md:191` | Durable data shows Local, Pending, Syncing, Synced, Stale, Conflict and Failed state, never by colour only. | both | The ADR-015 working copy (Server home, Station copy, device copies) needs these states. Thunderbird shows little of this natively, so the extension or the Station web must add it. | adapt | Q3 |
| UI-53 | `USER-INTERFACE-DESIGN.md:197` | Never imply remote state from a successful local action. | both | The core of ADR-005 and the evidence vocabulary. Unchanged. | keep |  |
| UI-54 | `USER-INTERFACE-DESIGN.md:201` | Normal work stays usable offline. Connectivity decides when data moves, not whether the app works. | both | Desktop: Thunderbird offline folders. Station web: a service worker (ADR-017), though it needs the boat LAN to reach the Station. | keep |  |
| UI-55 | `USER-INTERFACE-DESIGN.md:207` | Background send, receive, sync and updates never steal focus. | both | Unchanged. | keep |  |
| UI-56 | `USER-INTERFACE-DESIGN.md:209` | The status bar changes visibly as links come up, and a progress bar appears for real work. | both | Desktop: an extension status element. Station web: a header or status strip. | adapt | Q13 |
| UI-57 | `USER-INTERFACE-DESIGN.md:211` | Only Emergency and emergency-weather notices may interrupt. | both | Band 0 Emergency (ADR-008). Station web push without Internet is an open ADR-017 question. | keep | Q21 |
| UI-58 | `USER-INTERFACE-DESIGN.md:213` | Internet arrival is visible but quiet, and own-Station work runs before relay caching. | both | Own work before relay work matches Band 2 local/relay fairness (ADR-008) and QS-10. | keep |  |
| UI-59 | `USER-INTERFACE-DESIGN.md:217` | Notification categories are configurable, and Grid-status notifications are on by default. | both | Keep. | keep |  |
| UI-60 | `USER-INTERFACE-DESIGN.md:221` | Compact/watch mode for display aboard while underway: Grid freshness, Available and outbox, OChat, radio state. | conflict | The natural home is Station web on a mounted tablet or phone. Desktop could offer a compact Station space. | keep | Q15 |
| UI-61 | `USER-INTERFACE-DESIGN.md:225` | The Station app is the home of communications management. Candidate sections: Overview, Connections, Radio, Network/Grid, Gateways, Queue, Traffic, Diagnostics, Identity. | conflict | ADR-017 puts "Station link/radio status" in Station web. The Desktop extension has a Station space (December mockups). Which sections go where is undecided, and so are admin-only sections. | adapt | Q13 |
| UI-62 | `USER-INTERFACE-DESIGN.md:227` | The Station overview answers practical operator questions before protocol details. | both | Unchanged. | keep |  |
| UI-63 | `USER-INTERFACE-DESIGN.md:229` | Show applied and available regional registry versions with history, including VOIDED reversals. Demo increments, rollback rules. | conflict | Registry slices are Band 1 and 3 updates. The VOIDED and demo-increment rules describe the prototype's simulation. | retire-candidate | Q14 |
| UI-64 | `USER-INTERFACE-DESIGN.md:236` | Gateway choice is changeable only on an Internet-connected Station, and offline must not fake connectivity. | Station web | Gateway mode exists (ADR-025), and Station admin settings are the home. The "prototype" clause retires. | adapt | Q13 |
| UI-65 | `USER-INTERFACE-DESIGN.md:239` | The user-facing network term is "Grid", never "mesh". | both | Unchanged, and the current ADRs use Grid. | keep |  |
| UI-66 | `USER-INTERFACE-DESIGN.md:244` | A persistent status bar across all areas: Internet, Radio, Grid last contact, queued count. | both | Desktop: an extension status element in all Thunderbird tabs. Station web: a persistent header. | adapt | Q13 |
| UI-67 | `USER-INTERFACE-DESIGN.md:252` | Show Grid freshness (last contact), not "Grid Connected". | both | Unchanged. This is the truthful-evidence principle. | keep |  |
| UI-68 | `USER-INTERFACE-DESIGN.md:254` | The status bar is focusable and opens a Dashboard: connectivity, budgets, transfers, trusted-time confidence, location state, registry versions, warnings. | both | Keep. Location (Q16) and registry versions (Q14) depend on those answers. | adapt | Q13, Q14, Q16 |
| UI-69 | `USER-INTERFACE-DESIGN.md:261` | Contact-card location is off by default and needs explicit per-request approval, with age and expiry. A simulated location in the prototype. | conflict | No current ADR covers personal location sharing. Station position is private (ADR-012 patent guardrail: no required location in windows). | keep | Q16 |
| UI-70 | `USER-INTERFACE-DESIGN.md:274` | Hybrid philosophy: a familiar client, distinct OMail, live OChat, persistent status, and radio detail in Station. | both | The current split realises this: Thunderbird for familiarity, the extension and Station web for OMail and status. | keep |  |

### TR: `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md`

| ID | Source | Requirement | Target | Adaptation to OCP and the Station/Desktop split | Status | Q |
|---|---|---|---|---|---|---|
| TR-01 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:16` | No HTML bodies, plain text optimised, rich formatting never inflates traffic. | conflict | Desktop is Thunderbird, which composes HTML by default. Station webmail is ours. Whether the Station converts to plain text before sealing, or Desktop forces plain-text compose, is undecided. | keep | Q11 |
| TR-02 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:19` | Attachments are separate transfer objects under their own policy. | both | Matches the ADR-016 notice (attachment sizes listed separately) and the attachment auto-approve rule. | keep |  |
| TR-03 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:25` | A system-wide automatic-delivery threshold, not user-adjustable. | conflict | See UI-24. **Retired** (owner, 2026-12-11 06:41Z) in favour of the ADR-016 per-user auto-approve checkboxes. | retired | Q4 |
| TR-04 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:26` | A system-wide absolute attachment limit. | both | Owner (2026-12-11 06:41Z): keep a separate hard maximum attachment size. Oversized attachments are refused at send. The value is admin-set and not chosen yet. | keep |  |
| TR-05 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:28` | Exact byte values come from measurement. | both | The same stance as ADR-016 §5 ("tuning, set later from measurement"). | keep |  |
| TR-06 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:34` | With Internet available, retrieve all permitted OMail content automatically. | both | Owner (2026-12-11 06:42Z): with Internet up, the Station fetches all permitted mail without asking. Approve-before-transit applies only over radio. Mail fetched over Internet does not count against the HF budget. | keep |  |
| TR-07 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:38` | User auto-download settings are for conventional email, not OMail rules. | both | Superseded by the per-user auto-approve checkboxes for OMail (ADR-016). | adapt | Q4 |
| TR-08 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:42` | A compact manifest on constrained links: identity, sender, subject, body size, attachment presence, type, representations, freshness. | both | The ADR-016 notice lists sender, size, attachment sizes and fingerprint. It does not include the **subject** or the attachment type. The notice is sealed, so it is confidential. | adapt | Q22 |
| TR-09 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:57` | Small OMail transfers automatically without approval. | conflict | See UI-24. **Retired** (owner, 2026-12-11 06:41Z) in favour of the ADR-016 per-user auto-approve checkboxes. | retired | Q4 |
| TR-10 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:67` | User selection order is the transfer order, and drag-and-drop reordering comes later. | both | Owner (2026-12-11 06:42Z): the user's selection order is the RF transfer order inside the OCP want. | keep |  |
| TR-11 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:73` | Available is both a manifest and a bandwidth planner: sizes, aggregate cost, time, order, auto versus selected, defer without blocking. | both | "Auto versus selected" becomes "auto-approved by rule versus approved by hand". | adapt | Q4 |
| TR-12 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:110` | Owner-approved planner: metadata rows only, multi-select, reprioritise, live recalculation, separate bytes and Grid cost, budget and credit figures, explicit credit approval per batch, fail-closed. | both | See UI-32. Priority clauses retired (decided, Q6). "Reprioritise" means ordering only. | adapt | Q6, Q7 |
| TR-13 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:123` | Priority does not apply its sender premium to receive accounting, and only Emergency bypasses quota. | both | The Priority premium is gone (Q6). The Emergency exception stays (ADR-008 Band 0). Priority clauses retired (decided, Q6). "Reprioritise" means ordering only. | adapt | Q6 |
| TR-14 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:130` | A later selection never inherits an earlier batch's credit approval. | both | Keep. | keep | Q7 |
| TR-15 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:132` | A portable planner engine, not widget code, owns the reservation and rejects representation changes that would exceed capacity. | both | This becomes a Station API responsibility, since both clients use the same Station API (ADR-017 §4). It is not client code. | adapt | Q7 |
| TR-16 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:143` | A visible byte budget: selected bytes, remaining budget, time, per-item size and time. | both | Keep. | keep | Q7 |
| TR-17 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:153` | Prefer time estimates next to raw bytes. | both | Keep. | keep |  |
| TR-18 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:156` | Pre-transfer values are estimates. Never call a selection charged, downloaded, accepted or delivered. | both | The ADR-005 evidence rule. | keep |  |
| TR-19 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:164` | Persisted, distinct transfer stages. A transmitted timestamp never stands in for a receipt, and the prototype stepper stops at transmitted. | both | See UI-38. The stepper clause retires. | adapt | Q8 |
| TR-20 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:171` | Time estimates prefer observed throughput over nominal modem rates, presented as approximate. | both | The Station measures this (ADR-007 tiers, S0 measurements). | keep |  |
| TR-21 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:179` | Small text is not held back by a large deferred attachment. | both | Fits the separate auto-approve rules for message and attachments (ADR-016 §5). Is a text-only transfer of an item possible in OCP? | keep | Q19 |
| TR-22 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:195` | On Internet, allowed attachments are retrieved automatically. | both | Owner (2026-12-11 06:42Z): with Internet up, the Station fetches all permitted mail without asking. Approve-before-transit applies only over radio. Mail fetched over Internet does not count against the HF budget. | keep |  |
| TR-23 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:199` | Degradable attachments (images first) offer size choices. | both | See UI-30. | keep | Q19 |
| TR-24 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:212` | Prefer progressive transfer, where earlier bytes count toward higher quality. | both | See UI-30. The codec evaluation criteria (licensing, robustness) still apply. | keep | Q19 |
| TR-25 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:248` | Choose an image quality target, seeing bytes and time before committing. | both | See UI-30. | keep | Q19 |
| TR-26 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:267` | Do not download again a message already received directly. No global notice for direct receipt, and read state is local. | both | See UI-43. Read state: ADR-016 lists "read" as a separate evidence step, so the question is whether read is local only or reported. | adapt | Q8 |
| TR-27 | `OMAIL-TRANSFER-AND-RETRIEVAL-UX.md:285` | OMail takes priority over OChat on the channel. | both | ADR-004: OMail may preempt OChat. | keep |  |

### ACC: `STATION-USERS-ACCOUNTS-AND-PRIORITY.md`

| ID | Source | Requirement | Target | Adaptation to OCP and the Station/Desktop split | Status | Q |
|---|---|---|---|---|---|---|
| ACC-01 | `STATION-USERS-ACCOUNTS-AND-PRIORITY.md:8` | One physical Station can carry several OMail accounts. | both | Unchanged: crew accounts with their home on the Server and a working copy on the Station (ADR-015). | keep |  |
| ACC-02 | `STATION-USERS-ACCOUNTS-AND-PRIORITY.md:12` | Users may see that another onboard account has new mail without reading it. | conflict | See UI-12 and UI-13. | retire-candidate | Q9 |
| ACC-03 | `STATION-USERS-ACCOUNTS-AND-PRIORITY.md:14` | The Station or vessel may have its own OMail identity for rotating crews. | both | Not covered in the current ADRs. ADR-011 addresses Stations. Whether a vessel mailbox exists is open. | keep | Q12 |
| ACC-04 | `STATION-USERS-ACCOUNTS-AND-PRIORITY.md:30` | Account states: Active, Locked, Removed. | both | Becomes device pairing and account grants (ADR-013), plus crew join, leave and purge (ADR-015). | adapt | Q9 |
| ACC-05 | `STATION-USERS-ACCOUNTS-AND-PRIORITY.md:41` | Locked accounts get lower transfer priority than active crew. | conflict | ADR-008 Band 2 uses account fairness, with no active/locked tiers. **Retired**: sender Priority was removed (ADR-004 note 2, ADR-008; confirmed 2026-12-11). | retired | Q6 |
| ACC-06 | `STATION-USERS-ACCOUNTS-AND-PRIORITY.md:48` | Removing an account from a Station does not delete the global identity. | both | The same as ADR-015 §1 and §4 (the account belongs to the person, and the Station holds a working copy). | keep |  |
| ACC-07 | `STATION-USERS-ACCOUNTS-AND-PRIORITY.md:51` | The Station admin may remove a locked account but never gains read access. | both | The same as ADR-015 §6 ("the admin can never read"). | keep |  |
| ACC-08 | `STATION-USERS-ACCOUNTS-AND-PRIORITY.md:57` | Auto-lock options: Never, short intervals, custom. | both | See UI-14. | adapt | Q9 |
| ACC-09 | `STATION-USERS-ACCOUNTS-AND-PRIORITY.md:69` | The Station administrator and the vessel identity are separate, with no shared credentials. | both | Keep. ADR-013 permissions separate the admin role. | keep | Q12 |
| ACC-10 | `STATION-USERS-ACCOUNTS-AND-PRIORITY.md:76` | Local priority: Emergency, vessel account, active crew, locked crew, shared relay. | conflict | Superseded by ADR-008 bands and Band 2 local/relay fairness. Emergency first and relay last survive. **Retired**: sender Priority was removed (ADR-004 note 2, ADR-008; confirmed 2026-12-11). | retired | Q6 |
| ACC-11 | `STATION-USERS-ACCOUNTS-AND-PRIORITY.md:87` | A paired Lite device never gains access to another user's locked data. | Station web | The same as ADR-013 account grants. | keep |  |
| ACC-12 | `STATION-USERS-ACCOUNTS-AND-PRIORITY.md:91` | Internet email is tabled, but Winlink and SailMail stay planned. | both | See UI-15 and UI-16. | adapt | Q18 |

### QS: `OMAIL-QUOTAS-EMERGENCY-AND-SYNC-PRIORITY.md`

| ID | Source | Requirement | Target | Adaptation to OCP and the Station/Desktop split | Status | Q |
|---|---|---|---|---|---|---|
| QS-01 | `OMAIL-QUOTAS-EMERGENCY-AND-SYNC-PRIORITY.md:8` | Separate daily send and receive Grid allowances. Internet-only traffic is free. | both | Matches the grid-accounting spec (sender pays send, receiver pays receive). | keep | Q7 |
| QS-02 | `OMAIL-QUOTAS-EMERGENCY-AND-SYNC-PRIORITY.md:10` | OChat does not use OMail quota. | both | Keep, pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| QS-03 | `OMAIL-QUOTAS-EMERGENCY-AND-SYNC-PRIORITY.md:14` | Unused allowance does not roll over. | both | A service-policy value (grid-accounting: architecture versus mutable policy). Show it, do not hard-code it. | keep |  |
| QS-04 | `OMAIL-QUOTAS-EMERGENCY-AND-SYNC-PRIORITY.md:18` | The Station keeps a working ledger to enforce limits offline. The Server is authoritative for credits, and provisional deductions are reconciled. | both | Matches the grid-accounting spec ("Station management of end-user budgets while disconnected"). The UI must label provisional versus final. | keep | Q7 |
| QS-05 | `OMAIL-QUOTAS-EMERGENCY-AND-SYNC-PRIORITY.md:28` | Eager-relay contribution earns credits, with a daily ceiling of about 2–3× and user approval to spend. | both | The grid-accounting spec still has eager-relay contribution credit. The multiple is policy. | keep | Q7 |
| QS-06 | `OMAIL-QUOTAS-EMERGENCY-AND-SYNC-PRIORITY.md:40` | Emergency OMail is always allowed and outside quota, with no prior Server approval, under AUP/TOS. | both | Band 0 preempts and overrides budgets (ADR-008). The Emergency compose UI is not designed yet. | keep |  |
| QS-07 | `OMAIL-QUOTAS-EMERGENCY-AND-SYNC-PRIORITY.md:48` | Priority OMail costs more and is scheduled first. | conflict | Removed (ADR-004 note 2, ADR-008). "Important" is metadata only. **Retired**: sender Priority was removed (ADR-004 note 2, ADR-008; confirmed 2026-12-11). | retired | Q6 |
| QS-08 | `OMAIL-QUOTAS-EMERGENCY-AND-SYNC-PRIORITY.md:54` | Receive quota is charged only for a complete usable object, and sender quota is provisional on transmission. | both | Matches grid-accounting "End-user accounting relationship". | keep |  |
| QS-09 | `OMAIL-QUOTAS-EMERGENCY-AND-SYNC-PRIORITY.md:60` | Retransmission overhead is not charged to users. | both | Keep. | keep |  |
| QS-10 | `OMAIL-QUOTAS-EMERGENCY-AND-SYNC-PRIORITY.md:68` | Own-Station work before shared relay work, in an 8-step order. | both | Matches Band 2 local/relay fairness and Band 3 background (ADR-008). Mostly a Station behaviour. The UI only shows it. | adapt |  |

### OC: `OCHAT-DESIGN.md`

| ID | Source | Requirement | Target | Adaptation to OCP and the Station/Desktop split | Status | Q |
|---|---|---|---|---|---|---|
| OC-01 | `OCHAT-DESIGN.md:12` | OMail is durable and OChat is live, and the UI keeps the two distinct. | conflict | Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| OC-02 | `OCHAT-DESIGN.md:20` | OChat has no privacy guarantee, with a persistent public notice in every conversation window. | conflict | ADR-009 encrypts Band 2 personal mail. It does not place OChat. If OChat stays public, the notice stays for Chat only. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. Notice wording is also deferred (Q1 answer). | deferred | Q1, Q2 |
| OC-03 | `OCHAT-DESIGN.md:26` | "Direct" means addressed, not confidential. No lock icons. | conflict | Pending Q1 and Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. Notice wording is also deferred (Q1 answer). | deferred | Q1, Q2 |
| OC-04 | `OCHAT-DESIGN.md:32` | Groups have no gatekeeping. Registered status gives no moderation rights. | conflict | Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| OC-05 | `OCHAT-DESIGN.md:38` | Direct chat is live-only. If unreachable, offer Send OMail Instead. | conflict | See UI-45. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| OC-06 | `OCHAT-DESIGN.md:44` | No forwarding, missed-message sync or gateway mailbox. | conflict | Consistent with ADR-004. Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| OC-07 | `OCHAT-DESIGN.md:52` | Local history kept 10 minutes by default, user-configurable, display-only. | conflict | Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| OC-08 | `OCHAT-DESIGN.md:60` | User groups expire after inactivity (16 h example). | conflict | A protocol value, pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| OC-09 | `OCHAT-DESIGN.md:72` | Registered regional groups with an inner and an outer radius. | conflict | See GR rows. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| OC-10 | `OCHAT-DESIGN.md:80` | User groups may have a geographic scope and active advertising. | conflict | Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| OC-11 | `OCHAT-DESIGN.md:90` | Station best-known position filters discovery (GNSS, NMEA, manual). | conflict | The position stays private and local (GR-08). The ADR-012 guardrail says no required location in windows. Discovery filtering is local, so it is compatible. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2, Q16 |
| OC-12 | `OCHAT-DESIGN.md:102` | Discovery class visibility toggles are presentation only. | conflict | Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| OC-13 | `OCHAT-DESIGN.md:112` | Pinned groups override filters but never fetch history. | conflict | Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| OC-14 | `OCHAT-DESIGN.md:116` | A Join or Create flow with autocomplete and join-over-duplicate. | conflict | Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| OC-15 | `OCHAT-DESIGN.md:130` | Presence is Online or Invisible, and Invisible is not private. | conflict | Presence is Band 1 public (ADR-009). Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| OC-16 | `OCHAT-DESIGN.md:138` | Chat sidebar sections: Direct, Pinned, Regional, Nearby, Available Now. | conflict | Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| OC-17 | `OCHAT-DESIGN.md:144` | Gateways report group statistics, not contents. | conflict | A Server and gateway behaviour. See GR-12. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| OC-18 | `OCHAT-DESIGN.md:152` | OChat never takes capacity needed by OMail. Strict size and rate limits, no attachments, works on one radio. | both | ADR-004 and ADR-007 (OChat is shed below Tier 4). A single-radio design (ADR-012). **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| OC-19 | `OCHAT-DESIGN.md:168` | The user-facing rule: reachable now means OChat, later means OMail. | conflict | Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |

### GR: `OCHAT-GROUP-REGISTRY-AND-DISCOVERY.md`

| ID | Source | Requirement | Target | Adaptation to OCP and the Station/Desktop split | Status | Q |
|---|---|---|---|---|---|---|
| GR-01 | `OCHAT-GROUP-REGISTRY-AND-DISCOVERY.md:16` | A global Server registry, with Stations holding only relevant slices. | both | Slices travel as Band 1 and 3 updates (ADR-009 bands). The UI only shows the results. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| GR-02 | `OCHAT-GROUP-REGISTRY-AND-DISCOVERY.md:26` | Registered and user-created groups are visibly distinct, not by colour alone. | conflict | Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| GR-03 | `OCHAT-GROUP-REGISTRY-AND-DISCOVERY.md:35` | Registry record fields: ID, name, aliases, geometry, two radii, revision, state, replacement. | both | A data contract. Not UI. Keep for the Station and Server. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| GR-04 | `OCHAT-GROUP-REGISTRY-AND-DISCOVERY.md:50` | Inside the inner radius a group is Regional, inside the outer radius it is Nearby. | conflict | Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| GR-05 | `OCHAT-GROUP-REGISTRY-AND-DISCOVERY.md:80` | Location-to-group lookup from a gateway, relay or peer. | both | The request would reveal position over public Band 1. That needs a privacy decision. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2, Q16 |
| GR-06 | `OCHAT-GROUP-REGISTRY-AND-DISCOVERY.md:102` | Immutable IDs distinct from display names. | both | Matches TEXT rule X-03. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| GR-07 | `OCHAT-GROUP-REGISTRY-AND-DISCOVERY.md:141` | Registered names resolve to the registered group. | conflict | Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| GR-08 | `OCHAT-GROUP-REGISTRY-AND-DISCOVERY.md:98` | Local position use is never broadcast. | both | Keep. Compatible with ADR-012. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. The rule that local position is never broadcast still holds for Station position generally (LOC-01). | deferred | Q2, Q16 |
| GR-09 | `OCHAT-GROUP-REGISTRY-AND-DISCOVERY.md:160` | Geographic rules stop far-away local groups appearing just because HF reaches them. | conflict | Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| GR-10 | `OCHAT-GROUP-REGISTRY-AND-DISCOVERY.md:174` | There is no owner delete. Groups expire. | conflict | Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| GR-11 | `OCHAT-GROUP-REGISTRY-AND-DISCOVERY.md:178` | Registered groups persist without activity, and their messages still expire. | conflict | Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| GR-12 | `OCHAT-GROUP-REGISTRY-AND-DISCOVERY.md:188` | Gateways report statistics only, with no content archive and a data-minimisation policy first. | both | A Server and gateway behaviour. Compatible with the ADR-009 minimisation stance. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| GR-13 | `OCHAT-GROUP-REGISTRY-AND-DISCOVERY.md:223` | Promotion keeps the group ID. Retirement is explicit, with a replacement. | both | A Server admin workflow. Not Station UI. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| GR-14 | `OCHAT-GROUP-REGISTRY-AND-DISCOVERY.md:239` | Admin-reviewed promotion and retirement first, automation later. | both | A Server admin UI. Out of Station scope. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |

### LT: `OCEANMAIL-LITE-AND-CLIENT-CONNECTIVITY.md`

| ID | Source | Requirement | Target | Adaptation to OCP and the Station/Desktop split | Status | Q |
|---|---|---|---|---|---|---|
| LT-01 | `OCEANMAIL-LITE-AND-CLIENT-CONNECTIVITY.md:10` | Lite is a client, not an RF station, router, gateway, relay or management suite. | Station web | See UI-17 and UI-18. | adapt | Q10 |
| LT-02 | `OCEANMAIL-LITE-AND-CLIENT-CONNECTIVITY.md:22` | All clients may sync directly with OceanMail services over any Internet. | both | Accounts live on the Server (ADR-015). Direct client to Server is allowed and encrypted (ADR-009 connection table). A Server web client is not decided (ADR-027 has a web server). | adapt | Q10 |
| LT-03 | `OCEANMAIL-LITE-AND-CLIENT-CONNECTIVITY.md:30` | Lite uses a nearby Station over Wi-Fi, LAN, Bluetooth, USB and future links. | Station web | Station web runs over the boat LAN with TLS (ADR-017, ADR-013). Bluetooth and USB are not in scope. | adapt | Q10 |
| LT-04 | `OCEANMAIL-LITE-AND-CLIENT-CONNECTIVITY.md:49` | "Relay" here does not make Lite a network relay. | Station web | Keep the wording rule. | keep |  |
| LT-05 | `OCEANMAIL-LITE-AND-CLIENT-CONNECTIVITY.md:57` | Account sync through a Station: the device asks, the Station shows the request, and approval needs the account password on the Station. | Station web | Replaced by ADR-013 enrolment: a one-time pairing code, a device key and a separate account grant. The admin alone cannot grant account access. | adapt | Q9 |
| LT-06 | `OCEANMAIL-LITE-AND-CLIENT-CONNECTIVITY.md:65` | The approval UI names both the device and the account. | both | Keep for ADR-013 pairing and grant screens. | keep |  |
| LT-07 | `OCEANMAIL-LITE-AND-CLIENT-CONNECTIVITY.md:71` | Remote enrolment without a Station needs the password plus a second factor, not only SMS. | both | Server account auth (ADR-015, ADR-019). The Server work includes TOTP. | keep |  |
| LT-08 | `OCEANMAIL-LITE-AND-CLIENT-CONNECTIVITY.md:79` | Vessel accounts on Lite need explicit Station-authorised delegation (open). | both | Pending Q12. | keep | Q12 |
| LT-09 | `OCEANMAIL-LITE-AND-CLIENT-CONNECTIVITY.md:89` | Automatic path choice between direct Internet and the Station, with the current path made understandable. | both | Open in the source and still open. | keep | Q10 |
| LT-10 | `OCEANMAIL-LITE-AND-CLIENT-CONNECTIVITY.md:95` | Offline use for local data and drafts. Offline storage is not forwarding state. | Station web | The PWA service worker (ADR-017). | keep |  |

### LOC: `CONSENSUAL-LOCATION-SHARING.md`

| ID | Source | Requirement | Target | Adaptation to OCP and the Station/Desktop split | Status | Q |
|---|---|---|---|---|---|---|
| LOC-01 | `CONSENSUAL-LOCATION-SHARING.md:9` | Personal location sharing is separate from Station position, registry lookup, regulatory profile and Emergency position. | both | Keep the boundary. | keep | Q16 |
| LOC-02 | `CONSENSUAL-LOCATION-SHARING.md:13` | The prototype touches no GPS and stores no coordinates. | both | A prototype-only clause, so it retires. A real feature needs the decisions listed in LOC-05. | retire-candidate | Q16 |
| LOC-03 | `CONSENSUAL-LOCATION-SHARING.md:25` | Seven distinct states: UNAVAILABLE, APPROVAL REQUIRED, LOCATION AVAILABLE, DENIED, REVOKED, EXPIRED, GPS UNAVAILABLE. | both | Keep if the feature stays. | keep | Q16 |
| LOC-04 | `CONSENSUAL-LOCATION-SHARING.md:41` | Age and expiry, with stale location removed. Icon plus text, not colour only. | both | Keep if the feature stays. | keep | Q16 |
| LOC-05 | `CONSENSUAL-LOCATION-SHARING.md:51` | Minimise precision, retention and audience. A real version needs decisions on source, precision, audience, transport, revocation and retention. | both | Keep. These are prerequisites. | keep | Q16 |
| LOC-06 | `CONSENSUAL-LOCATION-SHARING.md:59` | Prohibited implications: no implied GPS, receipt, sharing, consent or connectivity. | both | Keep. Same principle as UI-53. | keep | Q16 |

### X: `TEXT-LANGUAGE-AND-PRESENTATION.md`

| ID | Source | Requirement | Target | Adaptation to OCP and the Station/Desktop split | Status | Q |
|---|---|---|---|---|---|---|
| X-01 | `TEXT-LANGUAGE-AND-PRESENTATION.md:12` | Unicode end to end, UTF-8, no transliteration. | both | Keep. Thunderbird and the web are Unicode-native. | keep |  |
| X-02 | `TEXT-LANGUAGE-AND-PRESENTATION.md:15` | Text email normalised to NFC at object construction. IDs and binary data are not normalised. | both | Tied to the retired BEMPIC profile. The current `omail-object.md` and OCP items must restate the boundary. | adapt | Q22 |
| X-03 | `TEXT-LANGUAGE-AND-PRESENTATION.md:16` | Visible names are never protocol identities. | both | Keep (ADR-011, ADR-024 name lock). | keep |  |
| X-04 | `TEXT-LANGUAGE-AND-PRESENTATION.md:17` | Limits and accounting use encoded bytes, not characters. | both | Keep. The size estimates in UI-36 follow this. | keep |  |
| X-05 | `TEXT-LANGUAGE-AND-PRESENTATION.md:21` | Localisable UI with right-to-left support. | both | Thunderbird has localisation. The Station web strings need i18n from the start. | keep |  |
| X-06 | `TEXT-LANGUAGE-AND-PRESENTATION.md:23` | Registered groups may have localised aliases. Local translation keeps the original authoritative. | conflict | Pending Q2. **Deferred** with OChat (owner, 2026-12-11 06:39Z): not built, not retired. Revisit after OCP carries mail. | deferred | Q2 |
| X-07 | `TEXT-LANGUAGE-AND-PRESENTATION.md:29` | No transmitted fonts or styling. Presentation stays local. | conflict | Conflicts with Thunderbird HTML compose (TR-01). | keep | Q11 |
| X-08 | `TEXT-LANGUAGE-AND-PRESENTATION.md:43` | Unicode-aware search with normalisation and case folding. | both | Keep for Station web search. Thunderbird already does this. | keep |  |
| X-09 | `TEXT-LANGUAGE-AND-PRESENTATION.md:47` | Test real multilingual corpora through the real encoding path. | both | The "BEMPIC path" becomes OCP item compression (station #111 "compress mail items"). Measurement stays. | adapt |  |

### A11Y: `ACCESSIBILITY-DESIGN.md`

| ID | Source | Requirement | Target | Adaptation to OCP and the Station/Desktop split | Status | Q |
|---|---|---|---|---|---|---|
| A11Y-01 | `ACCESSIBILITY-DESIGN.md:10` | A baseline accessibility level on by default, with more in an Accessibility settings area. | both | Keep for Station web. Thunderbird has its own settings, and the extension views must meet the baseline. | keep |  |
| A11Y-02 | `ACCESSIBILITY-DESIGN.md:16` | Default baseline: accessible names, no colour-only state, scalable text, contrast, focus, screen-reader structure, visual and audible equivalents, touch targets. | both | Keep. | keep |  |
| A11Y-03 | `ACCESSIBILITY-DESIGN.md:25` | Navigation operable expanded and collapsed, with names, tooltips, focus and keys, independent of compact mode. | both | See UI-09. | keep |  |
| A11Y-04 | `ACCESSIBILITY-DESIGN.md:35` | Optional settings: colour-vision profiles, high contrast, scaling, dyslexia font, spacing, reduced motion, verbosity, hotkeys, drag-and-drop alternatives, notification options, touch controls. | both | Keep for Station web. Desktop inherits much from Thunderbird and the OS. | keep |  |
| A11Y-05 | `ACCESSIBILITY-DESIGN.md:53` | Per-profile colour palettes, and critical states never colour-only. | both | Keep. | keep |  |
| A11Y-06 | `ACCESSIBILITY-DESIGN.md:59` | A blind user can run the core workflows: read and compose, queues, Chat, Grid status, emergency notices, lock/unlock. | both | Keep. Lock and unlock become pairing and grant flows (Q9). | keep |  |
| A11Y-07 | `ACCESSIBILITY-DESIGN.md:70` | Status lights and progress bars expose text and numbers. | both | Keep. | keep |  |
| A11Y-08 | `ACCESSIBILITY-DESIGN.md:72` | The status bar is a focusable control, with direction and location state given as text. | both | See UI-68. | keep |  |
| A11Y-09 | `ACCESSIBILITY-DESIGN.md:79` | Accessibility is a product requirement beyond maritime use. | both | Keep. | keep |  |

### AUD: `UI-DESIGN-DECISION-AUDIT-2026-08-31.md`

| ID | Source | Requirement | Target | Adaptation to OCP and the Station/Desktop split | Status | Q |
|---|---|---|---|---|---|---|
| AUD-01 | `UI-DESIGN-DECISION-AUDIT-2026-08-31.md:29` | No unified mailbox: OMail looks and behaves distinctly from Internet email. | conflict | Thunderbird shows OMail as an ordinary IMAP account, and Internet mail reaches the same account through the Server (ADR-006). The "distinct" cue now lives in the extension (Available, Sent evidence). | adapt | Q18 |
| AUD-02 | `UI-DESIGN-DECISION-AUDIT-2026-08-31.md:64` | Emergency is never presented as a replacement for official distress systems. | both | Keep. Needs copy on every Emergency surface. | keep |  |
| AUD-03 | `UI-DESIGN-DECISION-AUDIT-2026-08-31.md:61` | Emergency abuse is handled after transmission (AUP/TOS, suspension). | both | A Server policy, not Station UI. Keep. | keep |  |
| AUD-04 | `UI-DESIGN-DECISION-AUDIT-2026-08-31.md:47` | Resumable transfers keep successful portions. | both | OCP partial and resume state (Band 2, ADR-009) and Mercury ARQ. | keep |  |
| AUD-05 | `UI-DESIGN-DECISION-AUDIT-2026-08-31.md:216` | The Windows prototype is a simulation, with no real sync, RF, GPS or delivery implied. | both | Prototype-only, so it retires. The current product is Station plus Thunderbird. | retire-candidate |  |
| AUD-06 | `UI-DESIGN-DECISION-AUDIT-2026-08-31.md:220` | Open points: Internet email, thresholds, allowances, OChat constants, group lifetime, promotion thresholds, image codec, position source, Lite pairing, path choice, auto-lock default, addressing syntax. | both | Status per point: Internet email resolved (ADR-006, ADR-017). Thresholds become ADR-016 network values. Lite pairing is resolved (ADR-013). Addressing has ADR-011. The rest stay open. | adapt | Q4, Q10, Q18 |

## Open questions

Each question lists the rows that depend on it. Answers go back into the rows, and the questions stay numbered so the references remain valid.

**Q1. Public-radio notice.** The 2026-09 design puts a non-dismissible "all OMail/OChat is public radio" notice on every compose and chat surface. ADR-009 now encrypts personal Band 2 mail from Station to Server, so the notice is false for ordinary OMail. Retire it for OMail? If OChat stays public, keep it for Chat only? What wording replaces it, without over-claiming end-to-end privacy? **Answered (owner, 2026-12-11 06:41Z):** for now the compose screen says nothing about public radio or encryption. Whether it should say anything is deferred to a later owner discussion. Rows: UI-20, UI-21, OC-02, OC-03.

**Q2. OChat scope and home.** No current client or Station contract covers OChat. Is OChat still in the product? If so, which client hosts Chat (Station web, the Desktop extension, or both), which band carries it, and is it public? This decides 39 rows (UI-44 to UI-48, OC-*, GR-*, X-06). **Answered (owner, 2026-12-11 06:39Z):** defer OChat to a later phase. Its rows are marked deferred (not built, not retired), to be revisited after OCP carries mail. That covers the 39 rows plus GR-06 and GR-08, which are also group-registry rows, so 41 in all. Rows: UI-08, UI-44, UI-45, UI-46, UI-47, UI-48, QS-02, OC-01, OC-02, OC-03, OC-04, OC-05, OC-06, OC-07, OC-08, OC-09, OC-10, OC-11, OC-12, OC-13, OC-14, OC-15, OC-16, OC-17, OC-18, OC-19, GR-01, GR-02, GR-03, GR-04, GR-05, GR-06, GR-07, GR-08, GR-09, GR-10, GR-11, GR-12, GR-13, GR-14, X-06.

**Q3. Calendar, Contacts and sync state.** Desktop has Thunderbird Calendar and Contacts. Station web has neither. Is Station web meant to gain them, or is that Desktop-only? Where is the Local, Pending, Syncing, Synced, Stale, Conflict and Failed state shown for the ADR-015 working copy? Does Station webmail compose follow the "radiogram" style in full? Rows: UI-08, UI-33, UI-49, UI-51, UI-52.

**Q4. Automatic-delivery threshold.** The system auto-delivery threshold (UI-24, TR-03, TR-09) conflicts with ADR-016 auto-approve (four per-user checkboxes, off by default) and with the grid-accounting rule that size alone never authorises download. Confirm the threshold is retired and replaced by the "message under the size limit" checkbox. Is a separate absolute attachment maximum still wanted? **Answered (owner, 2026-12-11 06:41Z):** the system threshold is retired in favour of the per-user auto-approve checkboxes. A separate hard maximum attachment size stays: oversized attachments are refused at send, and the value is admin-set but not chosen yet. Rows: UI-24, UI-25, UI-36, UI-50, TR-03, TR-07, TR-09, TR-11, AUD-06.

**Q5. Internet retrieval and transfer order.** When a Station has Internet, does it still retrieve all permitted OMail automatically, or does Available approval apply on Internet too? Is the user's selection order still the transfer order inside the OCP want? **Answered (owner, 2026-12-11 06:42Z):** yes. With Internet up, the Station fetches all permitted mail without asking, and approve-before-transit applies only over radio. Mail fetched over Internet does not count against the HF budget. The user's selection order is the RF transfer order inside the OCP want. Rows: none yet.

**Q6. Priority OMail.** Sender-selectable Priority was removed (ADR-004 note 2, ADR-008), and "Important" is metadata only. Confirm that every Priority control, premium and scheduler tier in the 2026-09 design is retired, and that "reprioritise" in Available means ordering only. **Decided** (ADR-004 note 2, ADR-008; confirmed 2026-12-11): sender Priority is removed. Every Priority control, premium and tier is retired, and "reprioritise" in Available means ordering only. Rows: UI-32, UI-36, UI-39, UI-40, TR-12, TR-13, ACC-05, ACC-10, QS-07.

**Q7. Budgets and credits.** Budget, credit, Grid-cost and approval figures need one Station source (ADR-017 §4). Which Station API provides them, and are they shown in both Station web and Desktop? Is earned-credit approval per batch still the rule? Rows: UI-29, UI-32, UI-36, UI-42, TR-12, TR-14, TR-15, TR-16, QS-01, QS-04, QS-05.

**Q8. Evidence vocabulary.** Replace the 2026-09 stages (transmitted, representation committed, application accepted, application delivered) with the current evidence words (left_postfix_queue ≠ sent ≠ delivered ≠ read; notice delivered, approved, transferred, read). Is "read" local-only or reported back to the sender? Rows: UI-35, UI-38, TR-19, TR-26.

**Q9. Shared console and lock model.** The 2026-09 design assumes one shared Station console that shows every onboard account, with locked accounts visible at a minimal level. Under ADR-010 (headless mounted Station) and ADR-013 (device pairing and account grants), is the shared console retired? Is there any operator or admin screen on Station web that lists accounts? Rows: UI-12, UI-13, UI-14, ACC-02, ACC-04, ACC-08, LT-05.

**Q10. OceanMail Lite.** Is native Lite (iOS/Android) retired in favour of the Station PWA (ADR-017)? Away from the boat, what does a phone use: any IMAP app against the Server, or a hosted web client? How does a client choose between direct Internet and the Station? Rows: UI-07, UI-17, UI-19, LT-01, LT-02, LT-03, LT-09, AUD-06.

**Q11. Plain text versus Thunderbird HTML.** OMail bodies are text-only and send no styling (TR-01, X-07). Thunderbird composes HTML by default. Should Desktop force plain-text compose for OMail accounts, should the Station convert to text before sealing, or is HTML now allowed? Rows: TR-01, X-07.

**Q12. Vessel/station mailbox.** Does a Station or vessel have its own OMail mailbox for rotating crews (ACC-03)? If so, who can read it, and can it be used from a phone (LT-08)? Rows: ACC-03, ACC-09, LT-08.

**Q13. Station sections: web versus Desktop.** The 2026-09 Station app lists Overview, Connections, Radio, Grid, Gateways, Queue, Traffic, Diagnostics and Identity. Which go in Station web, which in the Desktop Station space, and which are admin-only? Where does the persistent status bar and Dashboard live in each? Rows: UI-08, UI-56, UI-61, UI-64, UI-66, UI-68.

**Q14. Registry version display.** Should the Dashboard show applied and available registry versions with VOIDED history (UI-63)? Those rules described the prototype's simulation. Rows: UI-63, UI-68.

**Q15. Compact/watch mode.** Where does compact/watch mode live: Station web on a mounted tablet, a Desktop view, or both? Rows: UI-10, UI-60.

**Q16. Consensual location sharing.** No current decision covers personal location sharing. Is it still in scope? If so, it needs decisions on source, precision, audience, transport, revocation and retention (LOC-05). Group lookup by position (GR-05) would expose position on a public band. Rows: UI-68, UI-69, OC-11, GR-05, GR-08, LOC-01, LOC-02, LOC-03, LOC-04, LOC-05, LOC-06.

**Q17. Recently Seen.** Where does the Recently Seen list (stations and users heard on the Grid) appear, given that Contacts is Thunderbird's address book and Station web has no Contacts? Rows: UI-49.

**Q18. Internet email, Winlink, SailMail.** The "tabled" Internet-email question looks resolved by ADR-006, ADR-015 and ADR-017 (the Server is the mail boundary, and webmail ships). Confirm. Are Winlink interoperability and SailMail integration still planned, and is "no unified mailbox" still a goal when Thunderbird shows one account? Rows: UI-15, UI-16, ACC-12, AUD-01, AUD-06.

**Q19. Progressive attachments in OCP.** Can OCP items carry several representations (an image preview, then refinements) and deliver text before attachments? Nothing for ordinary mail specifies this. Band 0 keeps images layered. Rows: UI-30, TR-21, TR-23, TR-24, TR-25.

**Q20. Visual identity and dark mode.** The 2026-09 design says light blue. The current visual identity says navy, cyan/teal and white. Which applies to Station web? Station web needs a dark/night mode. Rows: UI-02, UI-06.

**Q21. Emergency alerts on Station web.** Emergency notices may interrupt the user. How does Station web alert a phone on the boat LAN without Internet push (an open question in ADR-017)? Rows: UI-57.

**Q22. Notice fields and text normalisation.** The ADR-016 notice lists sender, size, attachment sizes and fingerprint. The 2026-09 manifest also has subject and attachment type. Should the sealed notice carry them? The NFC normalisation boundary was defined for the retired BEMPIC profile: where is it defined now? Rows: TR-08, X-02.

**Q23. Uncited source documents.** Six September documents that the sources link to were not in the source set: the scheduler/Grid budget, trusted time/regulatory updates, Emergency OMail, Priority/relay scheduling, eager-relay incentives, and potential features. Should they be traced too? Emergency OMail compose and trusted-time display are likely Station UI requirements. Rows: none yet.


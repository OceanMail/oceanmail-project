# ADR-032 — Grid routing: next hop, Wharf hints, copy limit and channel scanning

Status: PROPOSED. The owner asked for this write-up on 2026-12-29. Points marked *(owner)* are his words or rulings; everything else is a proposal until he accepts it.
Date: 2026-12-29
Authority: owner discussion of 2026-12-28 and 2026-12-29 on decentralized networks and the Grid.
Builds on: [ADR-004](ADR-004-station-store-transport-grid-control.md) (GRID / CONTROL chooses, STORE / TRANSPORT carries out), [ADR-008](ADR-008-four-band-scheduling-and-channel-use.md) (bands), [ADR-012](ADR-012-station-radio-profiles-and-shared-radio-use.md) (radio profiles, windows, multi-hop), [ADR-025](ADR-025-ocp-scope-rf-only-and-encrypted-gateway-server-leg.md) (Internet leg), [ADR-029](ADR-029-internet-station-and-wharf-translator.md) (Wharf, directory), [ADR-031](ADR-031-unattended-relaying-and-the-relay-lock.md) (relay lock), [OMail object specification](../specifications/omail-object.md) D2 and D3.
Amends, if accepted: ADR-012 sections 4 and 5 (adds scanning beside the timetable).
Answers: pre-RF gate [GRID-2 and decision D3](../quality/pre-rf-acceptance-gate.md) (no accepted routing design exists).

## Context

Peers are configured by hand today. A Station has no rule for finding others or choosing whom to give mail to.

We compared Freenet, Hyphanet, Scuttlebutt, Briar, Reticulum/LXMF, delay-tolerant routing and Winlink Hybrid. Networks that let any peer reach any other, such as Freenet's ring, do not fit HF, where propagation decides who the neighbours are. The useful ideas come from the networks built for hosts that come and go.

Airtime is the limit. In simulation, one 2 KiB item took 148 to 173 s in a session at 0 dB ([report](https://github.com/OceanMail/oceanmail-station/blob/main/lab/s0-sim/grid/ONE2MANY.md)).

Analogy: a captain does not copy everyone's charts. They ask the boat alongside, "Can you get this to port?"

## Decisions

### Where HF is used

1. **HF is coast to ocean and ocean to ocean only** *(owner)*. Every coast Station is a gateway. Gateways relay to each other over the Internet, never over HF.

### Mail toward the Wharf

2. **Any gateway will do.** Mail from a Station is headed to the Wharf (OMail D2), so the sender needs a way to some gateway, not to the recipient.
3. **Each hop decides for itself.** A Station picks its own next hop and does not plan the rest of the route.
4. **What a Station says about itself is short:** the gateway it can reach, the number of hops, how fresh that is, its willingness, and the gateway's sequence number. It never sends its list of neighbours.
5. **Loop rule.** Hand an item only to a Station closer to a gateway than you are. Accept a longer route only if it carries a newer sequence number from that gateway, so that old news cannot circle back as a new route. An item whose fingerprint a Station already holds is not taken twice.
6. **Contact table.** Each Station keeps, for itself, who it heard, when, on which channel, how well, whether a session worked, and what that Station said about gateways. Entries fade with age. Of two equally near next hops, the one with the better and more recent record wins.

### Mail toward a boat

7. **Home gateways.** Each boat has a list of 1 to 3 gateways it usually reaches, kept up to date from its contacts. The Wharf tries the one that heard the boat most recently, then the others.
8. **Beyond the gateway's own range,** a gateway or relay uses the neighbour through which that boat's mail last arrived, or a Wharf hint (decision 10).

This changes nothing in D2: boat-to-boat exchange is direct contact only, and there is no mail without the Wharf through v1.0.

### Wharf hints

9. **Stations report contact changes to the Wharf** *(owner's idea)*. A report says who was heard, when, and whether a session worked. It carries no channel and no signal quality. Only changes are sent. With Internet they cost no airtime; without it they ride along with mail. Relays pass reports on without reading or using them. The Wharf keeps the map.
10. **The Wharf sends a hint only to the Station that needs it** *(owner's idea)*. The hint goes to the Station making the choice. If A gives mail to B, and B could use gateway F, the hint goes to B. It is one line: "Try F, a gateway, which heard you 2 hours ago."
11. **A hint is advice.** It is signed, it expires, it travels in a session that is already open, and what a Station has recently heard itself always outranks it. Without the Wharf, routing carries on without hints.

### Copies

12. **Ordinary mail has few active copies:** the origin gives an item to at most 2 relays (tunable, never more than 3). A relay passes its copy to one next hop at a time and never adds copies by choice. The stored copy it keeps is passive for 12 hours after the hand-off. If no Wharf confirmation has come by then, it becomes active again and the relay looks for a new route, every 12 hours for three days, as D3 requires. D3 is not changed. The limit is therefore on the routes the origin starts, not on every copy alive: after a retry a route can briefly have more than one. A Station that already holds the item refuses it, and the simulator test must measure what retries cost.
13. **Only Wharf confirmation ends a copy early**, as D3 says; otherwise it expires after three days. The signed list of confirmed items (object spec OPEN-11) lets a relay learn this from a neighbour. Emergency keeps its own rules (ADR-030).

### Keeping control traffic small

14. **A cap on control airtime** *(owner agreed to a cap)*. Presence and route messages use at most 10% of a channel (tunable). They carry no position. A Station counts the Stations it hears and stretches its interval to match: interval = Stations × message time ÷ cap. At 3.7 s per message, 10 Stations send about every 6 minutes and 40 about every 25.
15. **Sessions first.** Status travels inside sessions already open. Unaddressed announcements are used only where the law allows them: the [legality record](../research/one-to-many-transmission-legality-2026-12.md) rates them unclear or not allowed in the US today, depending on the Station.
16. **Versions, not full copies.** The Wharf alone writes the directory, so one version number is enough to ask for changes. Status has many writers, so each Station numbers its own.
17. **Groups** *(owner agreed to splitting)*. About 20 Stations per calling channel, by gateway area. Each group has its own window channel: the ADR-012 schedule gives all groups the same times, and the group picks the channel from the catalog, so two groups in range of each other stay apart. This amends ADR-012 section 5, where one channel served every Station. Gateways join the groups over the Internet. The [simulator report](https://github.com/OceanMail/oceanmail-station/blob/main/lab/s0-sim/grid/REPORT.md) met its discovery and answer limits at 5 to 20 Stations with active queries, and failed them at 40, partly from a model. Airtime was measured only at 40, where presence every 1500 s used 9.9% plus 4 to 5% per join. Three Stations hidden from each other narrowly missed the delivery limit at any size.

### Listening and channel choice

18. **Channels come from the signed legal catalog**, never from a spectrum sweep *(owner)*. A caller starts with the channel that last worked with that Station at that time of day, then tries the next.
19. **An idle radio scans the data channels** *(owner's idea)*. It stops when it hears a signal and listens. It learns call signs from calls, `CQFRAME`s and broadcasts and, with Mercury's monitor on, the two call signs and the timing of a session between others, never its contents. In simulation the monitor used about 3.4 times the CPU; its cost on a CM5 is unmeasured.
20. **Scanning and the timetable work together:**

   | Radio | What it does |
   | --- | --- |
   | Dedicated, one receiver (R3) | Scans whenever idle, and attends the network windows |
   | Several receivers | Listens to its channels at once |
   | Shared with the crew (R1) | Attends the windows. Scans between them only if the owner allows it, because the main receiver then hears no voice |

   ADR-012's rules for a shared radio still apply: crew override wins, the quiet calendar is kept, and the radio returns to the crew's channel. During a window every Station is on its own group's window channel.
21. **Slow or fast scan is not chosen yet.** A simulator test decides it (see Evidence needed).

## Patent check

The owner wants no patented methods *(owner)*. Against the [register](../research/patent-risk-and-design-around-register.md). This is an engineering screen, not legal clearance.

| Rule | How this design stays clear |
| --- | --- |
| PR-2 pairwise custody | One chosen next hop at a time; no coordinated retransmission |
| PR-3 no exchanged topology tables | Stations send only reachability and never merge tables. **The Wharf's map is a listed review trigger** ("topology databases"): the claims must be checked before decisions 9 to 11 are built |
| PR-4 simple channel choice | Fixed catalog and own history; no exchange of channel-quality measurements with counter-offers, no occupancy map, no position in a request. Contact reports to the Wharf carry no channel or quality |
| PR-5 no synchronized network | Windows stay rendezvous times only |
| PR-12 scan-dwell messages | Scanning only listens; nothing special is sent for a scanning Station except a repeated ordinary call |

## Evidence needed

Simulator only, before any of this is called working:

- Next hop, loops, a lost gateway, a stale route, one-way links, and split and rejoin.
- Two copies against one and three: delivery share and airtime.
- Slow scan against fast scan, at good and weak signal. An unanswered call cost about 65 s in one simulator test and 215 s in another, so finding the right channel quickly matters.

## Open questions

1. How a relay ties returning mail to a boat (decision 8). The signer key ID is visible on the object (D4 (2)); whether that is enough is unchecked.
2. Who may read a contact report, and how long the Wharf keeps it. It shows where boats are. ADR-029 keeps contact logs for one year and positions for 90 days.
3. Whether the [ADR-031](ADR-031-unattended-relaying-and-the-relay-lock.md) relay lock also holds presence messages. It covers relaying, a Station's own mail and answering calls. Proposed: it does, and a locked Station does not offer itself as a next hop, because it would not answer. Scanning only listens, so the lock does not affect it.
4. How a boat changes group on passage, and how it learns the new group's channel.
5. **Scale.** The owner's goal is tens of thousands of boats worldwide *(owner, 2027-01-01)*. Nothing here is tested beyond 40 Stations on one channel. HF carries across oceans, so groups far apart can still interfere, and the number of legal channels limits how many groups can exist. Needed: a capacity model (boats without Internet, messages per day, channels, gateways per ocean area), and a rule that a Station gets only the directory entries it needs by radio, not every change worldwide.

## Consequences

- GRID / CONTROL gains a contact table, a next-hop rule and a scan controller. OCP keeps no routing (ADR-014) and its wire format does not change for this; the control messages need their own format. They ride as ordinary items that OCP moves like any other, with no new OCP frame or tag.
- The Wharf gains a contact map and a hint message. Neither is needed for the first version of routing: decisions 2 to 6 stand alone and come first.
- This ADR does not authorize on-air operation.

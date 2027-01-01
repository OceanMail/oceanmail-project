# ADR-030 — OceanMail Emergency: a separate app, and what 1.0 must carry

Status: ACCEPTED (owner decisions, 2026-12-23). Items under "Open items" are not decided. The owner accepted the points marked *(agreed, may change)* on 2026-12-23 and expects some of them to change later.
Date: 2026-12-23
Authority: owner decisions in the 2026-12-22 and 2026-12-23 Emergency discussions.
Builds on: [ADR-004](ADR-004-station-store-transport-grid-control.md) (relay and gateway modes), [ADR-008](ADR-008-four-band-scheduling-and-channel-use.md) (Band 0), [ADR-009](ADR-009-personal-traffic-and-encryption.md) (Band 0 is public), [ADR-013](ADR-013-station-lan-api-authentication.md) (pairing), [ADR-025](ADR-025-ocp-scope-rf-only-and-encrypted-gateway-server-leg.md) (OCP scope).
Amends: [ADR-012](ADR-012-station-radio-profiles-and-shared-radio-use.md) section 4 rule 3 (quiet calendar).
Related: `oceanmail-desktop` `docs/design/emergency-behavior.md`, which describes Emergency as part of the mail client and must be revised to match.

## Context

Emergency was designed as a kind of message sent from the mail client. That tied it to a person's mail account, and it needed per-person approval, lockouts and misuse limits. An emergency belongs to the boat, and the mail program is the wrong place to look for it.

Analogy: the fire alarm is a red box on the wall, not a feature of the telephone.

## Decisions

### The app

1. **Emergency leaves the mail clients.** OceanMail Desktop, webmail and the phone clients handle OMail and email only. They have no Emergency compose, button or view.
2. **OceanMail Emergency is a separate app or web link.** It is meant for a tablet at the helm, a Signal K device or a chartplotter page. Its icon is a red version of the OceanMail logo. Station management and monitoring is another separate app.
3. **The Station admin chooses the devices.** A device gets Emergency through its own pairing, or through a checkbox on an existing pairing, which also adds the icon. Phones do not get it by default, but the admin can add one.
4. **The checkbox replaces per-person approval and lockout.** Clearing it removes Emergency from that device. There is no exception that lets other devices send "person overboard". The checkbox screen warns the admin that everyone else aboard must be able to reach an enabled device.
5. **An emergency contact is required.** Emergency cannot be turned on for a boat until it has at least one.

### Sending

6. **Emergency messages are not mail.** They are never delivered to anyone as ordinary mail.
7. **Position.** The Station attaches the boat's position to every Emergency message when it has one. Nobody can turn this off. A missing position never blocks a message.
8. **Person overboard.** The person's position is fixed when the button is pressed. Updates carry it and the boat's current position until canceled.
9. **Unofficial.** OceanMail Emergency is not an official distress system. The sender sees a false-distress law warning. A sent message has a false alarm button, and the sender is told to notify the Coast Guard.
10. **Misuse applies to the boat.** A boat on the misuse list can still send, but less often and from templates only, charged to the Station's budget. An empty budget never stops an Emergency message. Only OceanMail takes a boat off the list, using a code entered at the Station, so it works offline.

### On the air

11. **Not encrypted.** Emergency messages travel in Band 0 in the clear, as ADR-009 already sets.
12. **Addressed to the Wharf, useful to everyone who hears it.** An Emergency message is directed to the Wharf. Any Station that overhears it decides for itself whether to forward it, as in normal Grid participation, and whether to show a notice at its helm. This works as a pseudo-broadcast.
13. **Forwarding is automatic.** It does not depend on anyone pressing a button. It stops when the Grid determines that the emergency has been handled. *(agreed, may change)* Only a person confirming contact with the authorities counts as handled. Evidence that a message was passed on does not. *Amended 2026-12-29 by [ADR-031](ADR-031-unattended-relaying-and-the-relay-lock.md): while the relay lock is on, an Unattended Station asks for a tap before it forwards by radio.*
14. **No forwarding storms.** Stations coordinate so that many one-hop recipients do not transmit at once. *(agreed, may change)* Each waits a short random time, shorter for Stations with Internet or the best reach. A relay that hears another forward holds its own copy. It tries itself if no receipt follows, and cancels only on a receipt (owner, 2026-12-23, from the simulator evidence below). The boat in distress gets one combined count of receipts.
15. **Emergency overrides everything except voice use of the radio.** It may use the radio during quiet-calendar times without asking anyone, for sending and forwarding. The voice-busy check still applies. Details are to be worked out.

### Receiving

16. **Audible and visual alarm at the helm,** when it is appropriate for the kind of emergency and the distance. *(agreed, may change)* The Station compares its estimated arrival time with a limit for that kind. If nobody responds, the limit widens. Straight-line distance ignores land, so arrival times are shown as estimates. The alarm appears on the Station itself, on a helm tablet, or on an NMEA device the Station is connected to. OceanMail Desktop shows no notice of it (owner, 2026-12-24).

    Starting values (owner, 2026-12-29, Q91), all tunable:

    | Kind | The alarm sounds when the estimated arrival time is within |
    | --- | --- |
    | Medical, fire, flooding, collision, person overboard, abandoning vessel | 6 hours, doubling every 30 minutes while nobody responds, up to 24 hours. It also sounds when the arrival time is unknown. |
    | Grounding, disabled, security | 2 hours |
    | Severe weather, other | Never. A silent notice is shown. |

17. **Responses (2.0).** The helm offers "I am responding to your location" and a way to silence the alarm. *(agreed, may change)* Responding sends position, speed and arrival time and can be withdrawn. A third button, "I have contacted the Coast Guard", records a call by VHF, DSC or phone, because the Coast Guard does not take distress reports by email.
18. **Ashore, the Wharf phones and texts the boat's emergency contacts** as soon as the message arrives, with a recorded message telling them to call the Coast Guard. They also get follow-up notices, such as a false alarm or confirmed contact.

## What ships when

| Part | 1.0 | 2.0 |
| --- | --- | --- |
| Emergency message format and OCP handling | Yes | Yes |
| Forwarding, duplicate suppression, storm prevention | Yes | Yes |
| Delivery to the Wharf | Yes | Yes |
| Audible and visual notice at the helm, by kind and distance | Yes | Yes |
| Sending an emergency | Lab-only test sender | OceanMail Emergency app |
| Response buttons | No | Yes |
| Phone calls and texts to emergency contacts | No | Yes |

**Why 1.0 carries the hard part:** when 2.0 boats start sending emergencies, 1.0 Stations must take part. A 1.0 Station can only do so if the format and forwarding rules are already in it. So 1.0 must *(agreed, may change)*:

- include a versioned Emergency format, and forward kinds and fields it does not know unchanged;
- understand the follow-up messages: position update, person overboard update, responding, authorities contacted, false alarm and cancel;
- show a general notice for a kind it does not know; and
- pass tests with a lab-only sender, since no user can send one.

## Current state

- The Station scheduler already hands Emergency work priority over all other bands (`src/classify.rs`, `src/lease.rs`).
- There is no Emergency message format, sender, forwarding rule or helm notice.
- OCP 0.1 and 0.2 treat an unknown message type as an error ([ocp-draft.md](../specifications/ocp-draft.md) section 2), so a new type added in 2.0 would be refused by a 1.0 Station.
- The Desktop Emergency view is a local draft that sends nothing. It is to be removed, along with the code that lets an Emergency notice interrupt in Desktop.

## Simulator evidence

**Simulator only, not on-air evidence.** Mercury v1.9.27 (`2433fa0d`, the Station pin), Station S0 simulator, 2026-12-23.

- **One to many:** one unaddressed transmission reached all three other Stations, at a good signal (15 dB) and a weak one (0 dB). This held for a call-sign announcement (`CQFRAME`, about 3 s), a short text broadcast (about 4 s) and a longer text on the most robust mode (about 13 s). One run at each level.
- **Addressed sessions:** a third Station using Mercury's `MONITOR` command saw who called whom and never saw the content. Mercury's `docs/TNC.md` states this limit.
- **Choosing a relay:** five Stations: a sender, a destination, two relays that reach both, and one relay that wrongly believes it can reach the destination and goes first.

| Rule for the other relays | Delivered |
| --- | --- |
| Cancel on hearing another relay forward; all relays hear each other | 0 of 3 |
| Same rule; the good relay used cannot hear the wrong one | 3 of 3 |
| Hold, retry without a receipt, cancel only on a receipt | 24 of 24 |

The last row covers relays that do and do not hear each other, at good and weak signal, six runs each. An earlier version without retries lost a message when both good relays transmitted at once.

## Open items

- **Overhearing works for broadcasts, not for addressed sessions.** See [Simulator evidence](#simulator-evidence). Decision 12 therefore needs the Emergency message sent as a one-to-many Mercury frame that names the Wharf as its destination. Whether that one-to-many transmission is allowed on the chosen frequencies is not confirmed.
- **One band per Station.** The Station mail path runs every session in one configured band today, so Band 0 sessions need the deferred per-item band work.
- **Listening.** A Station on another channel, or not listening, hears nothing. See `oceanmail-station` issue #20.
- **Forged emergencies.** Messages are readable by anyone, but should still be signed by the sending Station *(agreed, may change)*. What a receiver does with one from an unknown key is decided in [ADR-031](ADR-031-unattended-relaying-and-the-relay-lock.md) decision 8.
- How the alarm reaches an NMEA device (NMEA 0183 or 2000, and which alert messages), and whether that is in 1.0.
- Forwarding wait times, repeat rates and how far each kind travels. (Alarm limits by kind: decided 2026-12-29, decision 16.)
- How a boat gets on the misuse list, and its minimum time between messages.
- Details of the voice rule in decision 15, and how a crew stops the radio during an emergency.
- Whether chartplotter makers require a partner agreement.

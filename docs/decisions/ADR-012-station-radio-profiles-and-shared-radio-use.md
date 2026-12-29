# ADR-012 — Station radio profiles and shared-radio use

Status: ACCEPTED (owner decision 2026-12-06). Items under "Open items" remain open; numeric values remain tuning; nothing here authorizes physical-radio Phase 5 or selects hardware.
Date: 2026-12-04 (accepted 2026-12-06)
Authority: owner decisions in the 2026-12-04 to 2026-12-06 Station hardware discussion.
Builds on: [ADR-004](ADR-004-station-store-transport-grid-control.md) (relay/gateway modes), [ADR-008](ADR-008-four-band-scheduling-and-channel-use.md) (rendezvous, single-radio channel behavior), [ADR-010](ADR-010-station-deployment-model.md) (deployment model), [`station-deployment-power-networking.md`](../specifications/station-deployment-power-networking.md) (hardware profiles).

## Context

Most boats have one marine HF/SSB radio. It is the crew's voice-net, weather and distress radio first. OceanMail needs the same radio for data, and relays need to hear the Grid often enough to build a useful picture of it. Some owners will add a receive-only second receiver or a second full transceiver. Shore gateways will usually have a radio dedicated to OceanMail, and may run on x86 or a standalone host rather than the ARM Station.

Analogy: the boat's SSB is the family car. OceanMail may borrow it for errands, but only when nobody is using it, it puts the seat back afterwards, and it never takes the keys.

## Decision

### 1. The Station computer is always on

The Station computer stays powered and serving local Clients at all times (consistent with ADR-010). Station performance and power draw are balanced per platform rather than solved by switching the computer off. Where the radio profile allows, Mercury listens continuously.

### 2. Radio profiles

A Station declares one radio profile. The profile is hardware fact, separate from the relay/gateway willingness settings in ADR-004, which keep their meaning unchanged (no new relay or gateway modes are introduced here).

| Profile | Hardware | What it can do |
| --- | --- | --- |
| **R1 Shared SSB** | The boat's one marine SSB | Hears and speaks only during borrowed windows (section 4). |
| **R2 Shared SSB + secondary receiver** | R1 plus a receive-only receiver (for example a USB HF SDR) | Hears the data channels continuously; borrows the SSB only to transmit. |
| **R3 Dedicated transceiver** | A transceiver used only by OceanMail (second radio on a boat, or a shore gateway's radio) | Hears and speaks without borrowing. |
| **R4 Split transmit/receive** | A dedicated transmitter and a separate dedicated receiver, optionally at different sites linked by IP (owner addition 2026-12-06) | Keeps listening while it transmits, so it can monitor other channels during its own sessions; the receive site can sit away from the transmitter and local noise. |

Default relay mode by profile, subject to ADR-004 and owner override:

- R1 and R2 default to **Reluctant**. The owner may choose **Eager** on R1/R2 (owner direction 2026-12-04: R1 must be able to be an Eager relay). An Eager R1/R2 Station commits to attending every network rendezvous window (section 5) and advertises that; its missed windows (crew override, radio off) are reflected in the freshness/reliability of its advertisement so the Grid can route around it.
- R3 and R4 may default to **Eager**; shore gateways normally run R3 or R4 with their chosen gateway mode.

R4 rules:

- An R4 installation is **one Station** with one identity, one queue and one evidence record. Its transmit and receive ends are parts of that Station, not two Stations.
- The ARQ timing budget includes the IP link. Mercury acknowledgements must arrive within its turnaround limits, so the latency and jitter between sites need measurement before a split installation is supported. Mercury's RTP audio mode (`-x rtp`, built for hermes-radio-daemon) is a candidate transport for audio between the two ends; it is multicast and designed for a local network, so use over a wide-area link is unverified.
- If the IP link between sites drops, the Station falls back to whatever single end still works (receive-only, or R3-style operation if one site holds both functions). It must not advertise R4 capability while the link is down.
- Receive and transmit ends need the same clock (section 5) and the same channel catalog.

### 3. Hosts

The host is independent of the radio profile:

- **Mounted ARM64 Station** (ADR-010 primary): always on.
- **x86-64 gateway** (existing permanent-gateway profile): always on.
- **Laptop Station** (owner direction 2026-12-04): a boat with no mounted Station plugs a laptop into its SSB and launches the app; the Station runs only while the app runs. Expected to be common. It is a boat's only Station, never a second one beside a mounted Station (ADR-010 "no companion Station" stands). Whether the Station ships bundled inside the Desktop app or as a separate application is open; either way Client and Station stay logically separate (ADR-003).
- A shore gateway on a dedicated laptop or x86 box at a club or marina is the gateway case, not a companion Station.
- **Boat and shore gateway are the same product** (owner direction 2026-12-06). Any Station with a working internet link (Starlink, marina Wi-Fi, Ethernet) may switch into gateway mode, using the existing Full/Minimal/Off gateway policy. It advertises gateway service only while the link is up, and the advertisement expires when the link drops. Use of a metered or satellite link needs the owner's permission (relay resource controls).

A laptop Station is usually R1, and is intermittent: the Grid treats it as present only while it is running. It may choose Eager, but its advertisement must expire when it shuts down.

This amends ADR-010 in two places, pending owner confirmation: the standalone host "must stay on" expectation does not hold for the laptop Station, and the laptop Station's place in the build sequence (ADR-010 defers standalone until the usable product works) needs an owner decision. Most laptops run Windows or macOS, where today's Linux-only mail path depends on the transport decision (ADR-010 "Platform reality").

### 4. Borrowing a shared radio (R1, R2)

The Station may borrow the shared SSB only under these rules. Each must be enforced in software and tested.

1. **Voice-busy check.** Before a window, check for recent activity on the crew's channel (receive-audio energy and the radio's busy/DCD indication where the control protocol provides it). Recent activity postpones the window.
2. **Crew override wins.** Record the frequency/mode the Station found. If it has changed since the Station last saw it, the crew is using the radio: skip the window. If it changes during a window, abort safely, release, and do not retune until the next window.
3. **Quiet calendar.** Owner-entered net and weather-broadcast times are never borrowed. *Amended 2026-12-23 by [ADR-030](ADR-030-oceanmail-emergency-separate-app.md) decision 15: Emergency traffic may use them, but not while the radio is in voice use.*
4. **Listen before transmit** on the data channel (Mercury busy detection), per ADR-008.
5. **Restore** the recorded frequency and mode at the end of every window, including after aborts and errors.
6. **No radio power control.** The Station never powers the radio on or off. If the radio is off or not answering, the window is deferred and the UI says why.

Distress watch: the IC-M802 instruction manual states that its "independent built-in DSC receiver circuit ... scans all distress/safety frequencies", so retuning the main receiver for a window does not stop distress/urgency/safety DSC watch. Routine and ship-to-ship DSC calls use the main receiver and can be missed during a window. Behaviour during transmit, and whether the IC-M803's "Scanning Receiver" is likewise independent, are unverified bench items.

### 5. Network rendezvous windows

Window times are **not** chosen per boat. The Grid must be able to carry traffic over as many pairwise hops as it takes to reach the right Station (owner decision 2026-12-04, below), and each hop needs both Stations listening at the same time. If each boat picked its own check-in times, neighbouring shared-radio Stations would rarely overlap and multi-hop paths would not form.

So rendezvous windows are a network-wide deterministic schedule: window start times derived from UTC, and the channel for each window drawn from the signed legal channel catalog (the safer direction named in the patent register, PR-4). Every Station computes the same schedule offline; no live coordination is needed to know when to listen.

- The owner chooses **how many** network windows the Station attends (every window, or a regular subset), not **when** they happen. Eager Stations attend every window.
- Inside a window, the ADR-008 pattern applies: rendezvous announcements, then pairwise directed exchanges with explicit custody (patent register PR-2). A Station that receives custody may forward in the same window if time and channel allow; otherwise at the next window.
- Route choice prefers the shortest usable route (ADR-008 Band 1 route establishment; patent register PR-3 scalar route metric). Long paths are a capability, not a goal.
- Rough latency arithmetic, not a measurement: if each hop takes one window, worst-case delivery time is hops × window interval (for example 14 hops at 20-minute windows is about 4 h 40 min). Same-window forwarding shortens this.
- Time source: GNSS (the radio's or the boat's NMEA feed) or NTP when connected. The window must include guard time for clock error. Without a valid time source a Station listens continuously where it can, and otherwise waits rather than transmitting into a window it may have mistimed.
- Patent guardrail (PR-5): windows are rendezvous timing only. They are not TDMA slots, do not carry required location or neighbour lists, and are not on every frequency of a pick list. Relaying stays pairwise custody, never synchronized cooperative retransmission.

Interval, window length, guard time and the channel rotation remain tuning values to set from measurement. Relay broadcast of Grid updates is already bounded by the ADR-008 Band 1 cap, Station airtime budgets and the relay resource controls in `grid-accounting-metering-and-service-policy.md`.

### 6. Secondary receiver (R2)

- Receive-only. It never transmits, so it does not need a transmitter certification. That reading of the rule is to be confirmed by the regulatory research.
- Receiver protection is mandatory. A nearby SSB transmitting at around 150 W exceeds a typical SDR's maximum safe input (Airspy HF+ Discovery: +10 dBm). Use a limiter, plus blanking during transmit where the transmit state is known.
- Antenna: either a small separate receive antenna (an optional upgrade, typically a short active whip) or the SSB antenna shared through a transmit/receive relay keyed by the SSB's transmit line or by RF sensing. Owners are not expected to install a second large antenna.
- Signal path: SDR → software SSB demodulator → audio sink → Mercury, the same audio plumbing as the existing loopsim tests. Each monitored channel needs a Mercury listener, so CPU limits how many channels one Station can watch.
- Overheard Grid records follow ADR-008: validated reuse only. Overhearing grants no custody and no access to private account data.

### 7. Radio control

`rigctld` is the only process that opens the radio's control port. Mercury and the Station both reach the radio through it (Mercury via the Hamlib network model), so they never compete for the serial port. The Hamlib marine-Icom driver (IC-M802 model 30002, IC-M803 model 30004, RS-232 at 4800 baud) supports frequency, mode, PTT and busy indication, and has no power on/off command.

### 8. Testing approach

- No whole-board emulation, because it cannot reproduce USB audio timing, power draw, heat or RF noise.
- **Platform profiles** stored as data (CPU limit, RAM, ports present, storage), run under cgroup limits on the native x86-64 and arm64 CI runners. Initial profiles: a CM5-class reference, a low-end Cortex-A53 floor, and an x86-64 gateway.
- **Fakes at the hardware edges:** Hamlib Dummy for scheduling and restore logic; a virtual-serial IC-M802 model for timeouts, the radio being off, slow replies and crew-override; PulseAudio null sinks for audio (already in use); fake watchdog and supply-voltage inputs.
- **One real reference board and one bench radio** for watts, temperature, RF noise, audio levels and PTT timing. Only the bench can give real power numbers.

## Consequences

- Station code gains a radio-profile setting and a radio-borrowing state machine. Both belong in STORE/TRANSPORT execution, with GRID/CONTROL deciding when to borrow (ADR-004).
- The ARM reference board needs enough USB ports for a radio audio/serial interface plus an optional SDR. The IOT-GATE-RPI5 has two USB-A ports, which leaves no spare.
- The x86-64 Linux gateway build moves into the first product phase.
- Nothing here authorizes on-air operation, selects frequencies, or settles licensing for unattended relays or shore gateways. Those stay with the regulatory research and Phase 5 authorization.

## Owner decisions recorded here (2026-12-04)

1. **Multi-hop is a required capability.** The Grid must be able to reach the right Station over as many hops as needed (with a single gateway in the world, that could be tens of hops). The shortest usable route is always preferred. This amends `PROJECT.md` principle 9: multi-hop *capability* is no longer evidence-gated; implementation is still proven stepwise (direct first, then relayed).
2. **The Station transport cannot stay Linux-only.** Laptop Stations on Windows and macOS need a native path, so native cross-platform support becomes a requirement for the transport decision rather than only a scored input (amends ADR-010 Consequences). Today's Postfix + Taylor UUCP + HERMES glue path stays the working baseline until a replacement is measured and accepted. *Timing (owner, 2026-12-29, Q95 and Q96): Windows comes after the Linux Station has run on a real boat. Mac work is stopped until the product is in use and users ask for it.*

## Open items

- R4: IP latency/jitter limits for Mercury's ARQ across sites; transport for audio and PTT between sites; per-site licensing (receive-only site vs transmitting site).
- Laptop Station: bundled in Desktop or separate app; where it sits in the build sequence.
- Native Windows/macOS transport: which candidate, decided through the transport measurement plan (see owner decisions above).
- Bench: IC-M802/M803 current draw with the main receiver quiet and DSC watch on; watt-hours per completed exchange; DSC behaviour during a window and during transmit; RF noise from the Station and its DC converter on the operating bands.
- Bench: compare decode rates of the shared antenna through a relay against a small receive whip; SDR receiver-protection survival; Mercury listeners per CM5 core.
- Default check-in interval, interval limits and window length, set from measurement.
- Arm64 validation of the lab images and the HERMES uucpd/uuxcomp builds (Station follow-up already tracked).

## Sources (STATIC evidence only; nothing measured on hardware)

Full discussion record, power estimates, bench kit and measurement list: [`station-hardware-and-power-2026-12.md`](../research/station-hardware-and-power-2026-12.md).


- IC-M802 instruction manual, DSC receive section: <https://www.manualslib.com/manual/1190852/Icom-Ic-M802.html?page=47>
- IC-M803 instruction manual, Scanning Receiver: <https://www.manualslib.com/manual/2039369/Icom-Ic-M803.html?page=64>
- SailMail M803 setup (REMOTE port RS-232 at 4800 baud, separate audio cable from the M802): <https://sailmail.com/?p=490>
- SailMail connection procedure (manual: the user connects, Airmail tunes the radio, the operator listens first): <https://sailmail.com/connecting-via-ssb/>
- Airspy HF+ Discovery specifications: <https://airspy.com/airspy-hf-discovery/>
- Hamlib `rigs/icmarine` source (no powerstat; models 30002/30004).
- Mercury v1.9.27 README and release notes (Hamlib/serial/CM108 PTT; 25–30% of a Pi 4 core while listening).

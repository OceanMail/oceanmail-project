# ADR-012 — Station radio profiles and shared-radio use

Status: PROPOSED (drafted 2026-12-04 from the owner's hardware discussion). Not accepted until the owner says so.
Date: 2026-12-04
Authority: owner direction in the 2026-12-04 Station hardware discussion; to be confirmed on acceptance.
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

Default relay mode by profile, subject to ADR-004 and owner override:

- R1 and R2 default to **Reluctant**. Choosing **Eager** on R1/R2 advertises only window-limited availability (open item).
- R3 may default to **Eager**; shore gateways normally run R3 with their chosen gateway mode.

### 3. Hosts

The host (mounted ARM64 Station, x86-64 gateway, or standalone package on a dedicated machine) is independent of the radio profile. A shore gateway on a dedicated laptop or x86 box at a club or marina is the ADR-010 standalone/gateway case, not a companion laptop Station: ADR-010's "no companion Station" rule is about a second Station on the same boat.

Consequence for sequencing: gateways are part of the usable product, so a dedicated-host Linux x86-64 gateway build is needed in the first product phase. ADR-010 already treats x86-64 Linux as a supported build target for the permanent-gateway profile; this ADR does not pull Windows/macOS standalone forward.

### 4. Borrowing a shared radio (R1, R2)

The Station may borrow the shared SSB only under these rules. Each must be enforced in software and tested.

1. **Voice-busy check.** Before a window, check for recent activity on the crew's channel (receive-audio energy and the radio's busy/DCD indication where the control protocol provides it). Recent activity postpones the window.
2. **Crew override wins.** Record the frequency/mode the Station found. If it has changed since the Station last saw it, the crew is using the radio: skip the window. If it changes during a window, abort safely, release, and do not retune until the next window.
3. **Quiet calendar.** Owner-entered net and weather-broadcast times are never borrowed.
4. **Listen before transmit** on the data channel (Mercury busy detection), per ADR-008.
5. **Restore** the recorded frequency and mode at the end of every window, including after aborts and errors.
6. **No radio power control.** The Station never powers the radio on or off. If the radio is off or not answering, the window is deferred and the UI says why.

Distress watch: the IC-M802 instruction manual states that its "independent built-in DSC receiver circuit ... scans all distress/safety frequencies", so retuning the main receiver for a window does not stop distress/urgency/safety DSC watch. Routine and ship-to-ship DSC calls use the main receiver and can be missed during a window. Behaviour during transmit, and whether the IC-M803's "Scanning Receiver" is likewise independent, are unverified bench items.

### 5. Check-in windows and Grid timing

On R1, the owner sets the check-in interval (for example every 20 minutes) within limits set by Grid policy. Windows are aligned to fleet-wide rendezvous times on the ADR-008 rendezvous channel; otherwise relays on shared radios rarely hear each other. Interval defaults, limits and window length remain tuning values to be set from measurement. The cost of R1 is that its Grid picture refreshes once per window rather than continuously.

Relay broadcast of Grid updates is bounded by the ADR-008 Band 1 cap and Station airtime budgets, so eager relays cannot crowd out check-ins.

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

## Open items

- Eager relay on R1/R2: allow window-limited advertisement, or require R3?
- Bench: IC-M802/M803 current draw with the main receiver quiet and DSC watch on; watt-hours per completed exchange; DSC behaviour during a window and during transmit; RF noise from the Station and its DC converter on the operating bands.
- Bench: compare decode rates of the shared antenna through a relay against a small receive whip; SDR receiver-protection survival; Mercury listeners per CM5 core.
- Default check-in interval, interval limits and window length, set from measurement.
- Arm64 validation of the lab images and the HERMES uucpd/uuxcomp builds (Station follow-up already tracked).

## Sources (STATIC evidence only; nothing measured on hardware)

- IC-M802 instruction manual, DSC receive section: <https://www.manualslib.com/manual/1190852/Icom-Ic-M802.html?page=47>
- IC-M803 instruction manual, Scanning Receiver: <https://www.manualslib.com/manual/2039369/Icom-Ic-M803.html?page=64>
- SailMail M803 setup (REMOTE port RS-232 at 4800 baud, separate audio cable from the M802): <https://sailmail.com/?p=490>
- SailMail connection procedure (manual: the user connects, Airmail tunes the radio, the operator listens first): <https://sailmail.com/connecting-via-ssb/>
- Airspy HF+ Discovery specifications: <https://airspy.com/airspy-hf-discovery/>
- Hamlib `rigs/icmarine` source (no powerstat; models 30002/30004).
- Mercury v1.9.27 README and release notes (Hamlib/serial/CM108 PTT; 25–30% of a Pi 4 core while listening).

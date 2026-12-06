# Station hardware and power — discussion record (December 2026)

Status: RESEARCH RECORD — a snapshot of the Station's hardware **requirements** at this stage of development. Owner decisions are marked as such. Everything else is a recommendation or an unmeasured estimate. Nothing here has been measured on hardware, and nothing authorizes physical-radio Phase 5 or a purchase.

**No hardware product is selected (owner, 2026-12-06).** No platform will be chosen or bought until the requirements are much more certain, because the project and software may still change substantially. Boards, radios and SDRs named here are examples that show a requirement can be met, not selections.
Dates: 2026-12-04 to 2026-12-06.
Source: owner's Station hardware handoff (six open questions) and the follow-up discussion with Claude.
Related: [ADR-010](../decisions/ADR-010-station-deployment-model.md), [ADR-012 (proposed)](../decisions/ADR-012-station-radio-profiles-and-shared-radio-use.md), [`station-deployment-power-networking.md`](../specifications/station-deployment-power-networking.md).

Evidence level throughout: **STATIC** (manuals, vendor pages, upstream source). Power figures are estimates.

## 1. Owner decisions from this discussion

| Date | Decision |
|---|---|
| 2026-12-04 | The Station computer is always on. Station performance and power are balanced per platform rather than solved by switching the computer off. |
| 2026-12-04 | Radio power switching is not a concern now. The Station does not power the radio on or off. |
| 2026-12-04 | Relays monitor the data channels constantly or on a predetermined schedule. Grid organization and mapping depend on it. |
| 2026-12-04 | A second large antenna is unrealistic for most owners, sailboats especially. |
| 2026-12-04 | Station configurations will vary widely. Examples: an SDR passive listener; a boat with a dedicated second radio acting as an eager relay; shore gateways on x86 or a clubhouse laptop; a single-radio ARM Station checking in on a schedule. |
| 2026-12-04 | R1 (shared SSB) must be able to be an Eager relay. |
| 2026-12-04 | Check-in times cannot be arbitrary per boat, because the Grid must form multi-hop paths. |
| 2026-12-04 | Laptop Station: a boat without a mounted Station may plug a laptop into its SSB and run the app. The Station runs only while the app runs. It is never a second Station beside a mounted one. |
| 2026-12-04 | Multi-hop is a required capability, with as many hops as needed. The shortest route is always preferred. |
| 2026-12-04 | The Station transport must not stay Linux-only. |
| 2026-12-06 | Wi-Fi and Ethernet are required on the Station. |
| 2026-12-06 | ADR-012 accepted, with a fourth radio profile, R4: dedicated transmitter plus separate dedicated receiver, optionally at different sites linked by IP. |
| 2026-12-06 | Boat Station and shore gateway Station are most likely the same product. A boat Station with intermittent Starlink or Wi-Fi internet should be able to switch into gateway mode. |

Detailed consequences are in ADR-012 and `DECISIONS.md`.

## 2. Answers to the handoff's six questions

1. **Always on or scheduled?** The computer is always on. Radio use follows the network-wide rendezvous schedule (ADR-012 §5). Mercury listens continuously when the radio profile allows it.
2. **Measure the installed radio.** Icom publishes for the IC-M803 only "less than 3.0 A" receive at maximum audio and "less than 30 A" transmit, with a supply range of 13.6 V ±15% (floor about 11.6 V). No quiet-receive or DSC-watch draw is published. Bench measurement is required (§6).
3. **Smallest reliable computer.** Recommended: CM5 / Pi 5 class (Cortex-A76).
   - The Station Rust code builds and tests on native aarch64 in CI.
   - Mercury ships arm64 Debian packages. Mercury's release notes report about 25–30% of one Pi 4 core while listening.
   - Not recommended: the Arduino UNO Q (about a quarter of Pi 5 compute, 2 GB) and N100 x86 boxes for boats (7–9 W idle).
   - x86 is not needed. No x86-only dependency was found.
   - Gaps: the lab Docker images and the HERMES uucpd/uuxcomp builds are not yet validated on arm64.
   - On the boat, ship Debian packages with systemd. Keep containers to the lab.
4. **Wake and shutdown.** The Hamlib marine-Icom driver has no power on/off command, so the Station cannot wake the radio in software. Owner decision: radio power is out of scope. The computer must survive routine hard power removal (existing requirement).
5. **Radio profiles.** Needed controls:
   - read and restore the frequency and mode;
   - set the RX/TX frequency and the mode;
   - PTT;
   - busy/DCD.

   Hamlib covers all of them: IC-M802 model 30002, IC-M803 model 30004, RS-232 at 4800 baud. `rigctld` should be the only process that opens the control port, with Mercury reaching it through the Hamlib network model. Test tiers are Hamlib Dummy, then a virtual-serial IC-M802, then a bench radio.
6. **Power target.** About 5 W average for the whole Station, including DC conversion, is roughly 10 Ah/day. Computer idle draw dominates the daily budget, so optimize idle.

## 3. Verified radio facts

| Item | Fact | Source |
|---|---|---|
| IC-M802 DSC | "The independent built-in DSC receiver circuit in the IC-M802 scans all distress/safety frequencies." Routine and ship-to-ship DSC calls use the main receiver in DSC watch mode. | IC-M802 manual p.47 |
| IC-M803 DSC | Has a "Scanning Receiver" setting for each distress frequency. The manual does not say whether it is independent of the main receiver. **Unverified.** | IC-M803 manual p.64 |
| IC-M803 control | REMOTE port: RS-232, 4800 baud, Remote-ID 20. Audio through the ACC DIN-8 connector; the cable is not the same as the M802's. Sends GPS data on the REMOTE port. | SailMail M803 setup page |
| IC-M802 | No GPS output to the computer. | SailMail M803 setup page |
| Hamlib icmarine | Supports frequency, split, mode (incl. J2B), PTT via CAT, DCD and levels. No power-status support. | Hamlib `rigs/icmarine` source |
| SailMail operation | Fully manual: the user starts each call, Airmail tunes the radio over serial, and the operator listens before connecting. No scheduled connect is documented. | sailmail.com procedure and practices pages |
| Digirig to M803 wiring | Forum pinout only. No confirmed working setup. | Digirig forum |

## 4. Computer, networking and peripherals

| | Raspberry Pi 5 (8 GB) | Compulab IOT-GATE-RPI5 |
|---|---|---|
| DC input | 5 V; needs a 12→5 V 5 A converter | 12–24 V, reverse-polarity protected |
| Vendor power | — | 3–9 W |
| USB host | 4 | 2 (1 × USB 3.0, 1 × USB 2.0) |
| Ethernet | 1 × gigabit | 1 × gigabit + 1 × 100 Mb |
| Wi-Fi | Built in, dual-band | Only with the "WB" option (802.11ac + BT 5); external antenna connector not confirmed |
| Other | RTC battery connector | Hardware watchdog, eMMC, optional LTE, RS-485, CAN-FD |
| Role | Bench and development board | Candidate sealed product |

Peripheral load:

- **USB devices needed:** a radio audio/serial interface; for R2, an SDR; a GNSS receiver where the radio cannot supply time; optionally a second Wi-Fi adapter for running AP and client modes at once.
- **USB ports:** the IOT-GATE needs a small hub for more than two devices.
- **Time source:** network-wide rendezvous windows need accurate UTC. Options: GNSS from the IC-M803's REMOTE port, the boat's NMEA feed, a USB GNSS puck, or NTP when connected. Use a battery-backed RTC.
- **Wi-Fi antenna:** Wi-Fi inside a metal enclosure below deck needs an external antenna.
- **Network role:** unchanged from `station-deployment-power-networking.md`. Wi-Fi provides AP and client (STA) modes. The Station's network is an OceanMail service network, not an internet router.

### Gateway mode on a boat Station

Consequences of the 2026-12-06 direction (one product for boat and shore):

- **Same hardware.** The ARM product must handle gateway duty. The x86-64 gateway profile becomes optional for large shore sites, not required.
- **Detecting the internet link.** The Station detects internet over Ethernet or Wi-Fi client mode, and offers gateway service only while that link is up. The gateway's advertised availability must expire when the link drops.
- **Metered links.** Gateway use of metered or satellite internet needs the owner's permission. This is already a relay resource control in `grid-accounting-metering-and-service-policy.md`.
- **Power.** A gatewaying boat transmits more on HF, because it serves other Stations. That shows up in watt-hours per exchange times exchanges per day, not in idle draw. Starlink's own draw is the boat's and is not counted here.

## 5. Secondary receiver (R2) and antennas

- **Small receive antennas work on HF.** Below roughly 20 MHz, reception is limited by atmospheric and man-made noise, not by antenna efficiency. A small antenna lowers signal and noise together, so the signal-to-noise ratio is largely kept. Local noise on the boat (inverters, chargers, LED drivers, the Station's own DC converter) is the real limit, so placement matters more than size.
- **Antenna options for R2:**
  - Default: share the SSB antenna through a T/R relay keyed by the SSB's transmit line or by an RF sensor. Caveat: the marine tuner is matched to the SSB's last frequency.
  - Optional upgrade: a short active whip, about 1 m, on the stern rail.
  - A passive splitter costs about 3.5 dB and still needs the relay.
- **SDR candidates:**
  - Airspy HF+ Discovery (preferred): 0.5 kHz–31 MHz, 110 dB blocking dynamic range on HF, +10 dBm maximum input, about 1.2 MHz of usable bandwidth, open Linux driver.
  - RTL-SDR Blog V4: about 1.3 W, 8-bit, upconverter for HF; lab use only.
- **Receiver protection is mandatory.** A 150 W SSB a few metres away exceeds the SDR's maximum input. Use a limiter, plus blanking whenever the SSB transmits.
- **Coverage:** one SDR covers channels within one band at a time, not 4 MHz and 16 MHz together.
- **Signal path:** SDR → software SSB demodulator → audio sink → Mercury. There is one Mercury listener per monitored channel. A CM5 is estimated to handle 2–3 listeners; not measured.

## 6. Power estimates (unmeasured)

| Setup | Average draw | Ah/day at 12 V |
|---|---|---|
| R1: CM5 Station, Mercury listening, radio interface, Wi-Fi AP | about 4.5–6 W | about 9–12 |
| R2: R1 plus SDR | about 5.5–7.5 W | about 11–15 |
| Laptop Station | the laptop's own 10–30 W | only while running. Charge from 12 V USB-C PD rather than through an inverter |

The SSB's own draw is excluded because the crew keeps it on regardless. Transmit energy per exchange is a bench measurement.

## 7. Example parts that meet today's requirements (not a purchase list)

- **Boards:** Pi 5 8 GB with a 12→5 V 5 A converter, or IOT-GATE-RPI5 8 GB in the WB variant.
- **Radio:** a used IC-M802; a Digirig-class audio/serial interface with M802/M803 cables.
- **Bench equipment:** a dummy load rated 150 W or more; a 13.8 V bench supply rated 30 A or more; a logging DC shunt meter.
- **R2 and timing:** Airspy HF+ Discovery; HF receiver protector; USB GNSS receiver.
- **Wi-Fi:** one USB Wi-Fi adapter with an external antenna, for testing AP and client modes at once.

## 8. Measurements needed once hardware is chosen

1. Current draw of each load separately, then together: board idle, Mercury listening, Wi-Fi AP, SDR, interface, DC converter.
2. IC-M802/M803 draw with the main receiver quiet and DSC watch on.
3. Watt-hours and peak current per completed exchange, on good and poor channels.
4. DSC behaviour during a borrowed window and during transmit (M802), and whether the M803's scanning receiver is independent.
5. RF noise from the Station and its DC converter on each band, with the S-meter compared with the Station on and off.
6. Decode rate through the shared antenna and relay versus a small receive whip.
7. SDR survival behind the protector while the SSB transmits.
8. Mercury listeners per CM5 core.
9. Wi-Fi AP and client modes at once on the actual driver.
10. Repeated hard power removal during active queue writes.
11. Arm64 builds of the lab images and HERMES components.

## 9. Testing without hardware

No whole-board emulation, because it cannot reproduce USB audio timing, power, heat or RF noise. Instead:

- **Platform profiles as data:** CPU limit, RAM, ports present and storage, run under cgroup limits on the native x86-64 and arm64 CI runners.
- **Fakes at the hardware edges:** Hamlib Dummy; a virtual-serial IC-M802; PulseAudio null sinks; fake watchdog and supply-voltage inputs.
- **One reference board and one bench radio** for real numbers.

## Sources

- IC-M802 manual p.47: <https://www.manualslib.com/manual/1190852/Icom-Ic-M802.html?page=47>
- IC-M803 manual p.64: <https://www.manualslib.com/manual/2039369/Icom-Ic-M803.html?page=64>
- IC-M803 specifications: <https://www.manualslib.com/manual/1864450/Icom-Ic-M803.html?page=4>
- SailMail M803 setup: <https://sailmail.com/?p=490>
- SailMail procedure: <https://sailmail.com/connecting-via-ssb/>
- SailMail practices: <https://sailmail.com/recommended-operating-practices/>
- Compulab IOT-GATE-RPI5: <https://www.compulab.com/products/iot-gateways/iot-gate-rpi5-industrial-raspberry-pi-iot-edge-gateway/>
- IOT-GATE-RPI5 summary: <https://linuxgizmos.com/iot-gate-rpi5-is-a-fanless-raspberry-pi-cm5-gateway-with-rs485-and-can-fd/>
- Airspy HF+ Discovery: <https://airspy.com/airspy-hf-discovery/>
- RTL-SDR Blog V4 datasheet: <https://www.rtl-sdr.com/wp-content/uploads/2024/12/RTLSDR_V4_Datasheet_V_1_0.pdf>
- Digirig M803 thread: <https://forum.digirig.net/t/cables-for-icom-m-803-marine-ssb-and-ham-transciver/1238>
- Hamlib `rigs/icmarine` source; Mercury v1.9.27 README and release notes.

# Future physical radio testing, transport offload and R3 hardware

Date: 2026-12-06
Status: **EXPLORATORY / DEFERRED — thought exercise, not an accepted ADR or implementation plan.**
Provenance: owner/ChatGPT discussion on future hardware testing, 2026-12-06.

No procurement, implementation, frequency selection, transmission, licensing assumption or Phase 5 authorization follows from this document. No field measurements have been made. Existing simulation work continues independently.

## Product intent and transport priorities

The owner described OceanMail as a modern, automated, easier-to-use alternative to Sailmail and Winlink, designed around HF rather than abandoning HF in favor of Internet access. The vast majority of expected traffic is Station-to-Server. Native decentralized OMail and multi-hop capability remain required; gateways do not become public SMTP/MX endpoints.

The owner favored opportunistic transport preference for ordinary synchronization:

1. Internet (Starlink, Wi-Fi, cellular, Ethernet) when permitted and reachable.
2. Local/shorter-range RF (candidate LoRa, 915 MHz FSK, Wi-Fi HaLow or other suitable links), especially to reach a gateway with backhaul.
3. HF/Mercury when faster or cheaper routes are unavailable.

The intent is to reduce scarce HF airtime, congestion and energy per delivered byte, not make HF optional for the product's core mission. This is a candidate ordinary-traffic transport policy, not a replacement for accepted Emergency precedence, relay/gateway willingness, metering, shortest usable route, rendezvous or legal-channel policy. Availability is destination-aware, not merely interface-up. A vessel could have both HF and local RF attached to the same ARM Station and use Internet opportunistically; simultaneous independent links are an optimization, not a prerequisite for baseline single-HF-radio operation.

OCP is the selected future custody/framing layer on Mercury and plain TCP (ADR-014); existing implementation state remains as recorded in CURRENT_STATE. A packet radio is not automatically a compatible OCP transport: define and measure framing, MTU, flow control, reliability/ARQ ownership, peer discovery, custody, authentication and resumption before adoption. Do not inadvertently add duplicate reliability on top of Mercury. Preserve Band 2 confidentiality and other accepted security semantics, including across transport changes. Do not create a new modem/DSP project where suitable upstream components exist.

## Deferred hardware test progression

| Stage | Candidate configuration | Purpose |
| --- | --- | --- |
| 0 | Existing x86 simulation and hardware-edge fakes | Repeatable protocol, scheduling, impairment and failure testing |
| 1 | Two inexpensive compliant local RF data radios, two existing Debian x86 systems | Actual RF, packet loss, transport discovery, transfers, custody, encryption and recovery; not Mercury waveform validation |
| 2 | Two inexpensive computer-controlled HF SSB transceivers, controlled bench setup | Mercury audio, tuning, PTT, turnaround, spectral/audio behavior, interoperation |
| 3 | Two geographically separated Internet-connected x86 radio stations | Real propagation, noise, fading, frequency selection, unattended recovery where lawful |
| 4 | Add third station and mixed radio models / marine reference equipment | Relay/multi-hop, hidden nodes, contention and cross-hardware compatibility |
| 5 | Reference ARM appliance(s), much later | USB timing, CPU/RAM, DC power, heat, EMC, storage and recovery under realistic marine conditions |

Stages are conceptual, not dates or release gates. The owner initially envisioned two SSB radios at two sites, each with an Internet-connected x86 Linux server remotely accessible to Claude or Codex for authorized test work. Start with existing hardware, potentially VMs with reliable USB/audio passthrough; dedicated hosts may improve timing and fault recovery. A generous non-binding starting point is four cores, 8 GB RAM, 100 GB SSD. A single reference ARM board remains valuable when the existing ADR-012 bench scope is authorized; do not change its accepted test requirements here.

Each HF test site: Linux host, HF transceiver, CAT/serial control, PTT and audio interface or compatible modem, power supply, appropriate antenna/matching or rated conducted test equipment, Internet administration and logging. Hamlib rigctld remains the sole owner of the radio control port per ADR-012. Additional candidates: independent PTT watchdog, manual emergency disable, remotely controllable power for **dedicated** radios only, SWR/power meter, GPS/NTP, receive-only SDR, programmable attenuation, UPS and current/voltage instrumentation. No change to the prohibition on Station power control of shared R1/R2 radios. Never directly connect transmitter outputs; use appropriately rated loads, attenuation, isolation and shielding, designed by a qualified person.

Administrative IP must be independent of the test data path; disable unintended Internet fallback in RF-only tests. Remote access should use scoped authenticated SSH or a controlled test service, segregated credentials and logs, independent transmission authorization/interlock, and fail-safe PTT timeout. Agent access is not blanket authorization for RF transmission or a change to standing agent roles.

Keep simulation for thousands of repeatable cases. Measure actual delivered throughput, retries, loss, latency, timing, custody and receipt distinctions, recovery, CPU/temperature, watts and watt-hours per delivered KB, audio clipping, frequency stability, interference, receiver noise/desense and RF emissions. Test direct station-to-server/gateway first, then relay A-B-C (A/C mutually unreachable), interrupted sessions and contention. Record static/integration/live evidence separately. No test result is claimed here.

## Low-cost radio candidates

Historical discussion estimates in USD, per unit unless specified; not verified procurement quotes, exclude accessories, shipping, antennas and test gear.

| Candidate | Approximate cost | Assessment |
| --- | --- | --- |
| 915 MHz LoRa development board | $20–60 | Packet transport, low power; not an audio modem |
| 915 MHz serial/FSK data radio | $30–100 | Higher-throughput candidate; verify actual certification and serial interface |
| MURS data equipment | $50–200+ | Investigate compliant data-capable equipment and audio interface; VHF |
| FRS / CB | $20–150 | Generally unsuitable for arbitrary OCP data under applicable service restrictions; not a shortcut |
| QRP Labs QDX | $69 kit / $114 assembled | Single-tone modes, not suitable for Mercury multitone OFDM |
| QRP Labs QMX | $102 kit / $152 assembled | Candidate low-power 3–5 W HF SSB with firmware-dependent SSB, USB audio/CAT; Mercury compatibility not demonstrated |
| QMX+ | ~$125 kit | Broader amateur-band coverage; same compatibility and legal checks |
| Xiegu G90 | ~$389 used / $450–465 new | 20 W HF SSB, CAT, tuner; external audio interface as needed |
| Marine SSB | ~$500–2,500+ | Reference representative of vessel equipment; not mandatory for every R3 |

Indicative pair costs: local data radios $40–120; assembled QMX $304; conventional HF $800–1,000; marine $1,000–5,000+. These are brainstorming figures, not budget commitments. QMX/QMX+ amateur-band limitations, sustained digital duty cycle, actual SSB passband and spectral performance must be evaluated; cheap amateur transceivers are not assumed approved for marine frequencies or encrypted amateur use. Candidate vendor references: https://shop.qrp-labs.com/qdx ; https://shop.qrp-labs.com/qmx ; https://qrp-labs.com/ ; https://xieguradios.com/ . SparkFun LoRaSerial and RFDesign RFD900-family modems were also discussed as examples; confirm exact product, regional certification, pricing and interface before selection.

## Short-range coverage and transport tradeoffs

Indicative over-water planning estimates with appropriate antennas and clear paths; not field evidence, simultaneous maximum speed/range promises or coverage guarantees.

| Technology | Illustrative range (statute miles) | Illustrative raw rate |
| --- | --- | --- |
| Conventional omnidirectional Wi-Fi | 0.1–1 | 10–100+ Mbps |
| Directional Wi-Fi | 3–15+ | 10–100+ Mbps |
| Wi-Fi HaLow (802.11ah) | 1–6+ | 0.15–40 Mbps |
| 915 MHz FSK | 3–25+ | 4–250 kbps |
| LoRa | 3–30+ | 0.3–27 kbps (configuration dependent) |
| HF/Mercury | Hundreds to thousands, propagation dependent | Use existing HF scheduler's delivered-throughput design tiers |

LoRa is attractive for low-power discovery/small messages; FSK is a candidate range/rate compromise; HaLow offers native IP and bulk transfer potential. Conventional Wi-Fi is useful around marinas or with directional shore infrastructure. No technology selected. Exceptional elevated-gateway LoRa ranges and vendor demonstrations discussed in chat are not independently substantiated here and must not be represented as project evidence. Long-range links need bidirectional link budgets, antenna gain/height, Fresnel clearance, interference margin, water multipath, motion/polarization and legal EIRP/airtime checks. Directional ship antennas introduce pointing challenges.

Standard-refraction radio horizon estimate: distance in km ≈ 4.12 × (sqrt(h1) + sqrt(h2)), heights in metres above water. For 10 m vessel antenna and 10/100/300 m shore antenna, approximate horizon is 26/54/84 km (16/34/52 statute miles). This is geometric planning only, not reliable communication distance; terrain and Fresnel obstruction can reduce it, refraction can vary.

Example LoRa 125 kHz bandwidth, coding 4/5: SF7 ~5.47 kbps; SF9 ~1.76 kbps; SF12 ~0.293 kbps. Raw 10 kB transfer lower bounds ~15/46/273 seconds, respectively; actual application goodput lower. Longer ranges may not be suitable for bulk mail; measure delivered payload rather than raw PHY rate.

Potential use cases: approaching ports, anchorages, boat-to-boat local OMail, boat-to-shore gateway synchronization, opportunistic relay offload. A high coastal antenna could reach boats before harbor arrival; inland sites can be excellent HF locations even if they do not serve nearshore local RF.

## R3 terrestrial and marine hardware

ADR-012 already defines R3 as a dedicated transceiver, independent of host and relay/gateway settings. The owner emphasized that a dedicated R3 gateway need not be on water or even near a coast absent regulatory constraints. Good HF propagation, low noise, reliable backhaul, antenna siting, power and authorized service/location matter more. A terrestrial gateway may use x86 or ARM, mains AC or DC, larger antennas and a conventional enclosure; do not impose vessel footprint, 12 V or ARM requirements. A marine R3 should favor low power, compactness, passive cooling and suitable environmental protection.

A dedicated data transceiver need not be an expensive Icom M802/M803 if cheaper hardware satisfies the same Grid interoperability and legal requirements. Human-facing panel, microphone, speaker and manual controls are not core OceanMail requirements. Land R3 does not require DSC as an OceanMail feature; marine R3 may already have separate voice/distress DSC equipment. This does not waive any applicable statutory DSC, watchkeeping, safety or equipment requirements, and separate equipment does not automatically establish compliance.

Candidate qualification: authorized frequency coverage and emission, Mercury waveform/passband and ARQ timing, CAT tuning and mode selection, PTT fail-safe, frequency stability, adequate power and duty cycle, receiver sensitivity/selectivity, spectral purity, recovery and compatibility with other Grid stations. Minimum power is a measurement question, not a 5 W commitment. Marine packaging may integrate ARM, HF radio, local radio, Wi-Fi/Ethernet, matching, DC control and monitoring; terrestrial hardware can remain commodity modular equipment.

## Regulatory and open research gates

Use only compliant equipment/operations and appropriate authorization. US Part 15 local data radios are a promising path without individual licenses, subject to certification, power, antenna, emissions and operational limits; MURS has data permissions subject to its own rules. CB/FRS and marine VHF do not confer blanket general data privileges. Amateur rules restrict content obscured for confidentiality; do not transmit encrypted Band 2 or commercial/service traffic on amateur frequencies on the assumption that a ham license permits it. HF shore/vessel service, location, equipment, emission, operator and unattended operation authorization remain unresolved; Part 5 experimental authority may be relevant. International sub-GHz allocations differ (915 MHz is not a universal allocation). Consult the regulatory workstream before defining any actual test.

Open questions: which certified local radio offers the best practical range, goodput, cost and Linux interface; how local transports integrate with OCP without conflicting reliability semantics; how destination-aware policy interacts with Emergency and relay/accounting rules; what minimum HF performance yields equivalent Grid participation; how cheap radios compare against marine reference equipment; how much HF airtime and energy is actually saved; how to qualify simultaneous radios and prevent interference; what legal test scope is appropriate.

## Authority and related documents

- [Current state](../../CURRENT_STATE.md): Phase 5 remains deferred.
- [Decision ledger](../../DECISIONS.md): OCP and accepted radio profiles.
- [ADR-012](../decisions/ADR-012-station-radio-profiles-and-shared-radio-use.md): R1–R4, single-radio baseline, shared-radio protections, host independence.
- [ADR-010](../decisions/ADR-010-station-deployment-model.md): deployment model.
- [Regulatory workstream](../../workstreams/regulatory-compliance.md): unresolved authorization.
- [Project definition](../../PROJECT.md): native OMail, central public mail boundary, route preference and Emergency.

No accepted decision or implementation state is superseded by this thought exercise. Reassess against then-current Git, measured evidence and owner authorization before promoting any item.

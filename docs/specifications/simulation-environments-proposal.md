# OceanMail simulation environments — proposal

Date: 2026-12-06  
Status: PROPOSED — owner supports the direction and requested a PR; not implementation authorization, accepted ADR, or RF authorization.

## Purpose and existing evidence

Create a reusable, reproducible test facility spanning Station, Mercury, OCP, Grid, Server/gateway and appliance behavior. Separate software correctness, constrained communications, network scale, appliance operation and physical validation. A VM-to-VM success is not sufficient evidence of maritime reliability.

The existing [Station architecture and phase evidence](https://github.com/OceanMail/oceanmail-station/blob/main/docs/STATION_ARCHITECTURE.md), [status](https://github.com/OceanMail/oceanmail-station/blob/main/docs/CURRENT_STATUS.md), [returned receipt evidence](https://github.com/OceanMail/oceanmail-station/blob/main/docs/PHASE4I_RETURNED_RECEIPT_EVIDENCE.md), and [staged test/acquisition plan](https://github.com/OceanMail/oceanmail-station/blob/main/docs/testing-hardware-acquisition-plan.md) remain the component authority.

| Factor | Current evidence / limitation |
| --- | --- |
| Mercury modem | Deterministic loopsim/virtual audio exchange, including CI null-sink audio; not physical RF. |
| Mail workflow | Historical SMTP/Postfix–HERMES/Taylor UUCP–Mercury–remote mailbox/IMAP integration, through Phase 4I. |
| Queue, interruption and retry | Durable exact jobs, forced link loss, retained work, partial-progress reuse and selected restart proofs. |
| Progress and receipt | Remote byte counters (not necessarily per-message), exact remote mailbox proof, returned receipt and restart durability; lab peer trust only, not cryptographic authentication or human reading. |
| Throughput | Historical Phase 4H: 17,076 compressed bytes in approximately 350 seconds; one observation, not a channel envelope. |
| Scheduling | Deterministic in-memory lease/classification/admission/fairness harness; not full daemon dispatch or actual shared-channel behavior. |
| OCP | ADR-014 selected OCP on 2026-12-06; project current state identifies OCP 0.1 lab prototype and S0 simulator comparisons on good/moderate channels. Legacy running transport remains until OCP is implemented and switched on. Preserve legacy evidence separately; do not transfer its acceptance to OCP. |
| Impairment and scale | Bandwidth, delay, packet loss, outages, asymmetric paths and multi-node experiments are already in the staged plan; comprehensive executed coverage and exact scenario parameters not verified by this proposal. |
| Hardware and power | No verified physical-radio acceptance or constrained reference-appliance qualification established by these records. |

Before implementing anything, inventory existing S0 simulator code, scenario files, channel models, acceptance artifacts, upstream Mercury tools and existing Station scheduling/CI harnesses. Reuse and extend them rather than building a competing simulator. Record actual parameters and observed coverage, distinguishing planned tests, executed tests and unknowns.

## Proposed validation layers

1. **Functional simulation:** actual Station processes, protocol and service integration, deterministic fixtures, queues, acknowledgments/custody, authentication, persistence, failure handling and security boundaries. Preserve old regression tests while OCP is integrated.
2. **Impaired communications:** independently configurable bandwidth, delay, jitter, loss, corruption, asymmetric paths, outage duration and reconnection; half-duplex, contact windows, modem startup and turnaround.
3. **Network-scale simulation:** multiple Stations, dynamic connectivity, shared channel contention, routing, relays, gateway availability, scheduling and fairness. Progress from two nodes to three-hop examples, then tens and 100+ as justified. No fixed hop limit or assumption of direct reachability.
4. **Appliance simulation:** actual bootable images, CPU/RAM/disk limits, storage faults, restart and abrupt power loss, updates and rollback/recovery. Native platform tests for laptop Station and reference ARM64/x86-64 profiles; emulation does not establish physical power, thermals or native timing.
5. **Physical validation:** controlled bench RF, then authorized field/maritime tests with actual modem/audio/control chain, RF propagation, antennas, interference, power and thermal measurements. Existing Phase 5 hold remains intact. The numbered layers here are not existing implementation phase or acquisition-stage numbers.

## Independently controlled constraint domains

| Domain | Candidate variables |
| --- | --- |
| Communications | Delivered throughput (including ADR-007 survival below 0.1 kbps and design range around 0.1–3 kbps), latency, jitter, bit/frame/packet error at the appropriate layer, loss, burst loss, asymmetric links, outages, reconnection, variable quality. |
| Radio operation | Half-duplex, TX/RX turnaround, channel occupancy, interference, collision/hidden terminals, frequency changes, call establishment, rendezvous/guard windows, voice-busy, quiet calendar, crew override, radio availability, R4 inter-site IP delay/loss and receiver self-interference constraints. |
| Station resources | CPU quotas, memory limits, disk capacity/IOPS/latency, full disk, process termination, host crashes, filesystem and clock behavior. |
| Power | Scheduled radio availability, low-voltage shutdown/restart, sudden loss at persistence boundaries, repeated boot cycles, long offline periods, intermittent laptop operation, loss during update/recovery. Mounted Stations remain intended always-on under ADR-012; these are resilience tests, not a change to normal operating policy. |
| Topology | Fixed and moving peers, time-varying directed reachability, partitions, relays and gateways appearing/disappearing, isolated networks, many-to-one bottlenecks, Internet/Server outages, switching HF/IP. |
| Traffic | Workload size/rate, message and attachment/chunk size, backlog, all four bands, authorized Emergency preemption, local/relay fairness, aging, capacity tiers, accounting, notices/approval, update distribution and background broadcasts. |

Change one parameter at a time for diagnostic baselines, then compose realistic and seeded stochastic scenarios. Treat numeric profiles as experimental inputs, not policy decisions.

## Two complementary simulation interfaces

### A. Above Mercury: scalable transport/channel abstraction

Run actual OCP/Station logic over a simulated constrained link or real TCP adapter as appropriate. Model connection availability, effective goodput, setup/turnaround costs, shared-medium occupancy, half-duplex, asymmetric reception, collisions and contact schedules without requiring DSP for every node. Use simulated time where supported, explicit clocks/seeds and replayable event traces. Validate against modem measurements rather than inventing guaranteed HF performance.

The abstraction must preserve the actual transport contract: Mercury supplies ARQ; OCP is thin framing/custody, not a second generic reliability layer. Inject failures at named boundaries (e.g. loss of connection or custody receipt), not arbitrary datagram semantics into a reliable byte stream. Chunk repair and custody recovery follow the accepted OCP specification and future approved revisions. Direct IP gateway mode remains separately exercised.

### B. Below Mercury: virtual audio/RF channel

Run actual pinned Mercury endpoints through a controlled baseband/audio path with no physical transmitter. Extend existing loopsim/audio plumbing as appropriate. Candidate impairments: noise/SNR, fading and multipath/delay spread, frequency offset/Doppler, sample-rate drift, burst interference, gain/clipping, asymmetry and time-varying channel quality. Test modem adaptation, ARQ, turnaround, connection establishment and failure/recovery. Model transmit/receive exclusivity for applicable profiles; split RX/TX remains conditional on isolation and timing, not assumed ideal.

Preserve clean loopback tests. Record signal model, sample rate, seeds and observed modem goodput/airtime; calibrate upper-layer profiles from these measurements and eventually authorized physical evidence. Audio simulation is not proof of antenna performance or real ionospheric propagation.

## Candidate tooling (not selected)

- Linux tc netem and TBF for IP impairment and bandwidth shaping, applied on the correct direction/interface; not an HF/audio model.
- Linux network namespaces and containers for isolated services and large topologies, with explicit resource quotas and network isolation.
- Toxiproxy for selected TCP disconnect/delay/failure scenarios; not a substitute for RF or shared-medium simulation.
- Existing S0 plus a purpose-built OceanMail simulation/link coordinator where gaps justify it: shared channel, directed reachability, clock, deterministic faults and replay.
- QEMU/KVM for bootable appliance images, resource limits, disk faults, abrupt resets and recovery; KVM only where architecture/host permits; cross-architecture emulation is functional evidence, not hardware benchmarking.
- Existing Mercury loopback/virtual audio facilities for real modem integration; evaluate channel-model tooling after inventory.

Propose a logically separate test facility with versioned scenarios and clear component interfaces. Repository ownership and implementation placement remain open; no new repository is authorized. Cross-component contracts belong in the project spine, component tests with their owning code, deployment orchestration where agreed.

## Priority scenarios and assertions

- Clean direct transfer; forced disconnect before transfer, mid-chunk, after receiver durable commit but before custody/receipt response, and during reciprocal session. Verify exact content, bounded retries/repair, no unnecessary retransmission of confirmed work, no loss of unacknowledged work, duplicate suppression/idempotency and truthful evidence.
- Short and variable contact windows: useful progress after setup cost, resumable work, and no false final-delivery state when time expires. Long offline interval, stale advertisements, reconnect and convergence.
- Simultaneous access, many Stations contending for one gateway, hidden terminals, and single-radio rendezvous. Verify bounded access/fairness, no unauthorized TX, voice/crew override, frequency restoration and policy-consistent band handling. Include R1–R4 and intermittent laptop profiles under ADR-012; test R4 degraded connectivity without advertising unavailable capabilities.
- Multi-hop direct/alternate paths, relay failure, partitions/healing, disappearing gateways, native delivery without Server/Internet, and eventual Internet-boundary recovery. Prefer shortest usable route; assert bounded duplicates and correct custody vs final delivery evidence.
- Resource exhaustion and power interruption during queue/custody/receipt persistence, database writes, and appliance update/rollback; assert crash-safe recovery, consistency, no silent loss, bounded storage and usable local service. Test signed update/integrity requirements against the applicable accepted update specification, without deciding update security here.
- Four-band scheduling: authorized Emergency, control and route establishment, Band 2 payload/notice/approval/custody, idle background updates; fairness, starvation, capacity-tier behavior and quotas. Test ADR-016 key records and offline recipient authorization, confidentiality and receipt/trust boundaries as implemented. Unresolved tombstone visibility and other security questions remain open; simulator must not silently settle them.
- Regression: run legacy Phase 0–4I evidence separately from OCP prototype and production integration; include malformed/duplicate inputs, unavailable services, restart, and transport-switching cases.

## Evidence, measurement and execution

Scenario definitions should be machine-readable and versioned: IDs, topology, node roles/profile, exact source and dependency pins, model/layer, seeds, clocks, impairment parameters, workload, fault timeline, expected assertions, timeouts and resource limits. Log realized faults and measured results, not merely configured targets.

Report per-run useful delivered bytes/goodput, airtime and occupancy, setup time, retransmitted bytes, custody/receipt latency, delivery ratio, queue backlog/age, fairness/starvation, convergence, duplicate counts, CPU/RAM/disk peaks, boot/recovery time and failures. Energy from simulation is a modeled estimate unless calibrated/measured on real equipment. Keep per-hop custody, destination receipt and human-read evidence separate. Use synthetic identities/data and redact secrets.

Retain deterministic replay and reproducible failures; run multiple recorded seeds for stochastic scenarios and report distributions rather than a single favorable result. Compare candidates under identical workloads and channel conditions; separately report actual modem runs and upper-layer approximations. Keep CI smoke tests bounded and isolated, longer scale/soak runs explicit, with cleanup and timeouts. No untrusted public PR execution on trusted self-hosted runners or private workstations. Classify evidence STATIC/UNIT, INTEGRATION, LIVE/PRODUCT under project rules; report unexecuted or partial coverage as unknown.

## Proposed next steps and open decisions

1. Audit existing S0 and no-radio coverage; produce a scenario/coverage matrix with gaps and actual evidence.
2. Define transport-boundary contracts, scenario schema, deterministic runner and baseline metrics; prove two-node clean and impaired recovery using OCP as available.
3. Extend modem/audio impairment tests and derive effective profiles from measured behavior.
4. Extend shared-medium and multi-node topology, scheduler/relay/gateway behavior, and appliance fault tests incrementally as implementation becomes available.
5. Authorize and scope hardware qualification and physical RF separately, then calibrate models against measured results.

Open decisions: exact simulator ownership/location, reuse vs new components, clock/time acceleration strategy, model/tool selections, scenario sizes, impairment ranges, thresholds and CI budgets. Preserve existing architecture and authorization gates. No hardware purchase, production deployment, physical RF, protocol change, or implementation work is authorized by this proposal.

## Related project authority

- [Current state](../../CURRENT_STATE.md) and [decision ledger](../../DECISIONS.md), including OCP ADR-014 and ADR-016.
- [ADR-007 capacity tiers](../decisions/ADR-007-hf-link-capacity-tiers-and-survival-mode.md), [ADR-008 scheduling](../decisions/ADR-008-four-band-scheduling-and-channel-use.md), [ADR-010 deployment](../decisions/ADR-010-station-deployment-model.md), [ADR-012 radio profiles](../decisions/ADR-012-station-radio-profiles-and-shared-radio-use.md).
- [Station workstream](../../workstreams/station.md) and [deployment/power/networking requirements](station-deployment-power-networking.md).

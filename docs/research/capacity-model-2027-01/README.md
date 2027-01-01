# OceanGrid capacity model, 100 to 100,000 boats (#207)

**MODEL.** Every result here is calculated. Its inputs are simulator measurements (S0, Mercury `2433fa0d`, Watterson channel), design values from [ADR-032](../../decisions/ADR-032-grid-routing-wharf-hints-and-channel-scanning.md) (PROPOSED) and assumptions. Nothing was measured on air, and simulator results are not on-air evidence.

- Script: [`capacity_model.py`](capacity_model.py) (Python 3, standard library). `python3 capacity_model.py` prints every table in [`RESULTS.md`](RESULTS.md); `--params` prints the inputs table below; `--case mid --fleet 20000 --set msg_kib=2` runs one case with any input changed and prints each ocean area.
- Sources read: project `main` `b626392`, station `main` `838dfa9`, oceanmail-research `main` `7a5edda` (a private repository; paths are given so that readers with access can check them).

## The short answer

With the mid inputs, nothing runs out up to about **1,300 boats**. Past that, in this order:

1. **Directory updates, if every change goes to every Station.** That load grows with the square of the fleet: each Station gets every boat's changes, and there are more Stations. At 5,000 boats it needs 5.8 times the channels there are; at 50,000 it needs 577 times. Sending each Station only the entries it needs (50 assumed) cuts the channels needed at 50,000 boats from 17,648 to 581. ADR-032 open question 5 already asks for this; the model says it is not optional.
2. **Gateways.** One shore gateway transceiver carries the mail of about 50 boats without Internet (mid case: 5 messages a day, 68 s of channel time each, 16 usable hours at 40 % busy). With 3 gateways per ocean area the Caribbean runs out at about 1,300 boats. 50,000 boats (20,000 without Internet) need about 410 gateway transceivers worldwide, about 115 of them in the Caribbean.
3. **Calling channels.** ADR-032 decision 17 gives each group of about 20 Stations its own window channel, and two groups in range of each other must use different channels. HF reaches across an ocean area, so with 30 legal channels one region of about 6,000 km holds 600 Stations without Internet (1,280 with 64 channels). With every fix below applied, this is what stops growth, at about 5,400 boats.
4. **Control airtime** does not grow with the fleet: the cap in decision 14 holds it per group. It fits at 20 Stations per group only if a presence every 763 s or slower is fast enough for discovery (740 s for presence alone, plus the mid joins). At 900 s it uses 85 % of the cap; at 600 s it breaks the cap as soon as the first group reaches about 16 Stations (140 boats).
5. **Mail airtime on one group's channel** is not the limit in the low and mid cases (6 % and 58 % of one channel per group of 20). In the high case (10 messages of 10 KiB a day, mostly weak signal, 3 copies over 3 hops) mail needs 16 channels per group, and nothing fits at any size.

"Runs out" means the need is larger than what is there; the tables give it as a ratio, where above 1 runs out.

## The rough figures in #207, recomputed

The 490 messages a day came from a bare Mercury session at 0 dB (175 to 188 s for 2 KiB in [ONE2MANY.md](https://github.com/OceanMail/oceanmail-station/blob/main/lab/s0-sim/grid/ONE2MANY.md) section 4) with the channel busy 24 hours. An OCP session at 0 dB takes about 119 s (fitted below), so 728 a day around the clock. But a channel reaches a given ocean area for only part of the day and cannot be kept busy all of that time: with the mid 16 hours, 40 % busy and 10 % for control, one channel carries about **175** such messages a day. 10,000 boats without Internet at 2 messages a day then need **114 channels**, not 41, before any relay hop or copy.

## Inputs

Labels: **MEAS-SIM** measured in the S0 simulator; **MODEL** calculated; **DESIGN** a value from ADR-032 (proposed); **ASSUME** a guess made to get a number.

| Input | low | mid | high | label | source |
|---|---|---|---|---|---|
| `offline_share` | 0.2 | 0.4 | 0.7 | ASSUME | share of boats with no Internet at sea (Starlink uptake unknown) |
| `msgs_per_day` | 2 | 5 | 10 | ASSUME | messages per boat per day, both directions; #207 used 2 |
| `msg_kib` | 2 | 4 | 10 | ASSUME | mean message size after compression; the HF network research (section 9.1) assumed 30 KB a day per boat |
| `msgs_per_session` | 2 | 2 | 1 | ASSUME | messages carried in one session (batching) |
| `signal_mix` | 0.4 / 0.3 / 0.2 / 0.1 | 0.25 / 0.3 / 0.3 / 0.15 | 0.1 / 0.2 / 0.4 / 0.3 | ASSUME | share of sessions at `good` / `moderate` / `poor` / `tier01` |
| `relayed_share` | 0.1 | 0.25 | 0.5 | ASSUME | share of messages that need a relay to reach a gateway |
| `relay_hops` | 2 | 2 | 3 | ASSUME | HF hops of a relayed message, the last one to the gateway included |
| `copies` | 1 | 2 | 3 | DESIGN | relays the origin hands an item to (decision 12: 2, at most 3) |
| `control_cap` | 0.1 | 0.1 | 0.1 | DESIGN | control share of a channel (decision 14) |
| `presence_period_s` | 1500 | 900 | 600 | ASSUME | presence interval needed for discovery; [REPORT.md](https://github.com/OceanMail/oceanmail-station/blob/main/lab/s0-sim/grid/REPORT.md) found 1,500 s too slow for passive discovery at 40 |
| `group_size` | 20 | 20 | 20 | DESIGN | Stations per calling channel (decision 17) |
| `moves_per_day` | 0.05 | 0.1 | 0.3 | ASSUME | group changes (joins) per boat per day |
| `usable_hours` | 20 | 16 | 12 | ASSUME | hours a day a channel reaches its area (HF network research 9.1: 12 to 20) |
| `utilisation` | 0.5 | 0.4 | 0.3 | ASSUME | busy share a channel can reach with collisions and gaps (research 9.1: 30 to 50 %) |
| `channels` | 64 | 30 | 10 | ASSUME | legal 2.4 kHz channels in the catalog. Which channels are legal is OPEN (research 3.1). 10 is about one 80.373(c) simplex frequency per band; 64 is every 80.361 data segment cut into 2.4 kHz |
| `reuse_km` | 4000 | 6000 | 10000 | ASSUME | ocean areas closer than this cannot use one channel at the same time |
| `gateways_per_area` | 5 | 3 | 1 | ASSUME | shore gateways, one transceiver each, per ocean area |
| `internet_gateway_share` | 0 | 0 | 0 | ASSUME | share of boats with Internet that act as gateways (a fix below) |
| `dir_churn` | 0.2 | 0.5 | 1.0 | ASSUME | directory entries that change per boat per day (home gateways, decision 7) |
| `dir_entry_bytes` | 100 | 150 | 250 | ASSUME | bytes per directory change |
| `dir_entries` | 0 | 0 | 0 | DESIGN | 0: every change worldwide to every Station; n: only n needed entries (50 in the fix) |
| `overhead_scale`, `per_kib_scale` | 1 | 1 | 1 | MEAS-SIM | multipliers on the session times below, for on air against simulator (0.7 and 1.5 in the sensitivity table) |

The HF network research is oceanmail-research `hf-network-architecture-2026-12-06/HF-NETWORK-AND-SHORE-STATION-RESEARCH.md`.

**Session time (MEAS-SIM, fitted).** The channel time of one OCP session is fitted as a fixed part plus a part per KiB, by least squares over the OCP 0.1 C4 runs of small, medium and burst20 mail (4 seeds each, 0 late blocks) in oceanmail-research `transport-measurement-2026-12-04/s0-results-ocp-2026-12/matrix-summary.csv`:

| Level | fixed, s | per KiB, s | source |
|---|---|---|---|
| `good` (15 dB) | 72.6 | 1.47 | fitted |
| `moderate` (8 dB) | 51.7 | 4.83 | fitted |
| `poor` (3 dB) | 75.0 | 14.04 | fitted |
| `tier01` (0 dB) | 86.3 | 16.15 | `poor` times 1.15, the 0 dB to `poor` ratio of 2 KiB session times in ONE2MANY.md (MODEL) |

The 100 KiB attachment runs are left out: mail here is 2 to 10 KiB, and on `poor` the attachment took twice the burst's time per KiB. On `good` a small mail took longer than a medium one (Mercury's speed steps), so the `good` fit is rough.

**Other measured values.** A presence or `CQFRAME` is 3.7 s of air (ONE2MANY.md section 1). A join with an active query costs about 255 s at 40 Stations, about 6.4 s per member (REPORT.md, MODEL).

**Ocean areas (ASSUME).** Caribbean and West Atlantic 28 %, Mediterranean 22 %, Northeast Pacific 12 %, South Pacific 10 %, Southeast Asia and Australia 10 %, North Atlantic and Europe coast 8 %, Indian Ocean and Red Sea 6 %, South Atlantic 4 %. This is a guess at where cruising boats are, uneven on purpose; no survey was used. Each area has a rough centre, and areas closer than `reuse_km` count as one interference region.

## How it is calculated

For each ocean area and fleet size:

- Boats without Internet are the HF Stations. They form groups of 20 (decision 17).
- Channel time per message = fixed part ÷ messages per session + size × per-KiB part, averaged over the signal mix.
- HF hops per message = direct share × 1 + relayed share × copies × hops. Gateway sessions per message = direct share + relayed share × copies.
- One channel gives `usable_hours` × `utilisation` × (1 − control cap) of mail time a day.
- **Mail airtime:** one group's mail against its one channel.
- **Control airtime:** presence (group × 3.7 s ÷ period) and joins (joins a day × 6.4 s × group) against the cap.
- **Largest fleet:** the script scans upward (10 boats at a time to 10,000, then 0.5 % at a time) and stops at the first fleet where something runs out. Need does not only rise with the fleet: each new group makes the groups smaller, so control airtime drops a little each time one opens.
- **Calling channels:** groups in the interference region against the channel catalog.
- **Legal channels:** mail channel-equivalents in the region against the catalog.
- **Gateways:** gateway session time in the area against its gateways. A gateway is one transceiver and serves one session at a time.
- **Directory updates:** directory channel-equivalents in the region against the catalog. The changes ride in sessions already open, at the per-KiB time only.
- The "channels needed" column counts one channel per group, or more where a group's mail and directory traffic fill more than one.

## What runs out first

Worst area, ratio of need to what is there. From `RESULTS.md`:

| Fleet | low | mid | high |
|---|---|---|---|
| 100 | control airtime 0.14 (OK) | control airtime 0.47 (OK) | mail airtime 16 |
| 1,000 | control airtime 0.51 (OK) | control airtime 0.85 (OK) | gateways 64 |
| 5,000 | control airtime 0.51 (OK) | directory updates 5.8 | gateways 318 |
| 10,000 | control airtime 0.51 (OK) | directory updates 23 | directory updates 1,255 |
| 20,000 | directory updates 1.46 | directory updates 92 | directory updates 5,020 |
| 50,000 | directory updates 9.1 | directory updates 577 | directory updates 31,372 |
| 100,000 | directory updates 37 | directory updates 2,308 | directory updates 125,489 |

Largest fleet with nothing run out: low 16,000, mid 1,300, high none. Every ratio for every case and fleet size is in `RESULTS.md`.

## Interference and channel reuse

HF crosses oceans, so a channel in use in the Caribbean may not be free in the Mediterranean. The model treats ocean areas whose centres are closer than `reuse_km` as one region that shares the catalog. At 6,000 km the worst region is the North Atlantic with the Caribbean and the Mediterranean, 58 % of the fleet. With the needed-only directory, the channels needed at 10,000 boats go from 60 (reuse at 4,000 km) to 149 (10,000 km). Nobody has measured the real reuse distance; it depends on band and hour. A VOACAP run per band, hour and pair of areas (HF network research section 11) would give a first figure without a radio.

## Fixes, compared (mid case)

| Fix | largest fleet | channels needed at 10,000 | at 50,000 | first to run out at 50,000 |
|---|---|---|---|---|
| none | 1,300 | 759 | 17,648 | directory updates (577) |
| more gateways (3 to 9 per area) | 2,000 | 759 | 17,648 | directory updates (577) |
| boats with Internet as gateways (2 % of them) | 2,000 | 759 | 17,648 | directory updates (577) |
| smaller messages (4 to 2 KiB) | 1,700 | 743 | 17,565 | directory updates (577) |
| better signal (each session one level up) | 1,700 | 407 | 9,188 | directory updates (298) |
| more channels (30 to 64) | 1,300 | 759 | 17,648 | directory updates (271) |
| fewer copies (2 to 1) | 1,600 | 740 | 17,552 | directory updates (577) |
| directory entries only where needed (50 per Station) | 1,300 | 117 | 581 | gateways (38) |
| all of these together | 5,400 | 117 | 581 | calling channels (9.1) |

How much each gains:

- **Needed-only directory** is the largest gain by far: 30 times fewer channels at 50,000 boats. It does not raise the largest fleet on its own, because gateways run out first at 1,300.
- **Gateways** (more shore gateways, or 2 % of boats with Internet acting as gateways) raise the largest fleet by about half, to 2,000, where control airtime and calling channels come next. Each further gateway transceiver takes about 50 boats without Internet. Whether a boat may serve others as a gateway is an open regulatory question (HF network research, owner answer 2).
- **Better signal** cuts the channel time per message by a quarter (a mid message from 68 s to 51 s) and the per-KiB time of directory traffic by half. It matters most where mail airtime or gateways bind.
- **Smaller messages** and **fewer copies** gain 31 % and 23 % in the largest fleet, through gateway and mail time.
- **More channels** (30 to 64) do not move the largest fleet in the mid case, because gateways bind first; they double how many groups a region can hold.
- **All together** reach about 5,400 boats. Then the calling channels run out: one channel per group of 20 cannot reach tens of thousands of boats in one interference region with any legal catalog considered here. Getting past that needs a change to how groups share channels, which this issue leaves out (ADR-032 decision 17, and the patent register check for any new channel method).

## What to measure next

One input at a time from its low to its high value, starting from the mid case with the needed-only directory (the full directory swamps every other input):

| Input | largest fleet at low / high value | channels needed at 10,000, low / high |
|---|---|---|
| `msgs_per_day` | 2,500 / 150 | 117 / 137 |
| `gateways_per_area` | 2,100 / 430 | 117 / 117 |
| `presence_period_s` | 1,300 / 140 | 117 / 117 |
| `offline_share` | 2,600 / 740 | 59 / 204 |
| `msg_kib` | 1,700 / 490 | 117 / 120 |
| `channels` | 1,300 / 710 | 117 / 117 |
| `reuse_km` | 1,300 / 1,300 | 60 / 149 |

The rest are in `RESULTS.md`. In order:

1. **Traffic per boat:** messages a day and their size. Ask the owner's expected users, or take a cruising mail service's published averages.
2. **Share of boats without Internet at sea** in each ocean area, and how fast Starlink is changing it.
3. **Gateway time per boat:** a gateway's usable hours and busy share on air. Only a real gateway can give it.
4. **The presence interval discovery needs at 20 Stations**, in the simulator (the grid REPORT.md tested 5 to 40).
5. **The reuse distance** per band and hour, with VOACAP.
6. **The legal catalog** (research 3.1, OPEN).

## What the model leaves out

- Peak hours. Every load is a daily mean; if boats call mostly at one time of day, the peak needs more (2 to 3 times is a guess).
- Each area is one HF region: every Station in it is assumed to hear every other on some band.
- Emergency, broadcasts, and the cost of finding a Station: an unanswered call cost about 65 s and 215 s in two simulator tests (ADR-032), and the scan test (station #873) found an addressed `CALL` heard within its limit only 70 to 90 % of the time.
- Gateways join groups over the Internet (decision 17), so they are not counted in them. Groups are as even as they can be: the Stations of an area split into the fewest groups of at most 20.
- Each Station gets its own copy of each directory change, in its own sessions. If a change were sent once per group on the group's channel, the directory load would be about 20 times smaller, but it would still grow with the square of the fleet.
- Session times come from the simulator at four fixed signal levels. `overhead_scale` and `per_kib_scale` show what a 0.7 to 1.5 times error does: each moves the largest fleet by about 1.5 times.

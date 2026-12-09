# OceanMail compatibility table

Rules: ADR-021. One row per release of any component. A component release updates this table in the same change set.

## Components

| Date | Station | Desktop | Server | Notes |
|---|---|---|---|---|
| 2026-12-07 | 0.2.0 | 0.3.6 | 0.2.0 (unreleased code) | Baseline when ADR-021 was adopted; no BUILD numbers yet. Desktop talks to Station LAN API on loopback/lab only. |

## Protocols and formats

| Spec | Current | Implemented by | Notes |
|---|---|---|---|
| OCP (OceanMail Custody Protocol) | 0.2 (prototype) | station 0.2.0: crate `oceanmail-ocp` 0.1.0 (`ocp/`), the `oceanmail-ocp station` service in the mail path; lab `lab/s0-sim/ocp.py` (wire-compatible) | 0.2 adds the two-way exchange (both sides offer and want in one call) and receiver PROGRESS, negotiated in HELLO; a 0.1 peer gets a 0.1 session ([station #84](https://github.com/OceanMail/oceanmail-station/pull/84)). OCP has been the Station mail path since 2026-12-08 ([station #93](https://github.com/OceanMail/oceanmail-station/pull/93)). Prototype: laboratory/no-radio evidence only. |
| Station LAN API (`docs/STATION_STATUS_API.md` in station) | unversioned → 0.1.0 at next change | station 0.2.0; desktop 0.3.6 (lab adapter) | |
| Mail transport in use | OCP over Mercury | station 0.2.0 | HERMES/UUCP dropped as a direction 2026-12-07 and removed from the Station 2026-12-08 ([station #94](https://github.com/OceanMail/oceanmail-station/pull/94)). |

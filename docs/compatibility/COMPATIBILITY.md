# OceanMail compatibility table

Rules: ADR-021. One row per release of any component. A component release updates this table in the same change set.

## Components

| Date | Station | Desktop | Server | Notes |
|---|---|---|---|---|
| 2026-12-07 | 0.2.0 | 0.3.6 | 0.2.0 (unreleased code) | Baseline when ADR-021 was adopted; no BUILD numbers yet. Desktop talks to Station LAN API on loopback/lab only. |

## Protocols and formats

| Spec | Current | Implemented by | Notes |
|---|---|---|---|
| OCP (OceanMail Custody Protocol) | 0.1.0 (prototype) | station lab `lab/s0-sim/ocp.py` only | 0.2.0 planned: receiver progress record. Not in the Station daemon yet. |
| Station LAN API (`docs/STATION_STATUS_API.md` in station) | unversioned → 0.1.0 at next change | station 0.2.0; desktop 0.3.6 (lab adapter) | |
| Mail transport in use | HERMES/UUCP (being replaced by OCP) | station 0.2.0 | Dropped as a direction 2026-12-07; stays until OCP works. |

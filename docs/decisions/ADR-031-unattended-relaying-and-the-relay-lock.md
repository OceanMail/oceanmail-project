# ADR-031 — Unattended relaying is the goal, with a lock until it is cleared

Status: ACCEPTED (owner decision, 2026-12-29), except points marked *(proposed)*, which the owner has not ruled on.
Date: 2026-12-29
Authority: owner decision in the 2026-12-29 discussion of automatic relaying.
Builds on: [ADR-004](ADR-004-station-store-transport-grid-control.md) (relay modes), [ADR-012](ADR-012-station-radio-profiles-and-shared-radio-use.md) (shared radio use), [ADR-025](ADR-025-ocp-scope-rf-only-and-encrypted-gateway-server-leg.md) (Internet leg).
Amends: [ADR-030](ADR-030-oceanmail-emergency-separate-app.md) decision 13 (forwarding is automatic), for radio forwards while the lock is on.

## Context

Relaying is meant to work with nobody at the Station. Our reading of the US rules finds no clear permission for that today: 47 CFR 80.179 lists the unattended transmissions that are allowed, and an automatic relay is not among them (see the [legality record](../research/one-to-many-transmission-legality-2026-12.md) and the [regulatory checklist](../../workstreams/regulatory-compliance.md), item 1). That is our research, not an answer from the FCC.

Analogy: build the car to drive itself, and fit a switch that makes the driver keep a hand on the wheel until the law allows otherwise.

## Decisions

1. **Stations are designed to operate completely unattended.** No part of the design may depend on a person being there.
2. **A relay lock covers the gap.** While permission is pending, or if it is refused, the lock is on and radio relaying needs a person. When permission is given, the lock comes off and the same software relays unattended.
3. **The Station has an Attended / Unattended setting.** Attended means a person is present and authorizes relays in advance.

   | Setting | Lock on | Lock off |
   | --- | --- | --- |
   | **Attended** | Relays automatically | Relays automatically |
   | **Unattended** | Holds each incoming message and asks: one tap on the screen relays it | Relays automatically |

4. **It covers normal mail and Emergency alike.** An Emergency alarm sounds at once in every case; only the radio relay waits.
5. **Internet hand-offs never wait.** The setting and the lock are about radio only.

## Details *(proposed)*

- One tap covers that message, including its retries. It is not asked for again.
- The lock is on by default, and is set by region, because the rules differ by country.
- OceanMail lifts the lock through signed policy. A boat cannot lift it itself.
- Attended ends by itself after a set time without anyone touching the Station, with a notice first, so that a forgotten setting does not leave an empty boat marked Attended.
- The Station records who set Attended or tapped, and when.

## Not decided

- Whether the lock also covers a Station's other automatic transmissions: answering a call, and calling with its own mail. The same US rule appears to apply to them.

## Consequences

- The relay decision takes the lock and the setting as inputs. Lifting the lock changes a policy value, not code.
- In Station issue #842, `confirm_first_forward` becomes this setting and lock, shared with normal mail.
- While the lock is on, an Unattended Station without Internet and with nobody to tap relays nothing.
- The lab and simulator run with the lock off.
- This ADR does not authorize on-air operation, and it does not claim that Attended relaying is cleared: the legality record rates an attended Emergency relay "unclear".

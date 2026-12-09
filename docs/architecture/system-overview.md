# OceanMail 0.2 System Overview

Status: CURRENT

OceanMail separates product/client behavior, persistent onboard communications, hosted service behavior, and operations into distinct components.

```text
Client/Desktop
  |-- direct Internet --------------------> Server
  |
  `-- local authenticated boundary ------> Station
                                            |
                                            |-- OCP over Mercury/other RF link -> other Stations
                                            |-- ordinary IP
                                            `-- accepted relay/gateway behavior
                                                       |
                                                       v
                                         gateway Station (OCP stops here)
                                                       |
                                                       |  encrypted standard Internet protocol
                                                       |  (protocol to be chosen; ADR-025)
                                                       v
                                                     Server
                                                       |
                                                       v
                                             external Internet mail/services
```

## Desktop/client

Uses Thunderbird as the Desktop implementation foundation. It owns user experience and client-side OceanMail semantics, not modem/radio internals. Standard SMTP/IMAP are reused where they represent normal local mail behavior; OceanMail-specific state uses Station/Server APIs/contracts.

## Station

Persistent headless edge service. It may continue communications work while clients are disconnected. It owns OceanMail policy/evidence metadata and Grid/control evolution while avoiding duplicate payload queues already authoritatively owned by Postfix, the OCP spool, Dovecot/mailbox storage, Mercury, or later store/transport components.

Current Station architecture distinguishes:

- **STORE / TRANSPORT** — durable holding/movement of accepted traffic and transport/receipt evidence.
- **GRID / CONTROL** — peer/Grid observations, relay/gateway policy, topology, telemetry/reputation inputs, OChat Grid behavior, maps/network state, and future selection/routing intelligence.

## Server

Hosted service/application boundary for accounts, authentication, hosted mailbox/service state, external Internet-mail handoff, service APIs/jobs, and server-authoritative policy/accounting/abuse/billing behavior.

## Infrastructure

Operational/deployment boundary. It may impose operational constraints but must surface conflicts rather than redefining application/product semantics.

## Communications foundation

Mercury is upstream-first. OCP (OceanMail Custody Protocol, [ADR-014](../decisions/ADR-014-thin-framing-custody-layer-on-mercury-arq.md), [ADR-025](../decisions/ADR-025-ocp-scope-rf-only-and-encrypted-gateway-server-leg.md)) carries mail items Station-to-Station over any RF link: HF through Mercury's ARQ today, other RF bearers later. The current no-radio baseline is standard mail + Postfix + the Station's OCP service over Mercury + remote Postfix/Dovecot/mailbox behavior. Real RF remains a later proof phase.

OCP stops at the gateway Station. A Station with Internet talks to the Server over a standard Internet protocol, never OCP, and that leg is always encrypted (ADR-023 mutual TLS is the baseline). Which protocol carries items to the Server is chosen when Server work resumes. OCP custody records end at the gateway; the gateway-to-Server hand-off needs its own evidence step (ADR-005).

History: until 2026-12-08 the baseline was Postfix + HERMES `uuxcomp` + Taylor UUCP + HERMES UUCP endpoints + Mercury; HERMES and Taylor UUCP were then removed from the Station.

## Deferred networking complexity

Direct gateway/service behavior comes first. Dynamic gateway selection follows when justified. Multi-hop Station-to-Station forwarding is not presumed; it requires field evidence and a deliberate decision.
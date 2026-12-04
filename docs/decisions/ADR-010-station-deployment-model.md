# ADR-010 — Station deployment model: mounted ARM Station first, standalone Station as the alternative

Status: ACCEPTED (owner decision 2026-12-04). Hardware qualification outstanding; the standalone package is deferred until the usable product works.
Date: 2026-12-04
Authority: owner's 2026-12-04 deployment-model decision.
Refines: the 2026-09-11 Station deployment decision in `DECISIONS.md` and
[`station-deployment-power-networking.md`](../specifications/station-deployment-power-networking.md). Consistent with ADR-003 (Client/Station/Server boundaries).

## Context

A vessel needs two things: something that owns the radio and keeps working when nobody is looking (the Station), and something people read and write mail on (the Client/Desktop). The open question was how the Station is physically delivered to boats, including whether a "companion" Station running on a user's laptop is needed next to a mounted one.

Analogy: the Station is the boat's post office, and the Desktop is the letterbox in each cabin. A post office belongs in one fixed place with the radio, not in someone's backpack.

## Decision

### 1. Primary deployment: a permanently mounted ARM Station

The expected deployment for roughly 90% of boats is a dedicated, permanently mounted, low-power ARM64 (aarch64) Station, wired to the radio and left running. It follows the existing Marine/owner hardware profile: passively cooled, crash-safe across routine hard power removal, durable storage, Ethernet/USB/Wi-Fi.

### 2. Clients run on the user's own devices

The OceanMail Client/Desktop runs on whatever the crew already carries: laptop, phone, tablet, or other device. Clients talk to their own Station over the local network under ADR-009's always-authenticated, always-encrypted Client↔Station rule. A Client is never itself a Station (ADR-003).

### 3. Alternative deployment: a standalone Station software package

For owners who cannot or will not mount dedicated hardware, OceanMail provides the same Station software as an installable package for a general-purpose machine the owner dedicates to the job: a spare x86-64 computer, a small server, or an existing Linux, Windows, or macOS machine.

It is the same Station, not a lighter product. It has the same responsibilities, the same STORE/TRANSPORT and GRID/CONTROL split (ADR-004), and the same evidence rules (ADR-005). Expectations the owner takes on with this choice: the machine must stay on and attached to the radio while it is meant to be reachable, and the power-loss and low-power guarantees of the mounted profile are only as good as the host they install on.

### 4. No companion laptop Station

There is no separate "companion" or "laptop" Station role that runs beside a mounted Station. A boat has one Station. Rejected because it adds a second post office on the same boat with no service a mounted Station plus Clients does not already provide, and it would raise hard questions (which one owns the radio, which one holds the authoritative queue, which one's evidence counts) for no user benefit.

## Platform reality: what "standalone on Windows/macOS" depends on

Today's Station mail path is Linux-only: Postfix, Taylor UUCP, and the HERMES C glue between them are Unix/Linux software. The Rust Station core and Mercury itself are more portable (Mercury's upstream README lists Linux, Windows, and macOS builds).

So the standalone package lands in two steps of different difficulty:

- **Linux standalone (including a spare x86-64 box):** same software as the mounted Station, different CPU architecture. Packaging work, no architecture change.
- **Windows/macOS standalone:** depends on the transport decision now being measured. Two routes exist:
  1. *Wrapper:* ship the Linux Station inside a managed Linux VM/container on the host. Works with the current stack; costs RAM, USB/audio passthrough to the radio, and an extra layer to support.
  2. *Native:* only realistic if the Linux-only pieces (UUCP and the HERMES mail glue) are replaced by a transport that runs natively. Candidates under measurement include NNCP (Go) and a revived BEMPIC (its reference code is Rust); neither is selected.

## Sequencing (owner decision 2026-12-04)

The standalone package, on any OS, waits. A usable product comes first: the mounted hardware Station, the Desktop, the gateway, and the Server must work end to end before the standalone package is designed or built. Analogy: build one working boat before offering a kit version of it.

The standalone package stays the accepted alternative, so Station work should not make it harder (no needless hardware lock-in), but no standalone-specific work is scheduled now. When it is picked up, Linux comes first; Windows/macOS follows the transport decision.

## Consequences

- ARM64 is the first-class Station build and test target; x86-64 Linux is a second supported build target (it is already the permanent-gateway profile).
- Station work must not assume a laptop that comes and goes; the Station is an always-on appliance (mounted) or a dedicated host (standalone).
- Client/Desktop portability across laptop/phone/tablet stays a Client concern and does not pull Station duties into the Client.
- The transport measurement plan must record portability (which platforms each candidate runs on natively) as a scored input, because it decides the cost of Windows/macOS standalone.
- Nothing here authorizes physical-radio operation, selects a frequency allocation, or freezes a hardware SKU.

## Open items

- Qualify one ARM64 reference board (existing open work).
- Deferred until the usable product exists: standalone package format and host requirements (Linux first, then Windows/macOS per the transport decision).

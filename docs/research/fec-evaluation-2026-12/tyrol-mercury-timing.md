# Mercury modem timing: call setup, turnaround, busy channel, collisions

**From:** Tyrol. **For:** Primary (order on squad-ops #1, 22:17Z). Read-only research.

**Source:** Rhizomatica/mercury at `2433fa0` (tag v1.9.27, the OceanMail pin from research #13), cross-checked against `HEAD` `b1f4501f` (2026-12-11). Files: `datalink_arq/arq_protocol.[ch]`, `arq_fsm.c`, `carousel.c`, `datalink_broadcast/bcast_modes.h`, `bcast_file.c`; docs `CAROUSEL-ARQ.md`, `TNC.md`, `JNOS.md`, `RELEASE-1.9.26/27.md`, `mercury.ini.example`.

**Evidence labels:** **[code]** read in source at the pin. **[doc]** stated in Mercury's docs or release notes (their numbers come from their sim, Go harness or on-air logs). **[inferred]** my reading of the code, not run. Nothing here was run on a modem, and nothing is RF evidence. I could not see `lab/s0-sim/` (OceanMail repos are outside this session), so the S0 parameters below are named by intent, not by the harness's actual flag names.

**Scope caveat:** v1.9.27 is the carousel-only ARQ. `docs/ARQ.md`'s mode-timing table, DATA/ACK frames, keepalives and the 10-retry data loop describe the old stop-and-wait plane and no longer apply. Don't size anything from that table.

## 1. Call setup time

Defaults: `RETRIES` 4 (5 CALLs), 2 fast CALLs, `arq:call_mfsk500 = true`, `arq:call_max_s = 300`, BW2300 or BW2750.

**Carriers and intervals** [code: `arq_call_carrier`, `call_interval_s`, `arq_mode_table`]:
- CALL/ACCEPT frames are 14 bytes. DATAC16 takes 3.74 s on air. The 1 kHz MFSK floor takes 13.5 s and the 500 Hz MFSK takes 27 s (26.2 s of signal).
- The next CALL is due one call interval after the last CALL's PTT-OFF. The interval belongs to the carrier the ACCEPT may come back on: DATAC16 8.0 s, MFSK floor 24 s (13.5 + 10.5), 500 Hz MFSK 37.5 s.
- After a repeat on DATAC16, the interval is the floor's 24 s, because the callee answers a control-mode repeat on the floor.
- One side of each callsign pair adds a fixed 2 s stagger to every retry (`arq:retry_stagger_ms`, rank from `strcmp` of the two callsigns).

**CALL schedule from CONNECT** [doc: `JNOS.md`; matches my arithmetic from the code]:

| # | Carrier | Keyed (s) | Its ACCEPT ends by (s) |
|---|---|---|---|
| 1 | DATAC16 | 0 – 3.7 | ~8 |
| 2 | DATAC16 | ~12 – 15.5 | ~20 |
| 3 | 1 kHz MFSK floor | ~40 – 53 | ~68 |
| 4 | 500 Hz MFSK | ~77 – 104 | ~133 |
| 5 | 500 Hz MFSK | ~141 – 168 | ~196 |
| — | gives up | ~206 | `DISCONNECTED`/failed to host |

- With BW500, or with `call_mfsk500` off, CALLs 3 to 5 alternate the floor and DATAC16 instead [code].
- `RETRIES N` above 4 adds fast CALLs (N/2, at most 4). Each extra one pushes the first MFSK CALL back by about 28 s [code/doc]. `call_max_s` stops new CALLs at 300 s whatever `RETRIES` says [code].

**Time to CONNECTED, typical** [doc unless marked]:
- **Clean, first CALL answered:** about 8 s. Measured in the Go harness: "transfers connect in 8 s", GUI 8.5 s (RELEASE-1.9.23). The caller is CONNECTED when it decodes the ACCEPT. The callee becomes CONNECTED only when the caller's first carousel frame arrives, one round later [code: `fsm_calling` RX_ACCEPT, `car_connect_callee`].
- **First CALL lost:** about 20 s [inferred from the schedule].
- **Needs the 1 kHz floor:** about 68–71 s ("a connect that needs the MFSK floor takes about 71 s", RELEASE-1.9.26).
- **Cross-bandwidth (BW2750↔BW500) down to about −13 dB:** 51–78 s (RELEASE-1.9.22/23).
- **Deep floor only:** about 133 s (CALL 4) or about 196 s (CALL 5).
- **Callee side:** the ACCEPT goes out one channel guard (700 ms) after the CALL decodes. A CALL decoded later than its decode bound (1 s OFDM, 4.5 s MFSK) is not answered (`call_too_late`). The callee retries the ACCEPT 4 times. It then holds the host with PENDING for up to 90 s for a late connect (`ARQ_ACCEPT_FALLBACK_HOLD_MS`) [code].
- **Encryption on** (off by default) adds one exchange: a few seconds on a good channel, about 50 s at the MFSK floor [doc].

**Host-side connect timeout:**
- Mercury's own guidance (JNOS.md): 80 s covers the fast CALLs and the 1 kHz floor. 180 s reaches the first 500 Hz CALL's answer. 210 s covers both 500 Hz CALLs.
- A host timeout shorter than about 70 s never sees a floor connect.

## 2. ARQ turnaround (carousel)

There are no per-frame ACKs. The receiver polls and the sender answers with one keydown of up to N bursts [code/doc].

**Guards** [code: `arq_protocol.h`]:
- Channel guard 700 ms after decode. It is armed about 200 ms before the sender's PTT-OFF, so about 500 ms of clear air remains, and the radio needs about 340 ms for TX→RX.
- ISS post-poll guard: 900 ms.
- Poll to first burst in the same keydown: 300 ms.
- Bursts within a round are 100 ms apart (200 ms on QAM16C2).
- Head 110 ms (+0.64 s NAV header below 0 dB), tail 200 ms.

**Per-round fixed cost:**
- About 6.3 s plus the bursts (`ROUND_OVERHEAD_MS` = 4400 + 700 + 900 + 110 + 200).
- The poll is DATAC16 (3.30 s) or, when the peer hears this station at 3 dB or better, PSKC (1.42 s) [code].
- At the floor, the fixed cost is the pattern (0.64 s) plus the guards, and each round is one 13.5 s or 27 s frame.

**Round size:** at most 30 s of airtime per keydown (`MAX_KEYDOWN_MS`) [code]. Payload per burst by rung (BW2300):

| Rung | Mode | Bytes per burst | Burst time |
|---|---|---|---|
| floor | 1 kHz MFSK | 98 | 13.5 s |
| 1 | MFSK2K | 98 | 6.56 s |
| 2 | PSK3 | 133 | 3.86 s |
| 3 | DATAC3 | 126 | 3.8 s |
| — | DATAC1 | 510 | 4.8 s |
| — | DATAC17 | 1184 | 5.9 s |
| — | QAM16C2 | 1183 | 3.3 s |

**Turn (direction swap):**
- The receiver takes the floor with a HANDOVER poll.
- With both sides holding data, it swaps at the first block-completing round after 30 s, and after 45 s at the latest [code: `TURN_QUANTUM_MS`, `TURN_CAP_MS`].
- So a two-way exchange alternates in 30–45 s turns.

**Re-poll and loss handling** [code]:
- A round that never came is re-polled 1 s after its window closes.
- A dead rung is re-probed after 60 s, doubling up to 8 min.
- An idle session polls every 3 s, doubling up to 60 s.

**Lost peer** [code]:
- After 150 s with nothing heard (`silence_fallback_s`, range 110–600), control drops to the MFSK floor. The receiver falls back to the floor at 60% of that, 90 s.
- The lost-peer watchdog ends the session at about 240 s.
- DISCONNECT: 2 retries; the drain timeout is 45 s.

**Measured end to end:** 8 KB one way including the connect: 53 s clean, 118 s at AWGN 10 dB, 135 s at 4 dB, 126 s on ITU moderate at 12 dB [doc: CAROUSEL-ARQ.md, one run each, indicative].

## 3. Busy channel and collisions

**What "busy" means to Mercury** [code/doc]:
- Inside ARQ, busy means one of this station's decoders holds sync on a burst, or a NAV header or caught preamble reserved the channel.
- The energy busy detector (`[channel] busy_detect`) is **off by default** and is never used inside a session. When on, it only sends `BUSY ON` / `BUSY OFF` to the host and holds beacons.
- No on-air "busy" reply exists. A busy callee simply does not answer.

**Caller listen-before-talk** [code: `call_must_wait`]:
- A due CALL waits while a decoder is on an arriving frame, in 500 ms steps, then 5 s past that frame's end so an ACCEPT can decode first.
- It waits at most one floor frame plus its decode (about 19 s), then keys anyway.
- A signal it can't sync on does not hold it.

**Rival hold** [code: `call_held_for_rival`, `arq_protocol_rival_heard`]:
- A caller that decodes proof its target is taking another caller holds its CALLs. Proof is a connect frame not addressed to the caller: the target's own CALL or ACCEPT, an ACCEPT to it, or a third station's first CALL to it.
- The hold lasts until 180 s after the last proof, plus 0–30 s spread drawn per call, and ends 600 s into the call at most.
- No retry slot is spent while held, but `call_max_s` keeps running. With the default 300 s, a held call often ends with few or no CALLs sent, and the host must redial [doc: TNC.md says so].
- Session frames are CRC-seeded, not connect frames, so they never renew the hold. Only the connect exchange does.

**Callee already busy** [code]:
- In ACCEPTING, another station's CALL is logged "CALL from X while answering Y: ignored".
- In CONNECTED, another station's CALL is ignored. Only the current peer's CALL ends the session (peer re-call).
- So the second caller gets silence and walks its whole rotation (DATAC16 → floor → 500 Hz MFSK). If it can't hear the session, its 13.5 s and 27 s CALLs key over it. That is the hidden-station case the 1.9.27 fix (#677) only covers when the caller *can* decode the exchange.

**Inside a session** [doc/code]:
- Peer-to-peer keying is slotted. The callee keys only in its slots, which the caller keeps clear of without carrier sense.
- Below 0 dB every keydown starts with a NAV header (2–32 s classes, detectable to about −14 dB SNR3k). A reservation holds at most one keydown plus guard (30.7 s).
- A live signal (decoder sync, or the busy detector if on) holds the station as long as it lasts: "Mercury does not key over a signal it senses, only into a gap of one."
- Mercury's sim reports 0 collisions in all carousel runs, against 35–164 per 20 runs for the old stop-and-wait plane.
- That is between the two peers only. A third station that hears neither is not protected.

**Two stations calling each other at once (crossed CALLs)** [code; outcome inferred]:
- `fsm_calling` has no `RX_CALL` case, so a station in CALLING drops a CALL addressed to it. Its decoder sync on that CALL only delays its own next CALL (`call_must_wait`).
- A's CALL to B is also not a "rival" proof for A, because it is addressed to A.
- Both stations walk their rotations with neither answering. The 2 s stagger puts one about 8 s ahead by the end. Each gives up at about 206 s, and both CONNECTs fail.
- They are answered only if one returns to LISTENING while the other still has a CALL left. With identical defaults that doesn't happen.
- Not run: needs an S0 or Mercury-sim check before we rely on it.

**Two callers, one callee, same moment** [inferred]:
- Two DATAC16 CALLs overlapping at the callee are most likely both lost. Whether OFDM capture lets the stronger one decode at a large SNR difference is **unconfirmed**.
- Callers on the same callsign pair rank and same defaults retry in lockstep, so they can collide repeatedly.
- They separate only through jitter, through one hearing the other's CALL (then rival hold), or when the callee answers one (the other then hears that ACCEPT and holds, or doesn't hear it if hidden).

## 4. Proposed S0 parameters

**4a. Call length (call-cost scenario)**
- **Mercury config:** pin v1.9.27 defaults: BW2300, `RETRIES` 4, `call_mfsk500` on, `call_max_s` 300, encryption off. Add one arm with BW500 at both ends.
- **Station CONNECT timeout per attempt:** **210 s** (covers CALL 5's answer at about 196 s plus margin). Add an 80 s arm to show the cost of skipping the 500 Hz CALLs. Don't go below 75 s.
- **Expected-time buckets for the summary table:**
  - ≤ 12 s: first CALL
  - ≤ 25 s: second DATAC16 CALL
  - ≤ 75 s: 1 kHz floor
  - ≤ 140 s: first 500 Hz CALL
  - ≤ 200 s: second 500 Hz CALL
  - fail at about 206 s
- **Channel sweep:** SNR3k of +10, +3, 0, −5, −9, −11, −13, −15 dB on AWGN. Add CCIR/ITU moderate fading at −5, −9 and −13. Use at least 20 seeds per cell; Mercury's own connect sim uses 20–60.
- **Metrics:**
  - connect time from CONNECT to CONNECTED, at both ends (the callee is one round later)
  - which CALL number connected
  - miss rate
  - airtime keyed by the caller while calling
- **Session budget:** an OCP window must reserve the connect. Use about 210 s worst case before the first byte, and 8 s typical on a good path.

**4b. Two Stations calling at once (contention scenario)**

Arm C1, two boats → one shore Station:
- **Start offsets:** 0, 1.5, 4 and 12 s. These sit below and above a sync time (about 1.5 s), one DATAC16 frame (3.74 s) and one call interval.
- **Audibility:**
  - (i) the boats hear each other
  - (ii) hidden: the boats can't hear each other but both reach the shore
  - (iii) asymmetric: one boat hears the other but not the reverse
- **Payload:** 2 kB and 8 kB each way per session.
- **Settings:** `call_max_s` 300 (default) and 0 (no cap; the 600 s rival ceiling still applies).
- **Window:** 30 min, with each boat's host redialing after a failed CONNECT after a 30 s pause. Redial behaviour is ours to set; Mercury leaves it to the host.
- **Metrics:**
  - time until both boats are served
  - CONNECT attempts per boat
  - CALLs keyed during the other boat's session
  - overlapping keydowns at the shore (Mercury's `utils/onair_logs.py` logic)
  - bytes intact
  - rival-hold time logged (`CALL held:` / `CALL resumes:`)
- **Expect:**
  - In (i), the second boat holds about 180–210 s, then may time out at 300 s with no CALL sent. Watch for a failed attempt that needs a redial.
  - In (ii), the loser keys floor CALLs over the session. Watch for winner-session rounds lost.

Arm C2, crossed CALLs (Station A calls B while B calls A, both listening):
- **Start offsets:** 0, 2 and 8 s.
- **Metrics:** whether either connects, and time to connect.
- **Expect:** both fail at about 206 s (§3, inferred). If confirmed, the Station needs its own rule, such as "don't call a peer whose CALL we just decoded; answer it", or a callsign-ranked backoff.

**Pass bars for a first report:** report numbers only, no pass/fail. Mercury's behaviour here is upstream's, and our job is to size OCP windows and Station redial rules around it.

## 5. The 41-byte "Mercury frame" check

**Result: not confirmed as stated. 41 bytes is the broadcast *symbol* size, not the frame size.** [code: `bcast_modes.h`, `bcast_file.c` at the pin; unchanged at HEAD]

- `BCAST_SYMBOL_SIZE_MIN = 41`. It is a fixed RaptorQ symbol size T, chosen as the largest T whose symbol plus 12 bytes of overhead fits a DATAC4 frame (54 B). DATAC4 is then the most robust rung that carries one whole symbol.
- A broadcast frame is the configured mode's whole frame: 1 header + 8 config + 3 tag = 12 bytes, then floor((frame − 12) / 41) consecutive 41-byte symbols. For example:

  | Mode | Frame | Symbols |
  |---|---|---|
  | DATAC4 | 54 B | 1 (1 B unused) |
  | DATAC3 | 126 B | 2 |
  | DATAC1 | 510 B | 12 |
  | DATAC17 | 1184 B | 28 |

  DATAC15 (30 B) and DATAC16 (14 B) can't carry broadcast at all.
- **This is Mercury's built-in file carousel (`bcast_file.c`).** Port 8100 KISS `CMD_MODEM_FRAME` transmits whatever one-modem-frame payload the client hands it, and that payload must be exactly the mode's frame size. An OCP Station sending its own frames there is bound by the mode's frame size (54/126/510/… B), not by 41 [doc: BROADCAST-WIRE-FORMAT.md §1].
- **Drift confirmed:** Mercury's own `BROADCAST-WIRE-FORMAT.md` §3 still says `T = frame_size − 12` and that a receiver MUST check it. `bcast_file.c` instead requires T = 41 and ignores frames with any other T. So hermes-broadcast `broadcast_daemon` frames (T = frame − 12, e.g. 42 on DATAC4) and Mercury's file carousel don't decode each other on any mode. This matches Helios's B1 concern, now from source.
- **Effect on my FEC notes (`fec-eval.md` item 3):**
  - "Shard = one 41-byte Mercury frame (11-byte header + T = 30)" rested on the wrong reading.
  - A shard should be sized from the chosen broadcast mode's frame minus our own header. At DATAC4 that is 54 − header. At DATAC3 it is 126 − header, or two shards per frame.
  - The RS-vs-RaptorQ verdict doesn't change. The per-frame overhead percentages and the frame counts in its 300 bit/s table need redoing against the real mode frame. I flagged it there as unverified, and it is now refuted.

## 6. Open items

- Run arms C1 and C2 in S0, or in Mercury's own `tests/sim` with two callers, before we rely on §3's inferred outcomes.
- OFDM capture of overlapping DATAC16 CALLs is unknown.
- Mercury's docs disagree with Mercury's code on broadcast T. We file nothing upstream, because no messages go outside the project. Recorded here for #97.

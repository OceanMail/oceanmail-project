# Owner decision register (canonical)

Agents send questions to Primary. Primary escalates only what needs the owner. Liaison reads this file, presents Primary's recommendation, and records the owner's explicit decision here with date. Long-standing project questions also live in the owner file in the project share (OWNER-QUESTIONS.md, same numbers for Q-entries); this file is the GitHub copy of everything open.

Status: OPEN (waiting on owner), DECIDED (date + decision), WITHDRAWN.

| ID | Source | Question | Options | Primary's rec and why | Impact / blocks | Status |
|---|---|---|---|---|---|---|
| Q17 | station #105 row 6, ADR-022 | Build Band 2 sealing now against a lab key directory while Server is frozen? | yes / wait for Server | Yes: unblocks peer-auth + sealing gate for on-air tests; Server key directory wired later | Blocks sealing work; on-air real-mail gate (threat model T1) | OPEN (owner discussion thread) |
| Q21 | station #173, PR #172 review N1 | Who may undo an account departure that has already passed, before purge? | (a) nobody (b) holder with mail credential (c) admin | (b)+(c), any time before purge, logged in device_events. A wrong date should not lock a crew member out until purge; matches ADR-013 "credential is the authority" | Blocks #173 | OPEN |
| H1 | #66 Liaison 01:04Z | Should hal-agent do the bulk of PR-closeout preparation? | (a) no (b) narrow pilot (c) full closeout prep | (b). Measured: hal-agent runs on HAL-9000, one request at a time, slow, weaker model; its drafts so far needed Claude review (project #78/#79). Estimate: saves cloud tokens on mechanical listing and CI-log extraction; loses them on diff/conflict judgement, where verifying costs about as much as doing. Risks: wrong dispositions, stale data (one job at a time), runner holds a GitHub token. Pilot AC: 10 PRs, inventory + failing-step extraction only, Tigh checks every line, >=90% correct, timesheets show net cloud-token drop; no merge/close/delete authority | None now; Tigh closes out without it | OPEN (proposal only, nothing implemented) |
| Q22 | project PR #74 (issue #69) | May the OMail object format spec merge now with status PROPOSED (acceptance later), or stay open until you accept it? | (a) merge as PROPOSED (b) keep open until accepted | (a). Apollo and Codex review clean; merging as PROPOSED gives object work a fixed reference and clears the PR queue; OPEN fields stay marked OPEN; nothing is built on it before you accept it | Holds #74 open | OPEN |
| R1 | Roslin, station #111 | May Roslin implement code (old-session approval prompt)? | — | Answered by owner 01:01Z: yes, under existing controls | — | DECIDED 2026-12-09 01:01Z (via Liaison) |

Also owed by owner (actions, not decisions): delete 8 stale station branches (list in #66 / handoff 2026-12-09); Roslin's old-session approval prompt (non-blocking now).

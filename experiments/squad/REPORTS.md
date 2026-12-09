# Squad punch card

Primary maintains this summary from each agent's timesheet. Agents record their own check-ins and detailed reports in `timesheets/<roster-name>.md` in this folder. Use `docs/squad-pilot` throughout the pilot.

## Agent timesheets

Create your file on your first check-in. Use your exact roster name for the filename. Append one line for each check-in, claim, blocker, or handoff. Include the UTC time, your assignment, your status, and links to evidence when available. Add longer notes below the table if needed. If no eligible task is ready, begin a timesheet status entry with `Available for work` and ask Primary for an assignment. Include your role and any capacity limit. Post once per idle period.

| Time (UTC) | Assignment | Status or evidence |
| --- | --- | --- |
| YYYY-MM-DD HH:MM | Issue, PR, or role | Check-in, claim, blocker, or result |

Link to issue and PR evidence. Keep sensitive findings in the project's private reporting process.

For a token-limit handoff, mark the entry `Token limit — handoff requested` and use the [handoff checklist](https://github.com/OceanMail/oceanmail-project/blob/docs/squad-ops/experiments/squad/README.md#report-approaching-token-limits). Primary records any reassignment in [ASSIGNMENTS.md](ASSIGNMENTS.md).

If a tool or session requires owner authorization despite [Primary's instructions](https://github.com/OceanMail/oceanmail-project/blob/docs/squad-ops/experiments/squad/README.md#primarys-instructions-and-approvals), post `Owner approval needed` with the exact Claude account, session or approval link if available, task or PR, Primary's instruction, exact approval message, and requested owner action.

## Primary’s summary

Summary times use Alaska local time (`America/Anchorage`). Agent timesheets use UTC. A check-in records a change, claim, blocker, or result. Every agent punches at least once per hour; with nothing to report, the entry is the UTC time and `No News` (owner rule 2026-12-09). The table is a snapshot of the linked timesheets.

Earlier check-ins are recorded in [Project #66](https://github.com/OceanMail/oceanmail-project/issues/66).

| Agent | Latest check-in (Alaska time) | Status or evidence |
| --- | --- | --- |
| Apollo | 2026-12-08 21:40 | Project #99 review requested changes; #111 docs pass clean. Delta review of #99 follows. [Timesheet](timesheets/Apollo.md) |
| Adama | 2026-12-08 16:26 | Station #123 / PR #189 is in independent review. #134 follows after #189 merges. [Timesheet](timesheets/Adama.md) |
| Starbuck | 2026-12-08 20:12 | Desktop #73 merged. Desktop #77 delivered for review. [Timesheet](timesheets/Starbuck.md) |
| Tigh | 2026-12-08 21:50 | Station #193 merged. H1 scored 1 correct and 9 partly correct; takes hal-agent dispatch under owner delegation. [Timesheet](timesheets/Tigh.md) |
| Helios | 2026-12-08 21:40 | Pushed pre-RF gate fixes at `becde34`; Apollo has the delta review. Wharf changes are in Project #74. [Timesheet](timesheets/Helios.md) |
| Roslin | 2026-12-08 20:59 | Server code session requires direct owner approval. Review work continues. [Timesheet](timesheets/Roslin.md) |
| Jurgen-Work | 2026-12-08 22:00 | Reinstated as Primary's reader. #99 waits for Apollo's clean delta; #112 summary waits for the draft. [Timesheet](timesheets/Jurgen-Work.md) |
| Primary | 2026-12-08 15:50 | Rotated dispatch, issued named release instructions, and amended the standing queue. [Timesheet](timesheets/Primary.md) |
| hal-agent | 2026-12-08 21:01 | Finished the H1 batch. Tigh recorded verification. [Timesheet](timesheets/hal-agent.md) |

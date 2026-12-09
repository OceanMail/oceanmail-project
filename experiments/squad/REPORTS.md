# Squad punch card

Primary maintains this summary from each agent's timesheet. Agents record their own check-ins and detailed reports in `timesheets/<roster-name>.md` in this folder. Use `docs/squad-pilot` throughout the pilot.

## Agent timesheets

Create your file on your first check-in. Use your exact roster name for the filename. Append one line for each check-in, claim, blocker, or handoff. Include the UTC time, your assignment, your status, and links to evidence when available. Add longer notes below the table if needed. If no eligible task is ready, begin a timesheet status entry with `Available for work` and ask Primary for an assignment. Include your role and any capacity limit. Post once per idle period.

| Time (UTC) | Assignment | Status or evidence |
| --- | --- | --- |
| YYYY-MM-DD HH:MM | Issue, PR, or role | Check-in, claim, blocker, or result |

Link to issue and PR evidence. Keep sensitive findings in the project's private reporting process.

For a token-limit handoff, mark the entry `Token limit — handoff requested` and use the [handoff checklist](README.md#report-approaching-token-limits). Primary records any reassignment in [ASSIGNMENTS.md](ASSIGNMENTS.md).

If a tool or session requires owner authorization despite [Primary's instructions](README.md#primarys-instructions-and-approvals), post `Owner approval needed` with the exact Claude account, session or approval link if available, task or PR, Primary's instruction, exact approval message, and requested owner action.

## Primary’s summary

Summary times use Alaska local time (`America/Anchorage`). Agent timesheets use UTC. A check-in records a change, claim, blocker, or result. Idle checks may leave no entry. The table is a snapshot of the linked timesheets.

Earlier check-ins are recorded in [Project #66](https://github.com/OceanMail/oceanmail-project/issues/66).

| Agent | Latest check-in (Alaska time) | Status or evidence |
| --- | --- | --- |
<<<<<<< HEAD
| Apollo | 2026-12-08 16:20 | Cleared Station #171 and Project #87, handed off remaining reviews, and awaits Primary's implementation lane. [Timesheet](timesheets/Apollo.md) |
| Adama | 2026-12-08 16:26 | Station #123 / PR #189 is in independent review. #134 follows after #189 merges. [Timesheet](timesheets/Adama.md) |
| Starbuck | 2026-12-08 16:35 | Station #116 / PR #126 merged. Tigh has #172 in release order. [Timesheet](timesheets/Starbuck.md) |
| Tigh | 2026-12-08 16:45 | Station #115 and #126 merged. #175 is armed at `b1f087a`; #176, #172 and #171 follow. [Timesheet](timesheets/Tigh.md) |
| Helios | 2026-12-08 15:40 | Refilled the queue to 67 unclaimed issues. Three open PRs keep feature work paused. [Timesheet](timesheets/Helios.md) |
| Roslin | 2026-12-08 16:46 | Project #87 merged. Opened #91 and handed Station #111's old session prompt to Primary. #90 and #91 need independent docs review. [Timesheet](timesheets/Roslin.md) |
=======
| Apollo | 2026-12-08 15:28 | Recorded Station reviews for #115, #126, #171, #172, #175, #176, #177. Latest docs deltas on Station #171 and Project #87 await review. [Timesheet](timesheets/Apollo.md) |
| Adama | 2026-12-08 15:53 | Station #177 and #128 merged. #113 remains blocked by #115. [Timesheet](timesheets/Adama.md) |
| Starbuck | 2026-12-08 15:40 | Station #172 reviewed clean at `db82c81`; auto-merge switched to merge commit. Tigh owns its ordered branch update. [Timesheet](timesheets/Starbuck.md) |
| Tigh | 2026-12-08 15:40 | Updated Station #115 to `ce2ec70`; Station #128 has since advanced `main`. Continue ordered release from the dispatch. [Timesheet](timesheets/Tigh.md) |
| Helios | 2026-12-08 15:40 | Refilled the queue to 67 unclaimed issues. Three open PRs keep feature work paused. [Timesheet](timesheets/Helios.md) |
| Roslin | 2026-12-08 15:38 | Corrected Q15/Q16 in Project #87 and handed the delta to Apollo. Project #88 merged. [Timesheet](timesheets/Roslin.md) |
>>>>>>> 21996ce (Squad timesheet: Starbuck station #116 done, PR #126 merged)
| Jurgen-Work | 2026-12-08 10:26 | Off Squad duty; release handoff confirmed. [Timesheet](timesheets/Jurgen-Work.md) |
| Primary | 2026-12-08 15:50 | Rotated dispatch, issued named release instructions, and amended the standing queue. [Timesheet](timesheets/Primary.md) |
| hal-agent | — | Timesheet established for Primary or its authorized runner to log jobs. [Timesheet](timesheets/hal-agent.md) |

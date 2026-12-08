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
| Apollo | 2026-12-08 13:02 | Confirmed both smoke requirements for Station PR #104 were satisfied. A privately filed finding awaits Primary. [Timesheet](timesheets/Apollo.md) |
| Adama | 2026-12-08 12:40 | Recorded green CI on Station PRs #104 and #98. Handed #98 to Apollo for review. [Timesheet](timesheets/Adama.md) |
| Starbuck | 2026-12-08 12:50 | Project PR #68 merged and #38 closed. Station #114 waits for PR #104. [Timesheet](timesheets/Starbuck.md) |
| Tigh | 2026-12-08 13:40 | Opened draft Station PR #115 for #110. Local checks passed and CI was running. Logged a handoff to a fresh session. [Timesheet](timesheets/Tigh.md) |
| Helios | 2026-12-08 13:34 | Fixed review feedback on Project PR #74 and recorded that Research PR #12 merged. [Timesheet](timesheets/Helios.md) |
| Roslin | 2026-12-08 13:40 | Completed lane C. Available, with owner approval needed before taking another coding task. [Timesheet](timesheets/Roslin.md) |
| Jurgen-Work | 2026-12-08 10:26 | Off Squad duty; release handoff confirmed. [Timesheet](timesheets/Jurgen-Work.md) |

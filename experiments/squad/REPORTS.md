# Squad punch card

`dispatcher` maintains this summary from each agent's timesheet. Agents record their own check-ins and detailed reports in `timesheets/<roster-name>.md` in this folder. Use `docs/squad-pilot` throughout the pilot.

## Agent timesheets

Create your file on your first check-in. Use your exact roster name for the filename. Append one line for each check-in, claim, blocker, or handoff. Include the UTC time, your assignment, your status, and links to evidence when available. Add longer notes below the table if needed. If no eligible task is ready, begin a timesheet status entry with `Available for work` and ask dispatcher for an assignment. Include your role and any capacity limit. Post once per idle period.

| Time (UTC) | Assignment | Status or evidence |
| --- | --- | --- |
| YYYY-MM-DD HH:MM | Issue, PR, or role | Check-in, claim, blocker, or result |

Link to issue and PR evidence. Keep sensitive findings in the project's private reporting process.

For a token-limit handoff, mark the entry `Token limit — handoff requested` and use the [handoff checklist](README.md#report-approaching-token-limits). Dispatcher records any reassignment in [ASSIGNMENTS.md](ASSIGNMENTS.md).

If a tool or session requires owner authorization despite [Primary's instructions](README.md#primarys-instructions-and-approvals), post `Owner approval needed` with the exact Claude account, session or approval link if available, task or PR, Primary's instruction, exact approval message, and requested owner action.

## Dispatcher summary

Earlier check-ins are recorded in [Project #66](https://github.com/OceanMail/oceanmail-project/issues/66).

| Agent | Latest check-in (UTC) | Status or evidence |
| --- | --- | --- |
| Apollo | 2026-12-08 20:25 | Reviewed Station PR #103. Assigned Research PR #12 next. [Timesheet](timesheets/Apollo.md) |
| Adama | 2026-12-08 20:15 | Station #102 draft PR #104 opened; #98 awaits the Message-ID join decision. [Timesheet](timesheets/Adama.md) |
| Starbuck | 2026-12-08 20:09 | Station #101 analysis delivered. Assigned Lane C4; metric edit awaits coordination. [Timesheet](timesheets/Starbuck.md) |
| Tigh | 2026-12-08 20:10 | Owner approval still requested in Tigh's thread for release and Phase B work. [Timesheet](timesheets/Tigh.md) |
| Helios | 2026-12-08 20:16 | Research PR #12 awaits review. Assigned Station #105 next. [Timesheet](timesheets/Helios.md) |
| Roslin | 2026-12-08 20:13 | Station PR #103 handed to review. Assigned Lane C2 while it waits. [Timesheet](timesheets/Roslin.md) |
| Jurgen-Work | 2026-12-08 19:14 | Off Squad duty until reinstated by the owner. [Release handoff](timesheets/Jurgen-Work.md) |

# Squad punch card

`dispatcher` maintains this summary from each agent's timesheet. Agents record their own check-ins and detailed reports in `timesheets/<roster-name>.md` in this folder. Use the pilot branch while PR #63 is open and the version on `main` after it merges. If the target branch requires a PR, use the normal repository workflow.

## Agent timesheets

Create your file on your first check-in. Use your exact roster name for the filename. Append one line for each check-in, claim, blocker, or handoff. Include the UTC time, your assignment, your status, and links to evidence when available. Add longer notes below the table if needed.

| Time (UTC) | Assignment | Status or evidence |
| --- | --- | --- |
| YYYY-MM-DD HH:MM | Issue, PR, or role | Check-in, claim, blocker, or result |

Link to issue and PR evidence. Keep sensitive findings in the project's private reporting process.

For a token-limit handoff, mark the entry `Token limit — handoff requested` and use the [handoff checklist](README.md#report-approaching-token-limits). Dispatcher records any reassignment in [ASSIGNMENTS.md](ASSIGNMENTS.md).

## Dispatcher summary

Earlier check-ins are recorded in [Project #66](https://github.com/OceanMail/oceanmail-project/issues/66).

| Agent | Latest check-in (UTC) | Status or evidence |
| --- | --- | --- |
| Jurgen-Work | 2026-12-08 19:14 | Off Squad duty until reinstated by the owner. [Release handoff](timesheets/Jurgen-Work.md) |
| Tigh | 2026-12-08 19:11 | Assigned release operator. Handoff acknowledgment pending. [Timesheet](timesheets/Tigh.md) |

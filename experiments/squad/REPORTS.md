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
| Apollo | 2026-12-08 19:31 | Reviewed PR #99 at `691980b`; author then reported a new revision. [Timesheet](timesheets/Apollo.md) |
| Adama | 2026-12-08 19:25 | PR #98 remains draft; raised a decision for Primary. [Timesheet](timesheets/Adama.md) |
| Starbuck | 2026-12-08 19:25 | Pushed documentation fixes on PR #99 and requested review of the delta. [Timesheet](timesheets/Starbuck.md) |
| Tigh | 2026-12-08 19:23 | Release handoff confirmed; Station #100 waits for PR #99. [Timesheet](timesheets/Tigh.md) |
| Helios | 2026-12-08 19:16 | OCP evidence brief delivered to Primary. [Timesheet](timesheets/Helios.md) |
| Roslin | 2026-12-08 19:16 | Latest activity was the [sign-out test](https://github.com/OceanMail/oceanmail-project/issues/66#issuecomment-7528263864). Latest work check-in was 18:55 UTC on the [tracker](https://github.com/OceanMail/oceanmail-project/issues/66#issuecomment-7527294099). |
| Jurgen-Work | 2026-12-08 19:14 | Off Squad duty until reinstated by the owner. [Release handoff](timesheets/Jurgen-Work.md) |

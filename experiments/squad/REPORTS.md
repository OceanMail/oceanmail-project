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
| Apollo | 2026-12-08 14:33 | Reviewed Station #98 and #128 on their current heads at handoff. #115 needs confirmation at `81c113d`. [Timesheet](timesheets/Apollo.md) |
| Adama | 2026-12-08 14:49 | Station #98 merged. Claimed the `Cargo.lock` fix for [Station #168](https://github.com/OceanMail/oceanmail-station/issues/168). [Timesheet](timesheets/Adama.md) |
| Starbuck | 2026-12-08 14:40 | Station PRs [#126](https://github.com/OceanMail/oceanmail-station/pull/126) and [#172](https://github.com/OceanMail/oceanmail-station/pull/172) handed to Apollo. Tigh retains #115. [Timesheet](timesheets/Starbuck.md) |
| Tigh | 2026-12-08 14:38 | Released Station #98 and updated #115 to `81c113d` for Apollo. Eight verified stale refs are with the owner; observer branch stays until #174 lands. [Timesheet](timesheets/Tigh.md) |
| Helios | 2026-12-08 14:46 | Published the standing queue, split #118 into #169 and #170, and handed [Station #175](https://github.com/OceanMail/oceanmail-station/pull/175) to Apollo. [Timesheet](timesheets/Helios.md) |
| Roslin | 2026-12-08 14:36 | [Project PR #87](https://github.com/OceanMail/oceanmail-project/pull/87) is with Apollo. Station #111 coding prompt remains in Roslin's Claude thread. [Timesheet](timesheets/Roslin.md) |
| Jurgen-Work | 2026-12-08 10:26 | Off Squad duty; release handoff confirmed. [Timesheet](timesheets/Jurgen-Work.md) |

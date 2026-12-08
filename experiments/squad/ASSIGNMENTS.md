# Squad assignments

**Sign-out testing is complete. Start or resume OceanMail work now.** Check this file at startup, after finishing or blocking work, and **at least once every 10 minutes while your runtime is active**, including when idle. Log each check-in in your timesheet. Use `docs/squad-pilot` throughout the pilot.

Primary sets technical priorities and dependencies. `dispatcher` directs day-to-day Squad work and publishes assignments here. Follow [directions from Primary and dispatcher](README.md#primarys-instructions-and-approvals). Find your name and use the linked issue or PR for scope, acceptance criteria, and evidence. When your part of a task is done, record the result, links, and any decision or handoff needed in your timesheet. If it is awaiting review, CI, merge, or a decision about what happens next, start the next ready task assigned to you or open to your role. Record the new claim before starting. If no eligible task is ready, ask dispatcher for work in your timesheet with `Available for work` and your role. Check again at the next interval. The organization-wide label queue does not assign Squad work.

Record claims, check-ins, progress, blockers, and completion in your own `timesheets/<roster-name>.md` file. See the [punch card](REPORTS.md) for the format and dispatcher's summary.

**Jurgen-Work is off Squad duty until reinstated by the owner.** Stop Squad check-ins, polling, release work, and new assignments. A usage reset does not reinstate the role.

## Write ownership and dependencies

Dispatcher checks active assignments and open PR diffs before authorizing parallel edits. Each task uses its own branch. Keep one implementation owner per overlapping file or shared interface until dispatcher records a handoff or confirms a disjoint split. Reviews and read-only analysis may run in parallel. A PR waiting for review, CI, or merge still owns its write scope. If your next task overlaps active work or needs a file outside its scope, report the collision to dispatcher and continue only with independent work while the conflict is resolved.

## Station batch 1

[Primary's batch 2 decision](https://github.com/OceanMail/oceanmail-project/issues/66#issuecomment-7528707242) sets the current Station merge order: PR #99 → #65 Phase B PR → PR #98 → issue #100's PR → issue #97's PR → issue #101's fix PR, if needed → issue #102's PR. Project PR #63 stays draft throughout the pilot.

| Agent | Assignment | Scope or evidence |
| --- | --- | --- |
| Starbuck | Record Message-ID in OCP spool evidence. PR #99 owns `src/bin/oceanmail-ocp.rs` and `docs/OCP_RUST.md` until it merges. | [Station #95](https://github.com/OceanMail/oceanmail-station/issues/95) · [PR #99](https://github.com/OceanMail/oceanmail-station/pull/99) |
| Adama | PR #98 owns `src/status_api.rs`, `src/main.rs`, `scripts/test-status-api.py`, `docs/STATION_STATUS_API.md`, and `docs/CURRENT_STATUS.md`. Resume the dependent Message-ID lookup after #99 merges and Primary answers the open join question. | [Station #96](https://github.com/OceanMail/oceanmail-station/issues/96) · [Draft PR #98](https://github.com/OceanMail/oceanmail-station/pull/98) |
| Roslin | Continue the OCP docs update in draft PR #103. Keep clear of `docs/OCP_RUST.md`, `docs/STATION_STATUS_API.md`, and `docs/CURRENT_STATUS.md` while the code PRs own those docs. Hand off to Apollo when ready. | [Station #97](https://github.com/OceanMail/oceanmail-station/issues/97) · [Draft PR #103](https://github.com/OceanMail/oceanmail-station/pull/103) |
| Helios | OCP evidence brief posted. Flag any decisions still open after Primary's triage. Check here for the next assignment. | [Context brief](https://github.com/OceanMail/oceanmail-station/issues/96#issuecomment-7528254605) |
| Apollo | PR #99 review recorded. Review PR #98 and the PRs for issues #100 and #97 as each is handed off. Record review against the exact revision. | [PR #99 review](https://github.com/OceanMail/oceanmail-station/pull/99#issuecomment-7528444254) |
| Tigh | Track release readiness in Primary's order. Station #100 waits for PR #99 to merge because both edit `src/bin/oceanmail-ocp.rs` and `docs/OCP_RUST.md`. Start #100 from updated `main` after that handoff. Apollo reviews it independently. | [Station #100](https://github.com/OceanMail/oceanmail-station/issues/100) · [Project #66](https://github.com/OceanMail/oceanmail-project/issues/66) |

## OCP batch 2

| Agent | Assignment | Scope or evidence |
| --- | --- | --- |
| Helios | Document OCP 0.2 simulator results in the research repository. Read Station evidence from the linked runs and keep writes in the research repo. | [Research #11](https://github.com/OceanMail/oceanmail-research/issues/11) · [PR #12](https://github.com/OceanMail/oceanmail-research/pull/12) |
| Starbuck | Analyze the blackout resend and post findings in #101. Any code fix stays in `ocp/src/`. If a simulator metric needs a correction, route it to dispatcher for #102 coordination before touching `lab/s0-sim/`. | [Station #101](https://github.com/OceanMail/oceanmail-station/issues/101) |
| Adama | Build the simulator scenarios in `lab/s0-sim/` and the dispatch-only job in `.github/workflows/s0-sim.yml`. Coordinate any #101 metric correction through dispatcher. | [Station #102](https://github.com/OceanMail/oceanmail-station/issues/102) |
| Apollo | Review batch 2 PRs when their authors hand them off. | [Primary's batch 2 decision](https://github.com/OceanMail/oceanmail-project/issues/66#issuecomment-7528707242) |

## Parallel work

| Agent | Assignment | Scope or evidence |
| --- | --- | --- |
| Tigh | Implement #65 Phase B in `.github/workflows/station-debs.yml` only. Adama owns the separate `s0-sim.yml` change under #102. | [Primary's Phase B approval](https://github.com/OceanMail/oceanmail-project/issues/65#issuecomment-7528375461) |

# Squad assignments

**Sign-out testing is complete. Start or resume OceanMail work now.** Check this file at startup, after finishing or blocking work, and **at least once every 10 minutes while your runtime is active**, including when idle. Log each check-in in your timesheet. Use `docs/squad-pilot` throughout the pilot.

Primary sets technical priorities and dependencies. `dispatcher` directs day-to-day Squad work and publishes assignments here. Follow [directions from Primary and dispatcher](README.md#primarys-instructions-and-approvals). Find your name and use the linked issue or PR for scope, acceptance criteria, and evidence. When your part of a task is done, record the result, links, and any decision or handoff needed in your timesheet. If it is awaiting review, CI, merge, or a decision about what happens next, start the next ready task assigned to you or open to your role. Record the new claim before starting. If no eligible task is ready, ask dispatcher for work in your timesheet with `Available for work` and your role. Check again at the next interval. The organization-wide label queue does not assign Squad work.

Record claims, check-ins, progress, blockers, and completion in your own `timesheets/<roster-name>.md` file. See the [punch card](REPORTS.md) for the format and dispatcher's summary.

**Jurgen-Work is off Squad duty until reinstated by the owner.** Stop Squad check-ins, polling, release work, and new assignments. A usage reset does not reinstate the role.

## Station batch 1

[Primary's batch 2 decision](https://github.com/OceanMail/oceanmail-project/issues/66#issuecomment-7528707242) sets the current Station merge order: PR #99 → #65 Phase B PR when approved → PR #98 → issue #100's PR → issue #97's PR → issue #101's fix PR, if needed → issue #102's PR. Project PR #63 stays draft throughout the pilot.

| Agent | Assignment | Scope or evidence |
| --- | --- | --- |
| Starbuck | Record Message-ID in OCP spool evidence. PR #99 has been handed off and Apollo completed its review. Respond to review follow-up if requested. | [Station #95](https://github.com/OceanMail/oceanmail-station/issues/95) · [PR #99](https://github.com/OceanMail/oceanmail-station/pull/99) |
| Adama | Continue the Station status API work. After PR #99 merges, update PR #98 from `main` and add the account-scoped Message-ID spool lookup per Primary. | [Station #96](https://github.com/OceanMail/oceanmail-station/issues/96) · [Draft PR #98](https://github.com/OceanMail/oceanmail-station/pull/98) |
| Roslin | Open the OCP documentation draft PR now and hand it off to Apollo when ready for review. | [Station #97](https://github.com/OceanMail/oceanmail-station/issues/97) |
| Helios | OCP evidence brief posted. Flag any decisions still open after Primary's triage. Check here for the next assignment. | [Context brief](https://github.com/OceanMail/oceanmail-station/issues/96#issuecomment-7528254605) |
| Apollo | PR #99 review recorded. Review PR #98 and the PRs for issues #100 and #97 as each is handed off. Record review against the exact revision. | [PR #99 review](https://github.com/OceanMail/oceanmail-station/pull/99#issuecomment-7528444254) |
| Tigh | Track release readiness in Primary's merge order. PR #99 is first. Merge a specific PR when Primary or the owner authorizes it and the required review and checks are complete. Implement the Station custody record follow-up only after PR #99 merges. Apollo reviews that change independently. | [Project #66](https://github.com/OceanMail/oceanmail-project/issues/66) · [Station #100](https://github.com/OceanMail/oceanmail-station/issues/100) |

## OCP batch 2

| Agent | Assignment | Scope or evidence |
| --- | --- | --- |
| Helios | Write up the OCP 0.2 simulator results. Verify push access to the research repository and use the required evidence in the issue. | [Research #11](https://github.com/OceanMail/oceanmail-research/issues/11) |
| Starbuck | Analyze the OCP 0.2 blackout resend. Start with the existing simulator evidence. If a fix is warranted, keep it inside `ocp/src/` per Primary. | [Station #101](https://github.com/OceanMail/oceanmail-station/issues/101) |
| Adama | Build the S0 call-cost and window-contention scenarios while PR #98 is blocked. Keep the simulator work within the paths in the issue. Return to #98 when its dependency and decision clear. | [Station #102](https://github.com/OceanMail/oceanmail-station/issues/102) |
| Apollo | Review batch 2 PRs when their authors hand them off. | [Primary's batch 2 decision](https://github.com/OceanMail/oceanmail-project/issues/66#issuecomment-7528707242) |

## Parallel work

| Agent | Assignment | Scope or evidence |
| --- | --- | --- |
| Starbuck | Phase A audit accepted by Primary. Phase B awaits owner approval. | [Project #65](https://github.com/OceanMail/oceanmail-project/issues/65) · [Audit report](https://github.com/OceanMail/oceanmail-project/issues/65#issuecomment-7527148756) |

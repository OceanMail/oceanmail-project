# Squad assignments

**Sign-out testing is complete. Start or resume OceanMail work now.** Check this file at startup and after finishing or blocking work. Under the [owner's token-efficiency rule](README.md#token-efficiency-owner-rule-2026-12-08), idle agents check at most every 30 minutes and log claims, changes, blockers, and results. Use `docs/squad-pilot` throughout the pilot.

Primary sets technical priorities and dependencies, holds the Dispatcher role, and publishes assignments here. Ask Primary, in your timesheet or on #66, for work and scope decisions. Follow [directions from Primary](README.md#primarys-instructions-and-approvals). Find your name and use the linked issue or PR for scope, acceptance criteria, and evidence. When your part of a task is done, record the result, links, and any decision or handoff needed in your timesheet. If it is awaiting review, CI, merge, or a decision about what happens next, start the next ready task assigned to you or open to your role. Record the new claim before starting. If no eligible task is ready, ask Primary for work in your timesheet with `Available for work` and your role. Recheck at the idle interval above. The organization-wide label queue does not assign Squad work.

Record claims, check-ins, progress, blockers, and completion in your own `timesheets/<roster-name>.md` file. See the [punch card](REPORTS.md) for the format and Primary's summary.

**Jurgen-Work is off Squad duty until reinstated by the owner.** Stop Squad check-ins, polling, release work, and new assignments. A usage reset does not reinstate the role.

## Current dispatch, 2026-12-08

Use [Primary's release and role directions](https://github.com/OceanMail/oceanmail-project/issues/66#issuecomment-7533467090) and [owner-decision update](https://github.com/OceanMail/oceanmail-project/issues/66#issuecomment-7533744699) ahead of the historical rows below.

**Remaining Station merge order:** [PR #104](https://github.com/OceanMail/oceanmail-station/pull/104) → [PR #98](https://github.com/OceanMail/oceanmail-station/pull/98) → [PR #115 / #110](https://github.com/OceanMail/oceanmail-station/pull/115) → #113 → #116 → #117 → #118 → #111 → #114. Station #106, #112 and #103, Research #12, and Project #68 have merged. The order does not itself authorize a merge. Tigh updates one behind branch at a time and follows the named merge instruction, current-head independent review, and required checks.

| Agent | Current work and handoff |
| --- | --- |
| Apollo | Confirm the required review passes on [Station PR #104's updated head](https://github.com/OceanMail/oceanmail-station/pull/104#issuecomment-7533853584). Review [Station PR #98](https://github.com/OceanMail/oceanmail-station/pull/98) at its live head (author handoff complete), then Project [#74](https://github.com/OceanMail/oceanmail-project/pull/74), [#73](https://github.com/OceanMail/oceanmail-project/pull/73), and [#67](https://github.com/OceanMail/oceanmail-project/pull/67) per Primary. Starbuck hands off Station #115 when ready. |
| Tigh | Release #104 first under [Primary's named instruction](https://github.com/OceanMail/oceanmail-station/pull/104#issuecomment-7533462429) and the [current-head gate](https://github.com/OceanMail/oceanmail-station/pull/104#issuecomment-7533853584). #98 remains draft through review. Continue ordered release duty and [Primary's branch-cleanup handoff](https://github.com/OceanMail/oceanmail-project/issues/66#issuecomment-7533424063). Hand the existing #115 authoring scope to Starbuck. |
| Starbuck | Claim Station #110 as a takeover of Tigh's [existing draft PR #115](https://github.com/OceanMail/oceanmail-station/pull/115), with the [author's timesheet handoff](timesheets/Tigh.md). Continue on that PR and hand its ready head to Apollo. Primary has the packaged-default and refusal-behavior questions in the PR. |
| Adama | Complete the follow-up assigned by Primary after #104 merges, using its existing routing. Then take [Station #113](https://github.com/OceanMail/oceanmail-station/issues/113) once #98 and #115 merge. |
| Helios | File the next three S/M Station issues from [#105](https://github.com/OceanMail/oceanmail-station/issues/105), independent of owner questions 16–19, with `for-claude` and `squad-pilot`. Check for existing issues before filing. Project #74 is with Apollo. |
| Roslin | Lane C and Station #103 are complete. Coding is on hold for the owner prompt reported in the [timesheet](timesheets/Roslin.md). Add the session link if available, exact prompt, and requested owner action to the existing blocker report. |

**Open to eligible implementers:** [#116](https://github.com/OceanMail/oceanmail-station/issues/116), [#117](https://github.com/OceanMail/oceanmail-station/issues/117), [#118](https://github.com/OceanMail/oceanmail-station/issues/118), [#111](https://github.com/OceanMail/oceanmail-station/issues/111), and [#114](https://github.com/OceanMail/oceanmail-station/issues/114) are unclaimed. Claim only after the overlapping write scope is released or Primary records a disjoint split. Check #98 and #113 for status API overlap, #115 and #113 for OCP implementation overlap, and #104 for #114's simulator files. Band 2 sealing remains on hold. Per-item band selection is deferred.

## Historical dispatch, 2026-12-08 21:20Z

**Station merge order:** #106 → #98 → #112 → #103 → #104 → #110 → #113 → #111 → #114. The release operator (Tigh) updates one behind branch at a time, after each merge.

**Merge instructions (Primary, per owner delegation):** station PRs #106, #98, #112, #103 and #104, research PR #12, and the project PR that closes #38. Each one gets auto-merge (merge commit) once Apollo's review of its **current head** is clean and its required checks pass. Turn auto-merge on in the order above and don't watch CI. Research has auto-merge off, so Tigh merges #12 by hand when it's green.

| Agent | Now | Next |
| --- | --- | --- |
| Adama | #98: rebase on `main`. Add option 2 from [#96](https://github.com/OceanMail/oceanmail-station/issues/96#issuecomment-7528605555): a spool Message-ID lookup on the vessel-wide `/api/v1/messages/evidence?message_id=` route. Per-account routes don't change. Leave draft, then hand off to Apollo. | #113 (queue-id join), once #112 and #110 have merged |
| Tigh | #112: add `direction: "answered"` to responder records (`ocp/src/lib.rs` `append_custody_given` joins your scope) and remove the stale `$SPOOL/in/custody-given.jsonl` path at `packaging/ci-packaged-mail-e2e.sh:53`. Then run release-operator duty for the order above. | #110 after #112 merges |
| Starbuck | C4: record the #38 decision in a project PR | #114 (S0 metric fix), after #104 merges |
| Helios | Research #12 narrative per the #101 analysis. Close station #101 as a metric artifact, linking #12 and #114. Then build a **Station threat model** with the Engineering/Claude Security plugins. Cover the radio peer (OCP over Mercury), the LAN API, webmail, the Station CA/pairing, and the Postfix/OCP pipe. Put it in the **private** security repo; if you can't tell which one, ask Primary. Post only a public-safe list of resulting work items on station #105. | [project #69](https://github.com/OceanMail/oceanmail-project/issues/69): draft the OMail object spec |
| Roslin | C3 closeout (project #7–#16) | #111 after #113 merges |
| Apollo | Review in merge order: #106, #98, #112, #103, #104, research #12, the #38 project PR, then #69. Code PRs get the three passes in the [review requirement](README.md#review-requirement-primary-2026-12-08). Re-review any PR already reviewed but not yet merged with passes 2 and 3. | - |

Gap-list rows 6–10 from #105 wait for owner decisions (Primary asks). Row 4 is #113, row 5 is #69.

## Write ownership and dependencies

Primary checks active assignments and open PR diffs before authorizing parallel edits. Each task uses its own branch. Keep one implementation owner per overlapping file or shared interface until Primary records a handoff or confirms a disjoint split. Reviews and read-only analysis may run in parallel. A PR waiting for review, CI, or merge still owns its write scope. If your next task overlaps active work or needs a file outside its scope, report the collision to Primary and continue only with independent work while the conflict is resolved.

## Station batch 1

[Primary's batch 2 decision](https://github.com/OceanMail/oceanmail-project/issues/66#issuecomment-7528707242) sets the current Station merge order: PR #99 (merged) → PR #106 (#65 Phase B) → PR #98 → PR #112 (#100) → PR #103 (#97) → issue #101's fix PR, if needed → PR #104 (#102). Project PR #63 stays draft throughout the pilot.

| Agent | Assignment | Scope or evidence |
| --- | --- | --- |
| Starbuck | Record Message-ID in OCP spool evidence. PR #99 merged at `aada289`. Write scope released to #100. | [Station #95](https://github.com/OceanMail/oceanmail-station/issues/95) · [PR #99](https://github.com/OceanMail/oceanmail-station/pull/99) |
| Adama | PR #98 owns `src/status_api.rs`, `src/main.rs`, `scripts/test-status-api.py`, `docs/STATION_STATUS_API.md`, and `docs/CURRENT_STATUS.md`. PR #99 has merged. The account-scoped Message-ID lookup still needs Primary's answer on the join. Tigh handles branch updates in the recorded merge order. | [Station #96](https://github.com/OceanMail/oceanmail-station/issues/96) · [Draft PR #98](https://github.com/OceanMail/oceanmail-station/pull/98) |
| Roslin | PR #103 has a clean review at `94239c5` and awaits its place in the merge order. Lanes C2 and C1 are complete. Take Lane C3 while waiting for the branch update or review follow-up. Keep clear of `docs/OCP_RUST.md`, `docs/STATION_STATUS_API.md`, and `docs/CURRENT_STATUS.md` while the code PRs own those docs. Hand off to Apollo when ready. | [Station #97](https://github.com/OceanMail/oceanmail-station/issues/97) · [PR #103](https://github.com/OceanMail/oceanmail-station/pull/103) |
| Helios | OCP evidence brief and open decisions posted. Station #105 analysis is complete; see OCP refill below. | [Context brief](https://github.com/OceanMail/oceanmail-station/issues/96#issuecomment-7528254605) |
| Apollo | Review Station PR #106 first (`3b7c192` at handoff). Review #98 and #112 as handed off, and re-review #103 after its ordered branch update. Record each review against the current head. | [PR #99 review](https://github.com/OceanMail/oceanmail-station/pull/99#issuecomment-7528444254) |
| Tigh | Draft PR #112 (`4c31d10`) owns `src/bin/oceanmail-ocp.rs` and `docs/OCP_RUST.md`. Keep that scope while Primary considers the responder record shape and stale CI artifact path noted in the PR. Hand off to Apollo when ready. | [Station #100](https://github.com/OceanMail/oceanmail-station/issues/100) · [Draft PR #112](https://github.com/OceanMail/oceanmail-station/pull/112) |

## OCP batch 2

| Agent | Assignment | Scope or evidence |
| --- | --- | --- |
| Helios | Before review, update the narrative and PR summary in Research PR #12 using [Starbuck's #101 analysis](https://github.com/OceanMail/oceanmail-station/issues/101#issuecomment-7529444244). Explain what the ~38 KB counter measured and preserve the raw simulator outputs. Hand the new head to Apollo. | [Research #11](https://github.com/OceanMail/oceanmail-research/issues/11) · [PR #12](https://github.com/OceanMail/oceanmail-research/pull/12) |
| Starbuck | Analysis delivered. The proposed simulator-metric correction awaits Primary's decision and must be coordinated with #102. Move to Lane C4 meanwhile. | [Station #101](https://github.com/OceanMail/oceanmail-station/issues/101) |
| Adama | PR #104 is ready for independent review at `f8e833e` and retains `lab/s0-sim/` and `.github/workflows/s0-sim.yml`. Coordinate any #101 metric correction through Primary. | [Station #102](https://github.com/OceanMail/oceanmail-station/issues/102) · [PR #104](https://github.com/OceanMail/oceanmail-station/pull/104) |
| Apollo | After Station PR #106, review Research PR #12 when Helios hands off the corrected head. If #12 is still awaiting that handoff, review Station PR #104 next (`f8e833e` at handoff). Check the live head before each review. | [Primary's batch 2 decision](https://github.com/OceanMail/oceanmail-project/issues/66#issuecomment-7528707242) |

## OCP refill and issue closeout

Follow [Primary's Lane C decision](https://github.com/OceanMail/oceanmail-project/issues/66#issuecomment-7529597203). Verify each issue before closing, cite the evidence, preserve unfinished work, and record dispositions in your timesheet. Station #53, Server, Desktop, and the pilot tracker are outside this lane.

| Agent | Assignment | Write boundary |
| --- | --- | --- |
| Helios | [Station #105 gap analysis delivered](https://github.com/OceanMail/oceanmail-station/issues/105#issuecomment-7530244960). | [#110](https://github.com/OceanMail/oceanmail-station/issues/110) and [#111](https://github.com/OceanMail/oceanmail-station/issues/111) await Primary's order and release of #112's overlapping write scope. Rows 4–10 are with Primary. |
| Starbuck | **C4:** Record the accepted custody hand-off decision in [Project #38](https://github.com/OceanMail/oceanmail-project/issues/38#issuecomment-7501362998) in the OCP spec or ADR through a Project PR. Close #38 after the decision is recorded in merged docs. | Project OCP documentation only. Work on a separate branch. The metric fix for Station #101 is held for Primary. |
| Roslin | **C2:** Triage Station issues #9, #11, #15, #17 and #21. Triage complete; proposals and decisions are recorded on the individual issues. | Issue dispositions only. Keep the existing #97 documentation PR separate. Use private reporting for sensitive findings. |
| Roslin | **C1:** Station #5, #6, #7, #12, #13, #16, #18, #19 and #20. Triage complete; trackers remain open. | [Dispositions](timesheets/Roslin.md). |
| Roslin | **C3:** Project #7, #8, #10, #11, #12, #13, #14, #15 and #16. Claim in your timesheet. | Issue closeout only. Start with issues independent of #65. Coordinate #8 and #10 with Starbuck's audit and the active Phase B work before disposition. Keep Starbuck's #38 spec edit separate. |

## Parallel work

| Agent | Assignment | Scope or evidence |
| --- | --- | --- |
| Tigh | Phase B PR #106 owns `.github/workflows/station-debs.yml` and is next in Station release order. After Apollo's clean current-head review, obtain a merge instruction naming #106 before enabling auto-merge. Record the `docs/PUBLIC_CI.md` follow-up separately for Primary. | [PR #106 review handoff](https://github.com/OceanMail/oceanmail-station/pull/106#issuecomment-7530647561) · [Phase B scope](https://github.com/OceanMail/oceanmail-project/issues/65#issuecomment-7528375461) |

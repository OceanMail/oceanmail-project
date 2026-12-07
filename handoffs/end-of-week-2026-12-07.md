# End-of-week handoff, 2026-12-07 (for Primary)

The owner has stopped OceanMail work for the week. This note records the state that lived only outside git when work stopped. The full status and merge order are in #46 (cliff notes) and #40 (Primary queue); read those first.

## Standing rules (owner)

1. **Token preservation first.** Big jobs still get done, but conserve tokens and balance changes smartly (procedure in #46, section 0).
2. **One PR-sized job per session.** Leave a handoff note in the PR description or a `for-claude` issue, then end the session. New sessions start from GitHub notes, not chat history.
3. **Questions for the owner** go in an issue labelled `needs-primary` with options and a recommendation; do not wait in a session.
4. **Draft PRs on `claude/*` branches only. Never merge** (the owner merges after Primary's review; auto-merge is off). **Do not edit ADRs.**
5. Let CI run without polling; terse updates only.
6. **Priority:** Desktop, Station, OCP, Server. Parallel jobs are fine, but not two sessions on the same files.

## Loose ends from the last worker sessions

| Area | State when work stopped | Next step |
|---|---|---|
| Station docs drift | OceanMail/oceanmail-station#47 green (17 checks), conflict-free, merged with main after #52; corrected one line to cite #52. Only waiting on review + owner merge. | Primary review, owner merge. No more Claude work. |
| Station | OceanMail/oceanmail-station#79 (daemon loads scheduler/repair stores, stacked on #78) opened; CI on #78/#79 had not finished. Handoff on OceanMail/oceanmail-station#75. | Check CI once; fix only if red. |
| Desktop | OceanMail/oceanmail-desktop#52 (disabled "View full dashboard" / "Open Map / Grid" buttons, stacked on #51). Assigning it to the owner failed. Smoke CI on #49 was still running and is unchecked. Handoff on OceanMail/oceanmail-desktop#50. | Check #49 smoke CI first (top of #50). Assign #52. |
| Rust OCP | Small-message airtime gap closed to 2.4 s/KB (Rust 34.2 vs Python 31.8, both 10/10, 6 of 10 seeds identical); cause is Mercury simulator first-turn timing, same bytes on the wire. Recorded on OceanMail/oceanmail-station#76 (closed). Recommendation: stop spending runner time on it. | All remaining OCP work waits on #38, #39, #42, #43. |
| Rust OCP S0 data | The 2026-12-06 Rust-vs-Python forced-drop and multi-hop report (run 47712354677) existed only outside git. | Added to oceanmail-research as a draft PR (see #46 index). |
| Desktop images | Brand source images and preview screenshots existed only outside git. | Added to oceanmail-desktop as a draft PR under `docs/design/`. |
| Server | Stacked drafts OceanMail/oceanmail-server#7 to #17, handoff on OceanMail/oceanmail-server#16. | Hold until #34 and #35 are decided. |

Already recorded in git, checked on 2026-12-07: Rust OCP decisions (#34, #38, #39); Rust-vs-Python S0 summary (OceanMail/oceanmail-research#8); OCP 0.1 C4 report (OceanMail/oceanmail-research#7); Desktop overnight report (OceanMail/oceanmail-desktop#35); review of station PR 44 (private security issue 3 and OceanMail/oceanmail-station#58).

## Tool

`tools/gather-open-prs.py` prints one line per open PR across the OceanMail repos (draft state, base, mergeable state, CI counts). It needs `gh` with access to those repos. It is how the cliff notes table was built.

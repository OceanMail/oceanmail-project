# Squad benchmarks

## Measure accepted outcomes

An outcome is a named, independently useful result with written acceptance criteria. Primary records the outcome and its scope before implementation. Count it once, whether it takes one PR or several. Keep required follow-ups under the same outcome until its acceptance criteria are met. Exclude superseded and incomplete work from accepted delivery. Historical outcomes can be grouped from existing issues, PRs, and decisions when those records support the grouping.

Use three scope bands and record the scope in a sentence. Compare like bands and kinds of work.

| Scope | Meaning |
| --- | --- |
| Bounded change | One narrow correction, document update, or focused test within an established interface. |
| Integration change | A behavior change across components or a change that needs an integration check to establish acceptance. |
| Milestone | A separately usable capability or migration with its own end-to-end acceptance criteria. |

## Scorecard

Compare Station first. Use the same window length, scope bands, and acceptance definitions before and during the pilot. Show work that was already underway at pilot start as carryover. Treat open outcomes as work in progress. Keep reports split by outcome type (product behavior, reliability or verification, and documentation or maintenance) so a shift in work mix is visible.

| Metric | Calculation and GitHub evidence |
| --- | --- |
| Accepted outcomes per week | Count independently useful outcomes by scope band and type. For code and docs outcomes use the final necessary merge and linked acceptance evidence. For a read-only deliverable use explicit acceptance in its issue or decision record. Show reviewed, CI-passing outcomes waiting on merge separately. |
| Time to reviewed and time to shipped | From the assignment or start event to independent review plus green required checks, and to the final merge or acceptance. Show the median within a band and the sample size. Use PR creation-to-merge only as a labeled proxy when the historical start is unknown. |
| Owner effort | Count evidenced requests that required the owner to clarify scope, unblock work, or chase progress. Track normal merge approvals and product decisions separately. Record owner minutes only when supplied by the owner. |
| Rework and regressions | Count substantive review rework and linked reopens, reverts, or confirmed regression fixes in a fixed 14-day window after acceptance. Report how many outcomes have completed the full observation window. |
| Wait time | Use GitHub review, check, and merge timestamps to show time waiting for review, CI, or approval where events support it. Flag overlap and missing timestamps. |

Use issue links, [PR timeline events](https://docs.github.com/en/rest/issues/timeline), reviews tied to a commit, and Actions check runs. GitHub account identity is shared, so use signed handoffs and explicit owner decisions to attribute actions. Record unknown actor, missing timestamps, and unmeasured owner time as unknown. PR count, commit count, and changed lines are supporting context.

## Pre-Squad Station baseline

The pre-Squad workflow included the owner and the agents already in use. Compare that workflow as a whole with the Squad. Use [Project #66](https://github.com/OceanMail/oceanmail-project/issues/66) opening at **2026-12-08 18:04 UTC** as the pilot boundary. For the first comparison, use seven elapsed days immediately before and after that boundary. Keep exact timestamps from GitHub when assigning boundary events.

Initial outcome examples reconstructed from merged Station PRs:

| Outcome | Scope and evidence |
| --- | --- |
| Correct Station documentation against merged behavior | Bounded maintenance. [Station PR #47](https://github.com/OceanMail/oceanmail-station/pull/47). |
| Add read-only link status and per-message evidence | Integration change. [Station PR #39](https://github.com/OceanMail/oceanmail-station/pull/39). |
| Add Rust OCP 0.1 and verify it against the prototype | One capability with two linked PRs. [Station PR #49](https://github.com/OceanMail/oceanmail-station/pull/49) · [Station PR #60](https://github.com/OceanMail/oceanmail-station/pull/60). |
| Switch packaged Station mail to an OCP-only path | One migration with two linked PRs and lab integration evidence. [Station PR #93](https://github.com/OceanMail/oceanmail-station/pull/93) · [Station PR #94](https://github.com/OceanMail/oceanmail-station/pull/94). |

These are baseline examples, with no complete historical outcome count or measured owner time yet. GitHub shows pre-pilot merges clustered in a few days, so treat a single week as a provisional comparison. Expand to additional comparable work windows before making a conclusion.

## Pilot reporting

At each weekly review, dispatcher records each outcome's scope, status, issue and PR links, assignment date, review and acceptance dates, and any evidenced owner intervention or rework. Use Primary's approved scope and the acceptance criteria attached to the assignment. At closeout, compare accepted outcomes and turnaround within each band, then show owner effort and quality alongside them. State which conclusions the evidence can support and which still need more observations.

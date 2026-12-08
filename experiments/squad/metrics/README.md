# Squad performance report

Generate a Markdown report from the live pilot roster, timesheets, an outcome ledger and, with `--github`, signed pilot comments and hal-agent replies on public GitHub issues. The command uses Python 3.10+ and Git and writes to stdout. The HAL lookup uses the public GitHub API and can hit its anonymous request limit.

From this checkout, fetch the current pilot records and run the report:

```sh
git fetch origin docs/squad-pilot
python3 experiments/squad/metrics/report.py --since 2026-12-08T18:04:00Z --github
```

Use `--until` for a fixed exclusive end. Use `--ref` to pin the roster and timesheets to a specific pilot commit. For reproducible reporting, pin the ledger revision and use the same time window when comparing periods.

## Maintain the ledger

The bundled [outcome ledger](outcomes.json) covers selected pilot outcomes through December 8. Primary can update it or pass another ledger with `--ledger path/to/outcomes.json`. Use the scope bands and outcome types in [BENCHMARKS.md](../BENCHMARKS.md).

- Record one outcome per independently useful result. Combine PRs required by the same acceptance criteria.
- Set `start` from a signed claim or verified start event. Set `reviewed` when independent review and required checks are complete on the same revision. Record `reviewed_evidence` and update readiness when the revision changes and needs re-review.
- Set `accepted` to the final required merge time or the explicit acceptance of a read-only result. Use `evidence` for the accepting GitHub PR or issue. Omit milestones where evidence is missing and update the ledger as work progresses.
- Add `credits` as arrays of agent name, contribution role, and issue or PR evidence. Use `delivery`, `review`, `release`, `context`, `dispatch`, or `liaison`. Multiple agents can contribute to one outcome. Use signed handoffs for attribution because GitHub shows a shared account.
- Optional `owner_interventions`, `rework`, and `regressions` are lists of evidence links, one per substantiated event. Use an empty list only when reviewed records establish zero. Regressions cover the first 14 days after acceptance. Routine approvals and product decisions are outside owner intervention counts.
- Keep private evidence and security findings out of the shared ledger. Use public-safe entries only.

The report uses elapsed time and displays sample sizes. Historical PRs can be entered when attribution and milestone evidence are available. The current ledger is partial. The seed provides no complete owner-effort or quality observations. Runtime utilization and token usage are unavailable from these records. HAL counts represent draft replies and their elapsed job turnaround.

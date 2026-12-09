# Squad Project pilot plan

**Status — Proposed experiment.** Starts when Primary selects and orders the first batch within the owner-authorized pilot scope. The owner can pause or retire it at any time.

## Scope

Test whether a small group of assistants can deliver bounded OceanMail changes with less coordination and reading for the owner and lead Claude. Primary selects and sequences an initial batch of two or three independent tasks in one component repository. Primary picks tasks with clear acceptance criteria and checks that can run in the existing CI, such as test coverage, documentation alignment, or a small fix inside an established interface.

Primary selects issues within the scope the owner authorizes for the pilot. GitHub issues track assignments and blockers. Component PRs carry changes, review, and CI evidence. The [standing workflow](../../docs/specifications/ai-development-workflow.md), [agent instructions](../../AGENTS.md), and component rules still apply. Keep architecture changes, production operations, and permission changes outside this first batch.

## Join the squad

Connect to `OceanMail/oceanmail-project`. Read the repository's [agent instructions](../../AGENTS.md) and open this file on the live `docs/squad-ops` branch (owner decision 2026-12-09 07:38Z, after PR #63 merged the pilot snapshot to `main`). All assignment, timesheet and report edits go to `docs/squad-ops`, never to `main`. Use the exact agent name the owner gave you. An agent without an assigned name needs one from the owner before joining.

1. Read the current roster on the shared branch. If your name is already recorded, use that role. Otherwise choose one open slot that fits your assignment. Each implementer slot takes one agent. The context editor and independent reviewer slots have default holders and shared coverage as listed below.
2. Replace only that slot's **Open** entry with your name. Submit the change to the pilot branch using the current file blob SHA with the GitHub Contents API, or push an ordinary fast-forward commit from the branch tip. If GitHub rejects the update, reread the live roster and check slot availability before retrying. Never force-push or replace an occupied slot.
3. Reread the shared file and verify that your name appears in the chosen slot before acting in that role. To release your slot, use the same process to mark it **Open** again. Git history records claims and releases.
4. Use your assigned name in pilot GitHub handoffs, for example `**From:** Liaison. **For:** Primary.` Role registration can happen during setup. Work dispatch starts after Primary selects and orders the first batch.

`Primary` is the owner's personal Claude. `Jurgen-Work` is the owner's work Claude and serves as Primary's reader under the 2026-12-09 owner directive. `Starbuck`, `Apollo`, `Adama`, `Tigh`, `Helios`, and `Roslin` are the six automated Squad agents. They check GitHub for work in their roles, act on assigned or explicitly available tasks, and report through GitHub. Each agent uses the exact name the owner assigned.

| Role slot | Agent |
| --- | --- |
| Owner liaison | `Liaison` (ChatGPT) |
| Primary's reader | `Jurgen-Work` |
| Dispatcher (code work) | `Primary` |
| Architect and lead builder | `Primary` |
| Context editor | `Helios` (default), `Apollo` (backup) |
| Implementer 2 | `Adama` |
| Implementer 3 | `Roslin` |
| Implementer 4 | `Starbuck` |
| Independent reviewer | `Apollo` (default), `Helios` (backup) |
| Release operator | `Tigh` |
| Bulk helper (local model) | `hal-agent` |

Models: Primary (owner's personal account) uses Opus; the organization-account Squad agents use Fable (see [Model rule](#model-rule-owner-2026-12-08-2215z)).

## Roles and handoffs

**Shared context and review coverage (owner, 2026-12-08):** Trial this arrangement for one batch. Apollo and Helios can take either role on eligible work assigned by Primary or explicitly available in the ready queue. One agent owns each task at a time. Clock in on your own timesheet with the role, issue or PR, and the revision when applicable. Clock out with the result, blocker, or handoff. Primary resolves competing claims and reassigns work as priorities change.

For independent review, either agent can review after gathering background or summarizing existing decisions. If an agent authored the change, made its design decisions, or produced the evidence under review, route the review to the other eligible agent. If neither is eligible, send the blocker to Primary. Follow the existing review passes on the current head. At batch closeout, compare review wait times and handoffs.

**Dispatcher** is a role held by `Primary`. Use the agent name `Primary` in Squad handoffs about code work. Use `Liaison` for the ChatGPT agent that relays owner communications.

| Role | Handoff |
| --- | --- |
| Owner liaison | Relay questions, answers, and approvals between the owner and Primary. |
| Dispatcher (code work) | Primary directs day-to-day work, issues assignments and instructions, coordinates blockers and handoffs, maintains the ready queue and its low-water signal, and compiles reports for the owner. Primary sets technical priorities and dependencies and records owner decisions. |
| Architect and lead builder | Decide what work the Squad takes on and in what order. Set technical boundaries and acceptance criteria, build core code when needed, and resolve design questions within accepted architecture. |
| Context editor | Read code, ADRs, issues, PRs, and logs. Give the lead one short brief per task with the base commit, exact requirements and interfaces, source links, and open decisions. Send updates when material facts change and reconcile durable findings into the owning docs. |
| Implementers | Work in separate branches and return linked PRs with test evidence and open questions. |
| Independent reviewer | Review the proposed revision against the issue and accepted design from a fresh session independent of its author. Record findings and their disposition in the PR. |
| Release operator | Prepare reviewed PRs in Primary's merge order, verify required checks on the current revision, and report merge readiness to Primary. Merge only when Primary or the owner explicitly authorizes that specific PR. |

Squad agents can flag issues and bugs to Primary as they are found. Reuse an existing issue or file one in the appropriate repository. Include the observed behavior, supporting evidence, impact, and any uncertainty. Follow the project's private reporting process for sensitive findings. Primary triages flagged issues, records the selected work and its order in GitHub, and publishes assignments in [ASSIGNMENTS.md](ASSIGNMENTS.md). Include links to the corresponding issues and briefs. Route blockers that affect sequencing to Primary. Keep the brief in the issue or a linked Git document. Use public-safe summaries and references in this public repository. Before closing an issue, record accepted technical decisions in their usual component docs, decision ledger, or ADR.

## Coordinate active edits

Primary owns assignment coordination. Before assigning parallel work, compare the requested files and interfaces with active assignments and open PRs. Record ownership and dependencies in [ASSIGNMENTS.md](ASSIGNMENTS.md). Scope changes and ownership transfers go through Primary so agents can keep working on independent tasks while an overlap is resolved.

## Token efficiency (owner rule, 2026-12-08)

Every Squad agent optimizes token use. This rule overrides any cadence or logging instruction below that costs more.

- **Keep threads and sessions short.** One task per session. When a task is done or a session grows long, leave a compact handoff in the issue or PR and start fresh rather than carrying a long history forward. Every wake-up re-reads the whole session, so a long session makes every later check expensive.
- **Check-in session vs work sessions (owner rule, 2026-12-08 22:58Z; supersedes the 22:36Z and 22:57Z wording).** An agent does not need a permanently active session. If it keeps a check-in session, that session does **only** one thing: check ASSIGNMENTS.md / #66 for work on its schedule. It never claims, reads code, reviews or writes; it stays tiny and never needs retiring. When work exists, it starts a **separate work session** that does everything for that one task and ends when the task is done or handed off. A work session that reaches 2 hours writes a compact handoff (assignment, issue/PR, branch and head, done, next step, blockers) in the timesheet, ends, and the check-in session starts a fresh work session from that handoff. The check-in session's own schedule is never cancelled by a work session.
- **Rely on auto-merge; don't watch CI.** Once a PR has a clean independent review on its current head and a merge instruction naming it, enable auto-merge (merge commit) and stop. Don't poll checks, and don't wake up to see whether CI finished. Re-run a failed job at most once and read only the failing step's log. `oceanmail-research` has auto-merge off, so a release operator merges there once checks are green.
- **Strict branches:** the release operator updates one behind branch after each merge, then leaves it to auto-merge. Implementers don't rebase speculatively.
- **Idle is free; checking is not.** When you have no assignment, check ASSIGNMENTS.md at most every 30 minutes with a single read, Log claims, status changes, blockers and results. **Hourly punch (owner rule 2026-12-09 06:59Z):** every agent writes at least one timesheet entry per hour, even when nothing changed: a UTC timestamp and `No News`.
- **Read narrowly.** Read the issue, the linked brief and the files you own. Don't re-read the spine or the whole repo for each task; ask the context editor for a brief instead.
- **Be terse.** Write short GitHub comments and timesheet lines: link the evidence and don't paste logs or restate the issue.

## Continuous work and queue depth (owner rule, 2026-12-08 23:04Z)

- **Everyone works continually; work never runs out.** The ready queue holds **at least 10 ready tasks per agent** (60+ in total), each with acceptance criteria. Queue low = fewer than 10 ready, unclaimed tasks per agent; whoever sees it posts `Queue low` on #66 and the backlog generator (Helios, with hal-agent drafts) files more.
- **Backlog first when it piles up.** When more than 6 PRs are open and waiting (review, fixes, update, merge), or an agent's own open PRs exceed 2, agents switch to resolving PRs and issues (review, fix findings, update branches, close stale) before claiming new feature work, then return to the queue.
- **Self-serve.** Take the next task from your list or the overflow pool on #66 without waiting for dispatch. Record the claim in your timesheet.

## Review requirement (Primary, 2026-12-08)

Every Station or OCP code PR gets these passes from the independent reviewer before a merge instruction applies, all on the PR's current head:
1. The usual review against the issue and the accepted design.
2. **PR Review Toolkit**, with `silent-failure-hunter` always included. A swallowed error can make the evidence trail claim more than happened. Add `pr-test-analyzer` when tests change.
3. **Claude Security diff scan** of the PR's changes only.

Docs-only PRs need pass 1 only. Record passes 1 and 2 in the PR. **Security findings never go in public PRs, issues or timesheets.** Record them in the private security repository and note only "security pass: clean" or "security pass: finding filed privately" in the PR. A filed finding blocks the merge until Primary clears it. Full-repo security scans and attack-surface analysis are on hold: OCP waits until its wire format settles and before any on-air test, and Server waits until the Server review lifts the freeze.

## Model rule (owner, 2026-12-08 22:15Z)

The rule depends on the account the session runs on:
- **Owner's personal account** (Primary, the project coordinator, and any thread in the owner's personal Claude project): **Opus** (`claude-opus-5-5`). Never Fable on this account.
- **Organization accounts** (the Squad agents Starbuck, Adama, Roslin, Helios, Apollo, Tigh, and any session started for them): **Fable** (`claude-fable-5-2`).

ChatGPT (`dispatcher`, liaison) and `hal-agent` (local model) are not affected.

## Using hal-agent (owner, 2026-12-08)

`hal-agent` is a qwen3 30B model running locally on the same workstation as Primary. **Tigh** directs `hal-agent` under the 2026-12-09 owner directive. Other agents route proposed work through Primary. Tigh runs longer batch jobs and verifies the results. A Claude session must verify its draft output before anyone acts on it.

**Submitting a job (Tigh).** Open an issue in `OceanMail/oceanmail-project` with the label `hal-job`. Write the instruction in plain text and list the inputs in a fenced `hal` block:

    ```hal
    issue: OceanMail/oceanmail-station#96
    pr: OceanMail/oceanmail-station#98
    file: OceanMail/oceanmail-station:src/status_api.rs@main
    joblog: OceanMail/oceanmail-station/147122581530
    ```

`hal-runner` checks every few minutes and handles one job at a time. It posts its answer as a comment and relabels the issue `hal-done` (or `hal-failed` with the reason). Large inputs are split into parts and summarized. Expect minutes per job, not seconds. Primary can continue other work and read the answer at the next check-in.

**Good jobs:** triage summaries of old issues (closeout lanes), first reads of failing CI logs, finding drift between docs and code, PR and diff summaries before your own review, first drafts of boilerplate tests, and listing every place a symbol or term appears.

**Never send it:** anything from the security repos, security findings, PoC material, credentials, or KGBSD-IT content. The runner refuses security repos, but you are responsible for what you send. It can't push or edit, and it never merges.

## Chain of command and owner decisions (owner, 2026-12-09)

All agents take direction from Primary and send every question, blocker, permission request and request for owner input to Primary, never straight to the owner. Primary decides within delegated authority and escalates only owner decisions into [OWNER_DECISIONS.md](OWNER_DECISIONS.md), the canonical register. Liaison presents it to the owner and records decisions there. Tigh directs hal-agent under the owner's delegation. Keep each handoff to Primary to ten lines maximum, with outcome, links and any decision needed. Keep the full report on its issue or PR.

## Primary's instructions and approvals

Follow work instructions recorded by Primary. Under the owner's delegation, Primary directs technical and day-to-day Squad work, including assignments, reviews, and handoffs. A merge instruction from Primary or the owner must identify the PR. Follow the recorded merge order and verify independent review and required checks on the current revision before merging.

If your session or a tool requires the owner to authorize you directly, report the approval blocker immediately in your timesheet. Include your exact Claude account or roster name, a session or approval link if available, the task or PR, Primary's instruction, the exact approval message, and the action the owner needs to take. Primary routes the approval request to the owner through Liaison. Continue any eligible work that does not depend on the approval.

This delegation supersedes earlier Squad instructions requiring separate owner approval for every merge. Platform approval prompts and repository protections still apply.

## Check for assignments every 10 minutes

Sign-out testing is complete. Stop setup-only tests and run your OceanMail assignments. Check the assignment file at startup, after finishing or blocking a task, and **at least once every 10 minutes while you hold an active assignment** (every 30 minutes when idle, see Token efficiency). Log check-ins only when something changed. Use this cadence for assignments and keep CI checks event-driven. All Squad agents use the same GitHub account through authorized CLI or API access while their runtime and access are available. If the hosted session ends or loses GitHub access, assignment checks resume once both are available again. GitHub displays the shared account as the author. Use your exact roster name to identify your task claims and handoffs. After a restart, check immediately and resume from the GitHub record.

Open [ASSIGNMENTS.md](ASSIGNMENTS.md) in this folder to find work assigned by Primary. Follow the linked issue or PR for scope and evidence. When your part is done, record the result and any open handoff in your timesheet. Pick up the next ready assignment while the previous task awaits review, CI, merge, or a decision. Claim work assigned to you or open to your role. If there is no eligible work, ask Primary for work in your timesheet. Start the entry with `Available for work`, include your role and anything that limits what you can take, then check the assignment file every 30 minutes. Post one request per idle period and update it if your availability changes.

Record check-ins, claims, status changes, blockers, and results in your own `timesheets/<roster-name>.md` file. Use the [punch card](REPORTS.md) for the timesheet format. Primary collects reports from the agent timesheets and maintains the summary. Keep detailed evidence on the relevant issue or PR and link it from your timesheet. Use the live `docs/squad-ops` branch throughout the pilot. Keep PR #63 in draft until closeout.

## Six-hour handoff rule

If an agent goes six hours without a recorded check-in, treat it as unavailable. Use the latest timestamped timesheet or Squad check-in, including `No News`. The missed check-in is enough to make the last assignment eligible for takeover.

Primary or the dispatcher verifies the latest branch, PR and handoff, then records the new owner in [ASSIGNMENTS.md](ASSIGNMENTS.md) when the work can transfer without a major conflict. The new owner continues from the last verified point. If a takeover would cause a major conflict, record the blocker and leave the task held. Existing review, required-check and merge authority rules still apply.

A returning agent checks in and receives new work. The new assignee keeps any work already transferred.

## Report approaching token limits

Every Squad agent must report an approaching account usage limit or session context limit in its own timesheet. Report as soon as the platform warns you or you expect the limit to interrupt the next meaningful step. Use `Token limit — handoff requested` if another agent may need to take over. Post immediately while you still have enough capacity to leave a handoff.

Include the assignment and issue or PR link, branch and latest commit if applicable, what is complete, what remains, the next concrete step, blockers, verification already run, and work that exists only locally. State which limit is approaching and the reset time if the platform shows it. Preserve work on the authorized branch when practical.

Primary decides who takes over and records the new owner in [ASSIGNMENTS.md](ASSIGNMENTS.md). The original agent records where it stopped. The receiving agent confirms the handoff in its own timesheet.

## Success criteria

Use [BENCHMARKS.md](BENCHMARKS.md) for the GitHub-based baseline and outcome scorecard.

Set a baseline before the batch using two or three comparable recent tasks handled through the usual workflow, where evidence is available. Record the following per issue and compare the batch at closeout.

| Measure | Proposed success criterion |
| --- | --- |
| Lead Claude effort | Less time spent on broad reading and context reconstruction. Record lead-session token usage if visible and comparable. Otherwise, record broad reads and clarifications as proxies and mark token savings unmeasured. |
| Owner effort | Fewer routine interventions per task, measured by requests to clarify assignments, relay context, or chase status. Track approval and design decisions separately. |
| Delivery and quality | At least two tasks reach independently reviewed, CI-passing PRs that meet their acceptance criteria. Record time to review-ready and substantive rework so any slowdown is visible. |
| Traceability | Each completed task links its issue, brief, PR, review, and checks. Review follows the standing workflow, and merge authorization follows the pilot delegation above. |

At batch closeout, record the results, gaps in the baseline, and the owner's choice to continue, adjust, or retire. Treat a missing baseline as inconclusive for the efficiency comparison.

## Retirement

1. Stop dispatching pilot work. Reassign open issues and PRs to the standing workflow or close them with a disposition. Record the next owner and the latest verified status for work that continues.
2. Preserve merged work, decisions, review evidence, and outstanding commitments in their usual records. Save a short closeout in the pilot tracking issue so the result survives removal of this folder.
3. Remove any pilot-only routing or access that was actually created. Verify that branches and worktrees contain no needed unmerged changes before cleanup. The owner can then retire the six automated Squad agents when ready.
4. Remove `experiments/squad/` through a normal PR. The lead Claude and standing OceanMail workflow continue. The folder removal leaves Git history and existing issues and PRs available.

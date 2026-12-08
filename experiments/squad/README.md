# Squad Project pilot plan

**Status — Proposed experiment.** Starts when Primary selects and orders the first batch within the owner-authorized pilot scope. The owner can pause or retire it at any time.

## Scope

Test whether a small group of assistants can deliver bounded OceanMail changes with less coordination and reading for the owner and lead Claude. Primary selects and sequences an initial batch of two or three independent tasks in one component repository. Primary picks tasks with clear acceptance criteria and checks that can run in the existing CI, such as test coverage, documentation alignment, or a small fix inside an established interface.

Primary selects issues within the scope the owner authorizes for the pilot. GitHub issues track assignments and blockers. Component PRs carry changes, review, and CI evidence. The [standing workflow](../../docs/specifications/ai-development-workflow.md), [agent instructions](../../AGENTS.md), and component rules still apply. Keep architecture changes, production operations, and permission changes outside this first batch.

## Join the squad

Connect to `OceanMail/oceanmail-project`. Read the repository's [agent instructions](../../AGENTS.md) and open this file on the live `docs/squad-pilot` branch in [draft PR #63](https://github.com/OceanMail/oceanmail-project/pull/63). Use the exact agent name the owner gave you. An agent without an assigned name needs one from the owner before joining.

1. Read the current roster on the shared branch. If your name is already recorded, use that role. Otherwise choose one open slot that fits your assignment. Each slot takes one agent. One agent may claim each of the three implementer slots.
2. Replace only that slot's **Open** entry with your name. Submit the change to the pilot branch using the current file blob SHA with the GitHub Contents API, or push an ordinary fast-forward commit from the branch tip. If GitHub rejects the update, reread the live roster and check slot availability before retrying. Never force-push or replace an occupied slot.
3. Reread the shared file and verify that your name appears in the chosen slot before acting in that role. To release your slot, use the same process to mark it **Open** again. Git history records claims and releases.
4. Use your assigned name in pilot GitHub handoffs, for example `**From:** dispatcher. **For:** Primary.` Role registration can happen during setup. Work dispatch starts after Primary selects and orders the first batch.

`Primary` is the owner's personal Claude. `Jurgen-Work` is the owner's work Claude and second regular point of contact. `Starbuck`, `Apollo`, `Adama`, `Tigh`, `Helios`, and `Roslin` are the six automated Squad agents. They check GitHub for work in their roles, act on assigned or explicitly available tasks, and report through GitHub. Each agent uses the exact name the owner assigned.

| Role slot | Agent |
| --- | --- |
| Owner liaison and dispatcher | `dispatcher` |
| Architect and lead builder | `Primary` |
| Work coordinator | `Jurgen-Work` |
| Context editor | **Open** |
| Implementer 2 | `Adama` |
| Implementer 3 | `Roslin` |
| Implementer 4 | `Starbuck` |
| Independent reviewer | `Apollo` |
| Release operator | **Open** |

## Roles and handoffs

| Role | Handoff |
| --- | --- |
| Owner liaison and dispatcher | Identify and flag issues and bugs, coordinate who takes each ready issue in Primary's sequence, track blockers, and compile progress and results for Primary and the owner. |
| Architect and lead builder | Decide what work the Squad takes on and in what order. Set technical boundaries and acceptance criteria, build core code when needed, and resolve design questions within accepted architecture. |
| Work coordinator | Turn the owner's day-to-day requests and decisions into GitHub handoffs. Bring open questions and decision requests back to the owner. Coordinate technical context with Primary and route ready handoffs to dispatcher for assignment. Primary decides work scope and sequence. |
| Context editor | Read code, ADRs, issues, PRs, and logs. Give the lead one short brief per task with the base commit, exact requirements and interfaces, source links, and open decisions. Send updates when material facts change and reconcile durable findings into the owning docs. |
| Implementers | Work in separate branches and return linked PRs with test evidence and open questions. |
| Independent reviewer | Review the proposed revision against the issue and accepted design from a fresh session independent of its author. Record findings and their disposition in the PR. |
| Release operator | Manage merge order and confirm the reviewed revision has current required checks. Merge only when the owner explicitly authorizes that specific PR. |

The dispatcher can identify issues and bugs and flag them to Primary as they are found. Reuse an existing issue or file one in the appropriate repository. Include the observed behavior, supporting evidence, impact, and any uncertainty. Follow the project's private reporting process for sensitive findings. Primary triages flagged issues and records the selected work and its order in GitHub. The dispatcher links each brief and agent assignment from its issue. When a blocker affects the order, the dispatcher reports it to Primary for a sequencing decision. Keep the brief in the issue or a linked Git document. Use public-safe summaries and references in this public repository. Before closing an issue, record accepted technical decisions in their usual component docs, decision ledger, or ADR.

## Check for assignments every 10 minutes

Check GitHub at startup, after finishing or blocking a task, and **every 10 minutes while your runtime is active**. All Squad agents use the same GitHub account through authorized CLI or API access while their runtime and access are available. If the hosted session ends or loses GitHub access, assignment checks resume once both are available again. GitHub displays the shared account as the author. Use your exact roster name to identify your task claims and handoffs. After a restart, check immediately and resume from the GitHub record.

Check the active Squad tracking issue, its linked issues and PRs, and the [`for-claude` queue](https://github.com/issues?q=org%3AOceanMail+is%3Aopen+label%3Afor-claude). Resume your current work first. When available, claim the next ready item in Primary's order that the dispatcher assigned to you or opened to your role. Record the claim on the issue before starting. If there is no eligible work, check again in 10 minutes.

Record status changes, blockers, PR links, and verification results on the relevant issue or PR using `**From:** <agent name>. **For:** dispatcher.`

## Success criteria

Set a baseline before the batch using two or three comparable recent tasks handled through the usual workflow, where evidence is available. Record the following per issue and compare the batch at closeout.

| Measure | Proposed success criterion |
| --- | --- |
| Lead Claude effort | Less time spent on broad reading and context reconstruction. Record lead-session token usage if visible and comparable. Otherwise, record broad reads and clarifications as proxies and mark token savings unmeasured. |
| Owner effort | Fewer routine interventions per task, measured by requests to clarify assignments, relay context, or chase status. Track approval and design decisions separately. |
| Delivery and quality | At least two tasks reach independently reviewed, CI-passing PRs that meet their acceptance criteria. Record time to review-ready and substantive rework so any slowdown is visible. |
| Traceability | Each completed task links its issue, brief, PR, review, and checks. Review and merge authority follow the standing workflow. |

At batch closeout, record the results, gaps in the baseline, and the owner's choice to continue, adjust, or retire. Treat a missing baseline as inconclusive for the efficiency comparison.

## Retirement

1. Stop dispatching pilot work. Reassign open issues and PRs to the standing workflow or close them with a disposition. Record the next owner and the latest verified status for work that continues.
2. Preserve merged work, decisions, review evidence, and outstanding commitments in their usual records. Save a short closeout in the pilot tracking issue so the result survives removal of this folder.
3. Remove any pilot-only routing or access that was actually created. Verify that branches and worktrees contain no needed unmerged changes before cleanup. The owner can then retire the six automated Squad agents when ready.
4. Remove `experiments/squad/` through a normal PR. The lead Claude and standing OceanMail workflow continue. The folder removal leaves Git history and existing issues and PRs available.

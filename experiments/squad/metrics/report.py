#!/usr/bin/env python3
"""Read-only Squad performance report. Requires Python 3.10+ and Git."""

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import statistics
import subprocess
from urllib.parse import urlencode
from urllib.request import Request, urlopen

UTC = timezone.utc
ROOT = "experiments/squad"
PROJECT = "OceanMail/oceanmail-project"
API = f"https://api.github.com/repos/{PROJECT}"
ROW = re.compile(r"^\|\s*(\d{4}-\d{2}-\d{2} \d{2}:\d{2})Z?\s*\|", re.M)
CREDIT = {"delivery", "review", "release", "context", "dispatch", "liaison"}
BANDS = {"bounded", "integration", "milestone"}
KINDS = {"product", "reliability", "maintenance"}


def timestamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return (parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)).astimezone(UTC)


def utc(value):
    return value.strftime("%Y-%m-%d %H:%MZ") if value else "unknown"


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def roster_activity(ref, end):
    readme = git("show", f"{ref}:{ROOT}/README.md")
    roster_section = readme.split("| Role slot | Agent |", 1)[1].split("\n## ", 1)[0]
    roles = defaultdict(list)
    for row in roster_section.splitlines():
        if not row.startswith("|"):
            continue
        _, role, holders, _ = row.split("|")
        for agent in re.findall(r"`([\w-]+)`", holders):
            roles[agent].append(role.strip())
    activity = {}
    paths = git("ls-tree", "-r", "--name-only", ref, "--", f"{ROOT}/timesheets").splitlines()
    for path in paths:
        if not path.endswith(".md"):
            continue
        name = Path(path).stem
        times = [timestamp(value) for value in ROW.findall(git("show", f"{ref}:{path}"))]
        activity[name] = max((time for time in times if time < end), default=None)
    if "Jurgen-Work" in activity:
        roles.setdefault("Jurgen-Work", ["off Squad duty"])
    return roles, activity


def valid_link(value):
    return bool(re.fullmatch(
        r"https://github\.com/OceanMail/[\w.-]+/(?:issues|pull)/\d+(?:#[\w-]+)?",
        value, re.I))


def load_outcomes(path):
    rows = json.loads(path.read_text())
    seen = set()
    for row in rows:
        key = row["id"]
        if key in seen or row["band"] not in BANDS or row["type"] not in KINDS:
            raise ValueError(f"{key}: duplicate outcome or invalid band/type")
        seen.add(key)
        if not valid_link(row["evidence"]):
            raise ValueError(f"{key}: use an OceanMail GitHub issue or PR as evidence")
        if row.get("reviewed") and not valid_link(row.get("reviewed_evidence", "")):
            raise ValueError(f"{key}: reviewed milestone requires evidence")
        for field in ("owner_interventions", "rework", "regressions"):
            if field in row and not all(valid_link(link) for link in row[field]):
                raise ValueError(f"{key}: invalid evidence in {field}")
        for member, role, link in row["credits"]:
            if not member or role not in CREDIT or not valid_link(link):
                raise ValueError(f"{key}: incomplete agent attribution")
        dates = [timestamp(row[field]) for field in ("start", "reviewed", "accepted") if row.get(field)]
        if dates != sorted(dates):
            raise ValueError(f"{key}: milestone timestamps are out of order")
    return rows


def github_pages(path, **params):
    for page in range(1, 101):
        query = urlencode({**params, "page": page, "per_page": 100})
        request = Request(f"{API}/{path}?{query}", headers={"Accept": "application/vnd.github+json"})
        with urlopen(request, timeout=15) as response:
            rows = json.load(response)
        yield from rows
        if len(rows) < 100:
            return
    raise ValueError("GitHub result exceeded the page limit")


def hal_results(start, end):
    results = []
    # Labels are discovered from issues updated since the start of the window.
    # A response is dated by its signed comment, not the mutable issue timestamp.
    for label in ("hal-done", "hal-failed"):
        for issue in github_pages("issues", labels=label, state="all", since=start.isoformat()):
            if "pull_request" in issue:
                continue
            comments = github_pages(f"issues/{issue['number']}/comments")
            responses = [comment for comment in comments
                         if re.match(r"\*\*From:\*\* hal-agent\b", comment["body"], re.I)]
            if not responses:
                continue
            response = min(responses, key=lambda item: timestamp(item["created_at"]))
            when = timestamp(response["created_at"])
            if start <= when < end:
                results.append((label, issue, response, when))
    return results


def in_window(row, field, start, end):
    return bool(row.get(field) and start <= timestamp(row[field]) < end)


def median_minutes(rows, start_field, end_field):
    samples = [(timestamp(row[end_field]) - timestamp(row[start_field])).total_seconds() / 60
               for row in rows if row.get(start_field) and row.get(end_field)]
    return f"{statistics.median(samples):.1f} ({len(samples)})" if samples else "unknown (0)"


def pilot_activity(end):
    aliases = {"owner liaison": "dispatcher", "jurgen-work": "Jurgen-Work"}
    for comment in github_pages("issues/66/comments"):
        match = re.match(r"\*\*From:\*\* ([^.\n]+)", comment["body"])
        when = timestamp(comment["created_at"])
        if match and when < end:
            name = match[1].strip()
            yield aliases.get(name.casefold(), name), when


def covered_count(rows, field):
    measured = [len(set(row[field])) for row in rows if field in row]
    count = str(sum(measured)) if measured else "unknown"
    return f"{count} ({len(measured)}/{len(rows)} outcomes measured)"


def report(ref, start, end, outcomes, hal, comments):
    roles, activity = roster_activity(ref, end)
    for name, when in comments:
        if name in roles and (not activity.get(name) or activity[name] < when):
            activity[name] = when
    if hal:
        activity["hal-agent"] = max(when for _, _, _, when in hal)
    accepted = [row for row in outcomes if in_window(row, "accepted", start, end)]
    reviewed = [row for row in outcomes if in_window(row, "reviewed", start, end)]
    credits = defaultdict(Counter)
    for row in accepted:
        for agent, role in {(agent, role) for agent, role, _ in row["credits"]}:
            credits[agent][role] += 1

    print("# OceanMail Squad performance")
    print(f"\nWindow {utc(start)} through {utc(end)} (exclusive). [Roster snapshot]"
          f"(https://github.com/{PROJECT}/tree/{ref}/{ROOT}).")
    print("\nAccepted outcomes come from the supplied evidence ledger. "
          "Partial coverage is possible. Timesheets log activity when it changes. "
          "Recorded activity gives no measure of hours worked, utilization, or tokens. "
          "Rows with no attributable acceptance evidence show unknown.")
    print("\n## Agent activity and contributions to accepted outcomes\n")
    print("| Agent | Roster role at snapshot | Last record before window end | Accepted outcome credits |")
    print("| --- | --- | --- | --- |")
    for name in sorted(roles.keys() | activity.keys() | credits.keys(), key=str.casefold):
        credit = ", ".join(f"{role} {count}" for role, count in sorted(credits[name].items()))
        print(f"| {name} | {', '.join(roles.get(name, [])) or 'unknown'} | "
              f"{utc(activity.get(name))} | {credit or 'unknown'} |")

    print("\n## Accepted outcomes by scope and type\n")
    print("| Scope | Type | Accepted | Start → reviewed min (n) | Start → accepted min (n) | "
          "Reviewed → accepted min (n) |")
    print("| --- | --- | ---: | ---: | ---: | ---: |")
    for band, kind in sorted({(row["band"], row["type"]) for row in accepted}):
        group = [row for row in accepted if (row["band"], row["type"]) == (band, kind)]
        print(f"| {band} | {kind} | {len(group)} | {median_minutes(group, 'start', 'reviewed')} | "
              f"{median_minutes(group, 'start', 'accepted')} | "
              f"{median_minutes(group, 'reviewed', 'accepted')} |")
    if not accepted:
        print("| — | — | 0 recorded | unknown | unknown | unknown |")

    pending = [row for row in reviewed
               if not row.get("accepted") or timestamp(row["accepted"]) >= end]
    print(f"\n{len(accepted)} recorded acceptances. {len(pending)} recorded as independently reviewed "
          "and checks complete in the window, awaiting acceptance at its end.")
    print("\n## Outcome evidence\n")
    for row in accepted + pending:
        actors = ", ".join(f"[{name} ({role})]({link})" for name, role, link in row["credits"])
        carryover = (" · carried in" if row.get("start") and timestamp(row["start"]) < start else "")
        disposition = utc(timestamp(row["accepted"])) if row in accepted else "awaiting acceptance"
        print(f"- [{row['id']}]({row['evidence']}) · {disposition}{carryover} · "
              f"{actors or 'unknown attribution'}")
    print("\n## Owner effort and quality\n")
    print(f"- Owner interventions: {covered_count(accepted, 'owner_interventions')}.")
    print(f"- Substantive rework: {covered_count(accepted, 'rework')}.")
    mature = [row for row in accepted if timestamp(row["accepted"]) + timedelta(days=14) <= end]
    print(f"- 14-day regressions: {covered_count(mature, 'regressions')}. "
          f"{len(mature)}/{len(accepted)} acceptances have a full observation window.")
    print("- Token usage: unmeasured.")

    print("\n## hal-agent draft jobs\n")
    if hal is None:
        print("Unmeasured. Enable live GitHub reads with `--github`.")
    elif not hal:
        print("No signed draft job results found in the window.")
    else:
        for label, issue, response, when in sorted(hal, key=lambda item: item[3]):
            elapsed = (when - timestamp(issue["created_at"])).total_seconds() / 60
            test = " · smoke test" if "smoke test" in issue["title"].lower() else ""
            print(f"- [Job #{issue['number']}]({response['html_url']}) · {label}{test} · "
                  f"{utc(when)} · {elapsed:.1f} min from issue creation")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", default="FETCH_HEAD", help="fetched pilot ref or commit")
    parser.add_argument("--since", required=True, type=timestamp, help="inclusive UTC start")
    parser.add_argument("--until", type=timestamp, help="exclusive UTC end (default now)")
    parser.add_argument("--ledger", type=Path, default=Path(__file__).with_name("outcomes.json"))
    parser.add_argument("--github", action="store_true", help="include public signed pilot comments and HAL jobs")
    args = parser.parse_args()
    end = args.until or datetime.now(UTC)
    if args.since >= end:
        parser.error("--since must precede --until")
    try:
        ref = git("rev-parse", "--verify", f"{args.ref}^{{commit}}")
        outcomes = load_outcomes(args.ledger)
        hal = hal_results(args.since, end) if args.github else None
        comments = list(pilot_activity(end)) if args.github else []
        report(ref, args.since, end, outcomes, hal, comments)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError, IndexError) as error:
        parser.exit(1, f"report unavailable: {error}\n")


if __name__ == "__main__":
    main()

"""Report new Squad queue activity to the pilot tracking issue."""

import json
import os
import re
import subprocess
from pathlib import Path


PILOT_BRANCH = "docs/squad-pilot"
SQUAD = "experiments/squad"
TRACKER = 66
CURSOR = re.compile(r"<!-- oceanmail-squad-monitor: ([0-9a-f]{40}) -->\Z")
TIMESHEET = re.compile(r"experiments/squad/timesheets/([A-Za-z0-9-]+)\.md\Z")
ROW = re.compile(r"^\+\| \d{4}-\d{2}-\d{2} \d{2}:\d{2} \|[^|]+\|\s*(.*)")
SIGNALS = {
    "availability": re.compile(r"\bavailable for work\b", re.IGNORECASE),
    "owner approval needed": re.compile(r"\bowner approval needed\b", re.IGNORECASE),
    "token-limit handoff": re.compile(r"\btoken limit\b.{0,6}\bhandoff requested\b", re.IGNORECASE),
    "blocker": re.compile(r"(?:^\**|\*\*)\s*(?:blocked|blocker)\b", re.IGNORECASE),
}


def api(endpoint, *, method="GET", body=None, paginate=False):
    command = ["gh", "api", "--method", method, endpoint]
    if body is not None:
        command.extend(["-f", f"body={body}"])
    if paginate:
        command.extend(["--paginate", "--slurp"])
    result = subprocess.run(command, check=True, text=True, stdout=subprocess.PIPE)
    return json.loads(result.stdout)


def queue_changes(files, web_url, head):
    changes = []
    for file in files:
        name = file["filename"]
        if file["status"] == "removed":
            continue
        if name == f"{SQUAD}/ASSIGNMENTS.md":
            changes.append(f"- [Assignments updated]({web_url}/blob/{head}/{name}).")
            continue
        sheet = TIMESHEET.fullmatch(name)
        if not sheet:
            continue
        patch = file.get("patch")
        if patch is None:
            kinds = ["timesheet changed; inspect the diff"]
        else:
            reports = [match[1] for line in patch.splitlines() if (match := ROW.match(line))]
            kinds = [kind for kind, pattern in SIGNALS.items() if any(pattern.search(report) for report in reports)]
        if kinds:
            changes.append(f"- [{sheet[1]}]({web_url}/blob/{head}/{name}): {', '.join(kinds)}.")
    return changes


def latest_cursor(pages):
    for page in reversed(pages):
        for comment in reversed(page):
            if comment["user"]["login"] == "github-actions[bot]":
                marker = CURSOR.search(comment["body"].rstrip())
                if marker:
                    return comment, marker[1]
    return None, None


def summarize(text):
    with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8") as summary:
        summary.write(text + "\n")


def main():
    repository = os.environ["GITHUB_REPOSITORY"]
    web_url = f"{os.environ['GITHUB_SERVER_URL']}/{repository}"
    repo = f"repos/{repository}"
    tracker = f"{repo}/issues/{TRACKER}"
    dry_run = os.environ.get("DRY_RUN") == "true"
    if api(tracker)["state"] != "open":
        summarize("Squad tracker is closed.")
        return
    branches = api(f"{repo}/branches?per_page=100", paginate=True)
    head = next((branch["commit"]["sha"] for page in branches for branch in page
                 if branch["name"] == PILOT_BRANCH), None)
    if head is None:
        summarize("Squad pilot branch is absent.")
        return

    comments = f"{tracker}/comments"
    previous, previous_head = latest_cursor(api(f"{comments}?per_page=100", paginate=True))
    if previous_head == head:
        summarize("No Squad branch changes.")
        return
    if previous_head is None:
        lines = [f"- First check. [Review the active Squad folder]({web_url}/tree/{head}/{SQUAD})."]
    else:
        comparison = api(f"{repo}/compare/{previous_head}...{head}")
        if comparison["status"] != "ahead":
            raise RuntimeError("Squad branch diverged from the last checked commit; cursor preserved.")
        files = comparison["files"]
        if len(files) == 300:
            raise RuntimeError("GitHub comparison may have truncated changed files; cursor preserved.")
        lines = queue_changes(files, web_url, head)

    summarize("\n".join(lines) if lines else "No new assignments, availability or blockers.")
    if dry_run:
        return
    marker = f"<!-- oceanmail-squad-monitor: {head} -->"
    if lines:
        body = "**Squad queue monitor**\n\n" + "\n".join(lines) + f"\n\n{marker}"
        api(comments, method="POST", body=body)
    else:
        body = CURSOR.sub(marker, previous["body"].rstrip())
        api(f"{repo}/issues/comments/{previous['id']}", method="PATCH", body=body)


if __name__ == "__main__":
    main()

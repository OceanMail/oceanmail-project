import json
import subprocess
from collections import Counter


def gh(endpoint):
    try:
        output = subprocess.check_output(
            ["gh", "api", endpoint], stderr=subprocess.DEVNULL
        )
        return json.loads(output)
    except (subprocess.CalledProcessError, OSError, ValueError):
        return None


for repo in ["station", "desktop", "research", "project", "server", "security", "infrastructure"]:
    path = f"repos/OceanMail/oceanmail-{repo}"
    prs = gh(f"{path}/pulls?state=open&per_page=100")
    if prs is None:
        print(f"## {repo}: no access")
        continue

    for pr in sorted(prs, key=lambda pr: pr["number"]):
        details = gh(f"{path}/pulls/{pr['number']}")
        mergeable_state = (details or {}).get("mergeable_state") or "unknown"

        checks = gh(f"{path}/commits/{pr['head']['sha']}/check-runs?per_page=100")
        if checks is None:
            ci_state = "ci-unknown"
        else:
            counts = Counter(
                check["conclusion"] or check["status"] for check in checks["check_runs"]
            )
            ci_state = ",".join(f"{state}:{count}" for state, count in sorted(counts.items()))
            ci_state = ci_state or "no-ci"

        print("\t".join([
            repo,
            str(pr["number"]),
            "draft" if pr["draft"] else "ready",
            pr["base"]["ref"],
            mergeable_state,
            ci_state,
            pr["created_at"][:16],
            pr["title"],
        ]))

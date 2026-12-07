import json,subprocess,sys
def gh(*a):
    try: return json.loads(subprocess.check_output(["gh","api",*a],stderr=subprocess.DEVNULL))
    except Exception: return None
out=[]
for r in ["station","desktop","research","project","server","security","infrastructure"]:
    prs=gh(f"repos/OceanMail/oceanmail-{r}/pulls?state=open&per_page=100")
    if prs is None: print(f"## {r}: no access"); continue
    for p in sorted(prs,key=lambda x:x["number"]):
        d=gh(f"repos/OceanMail/oceanmail-{r}/pulls/{p['number']}")
        cr=gh(f"repos/OceanMail/oceanmail-{r}/commits/{p['head']['sha']}/check-runs?per_page=100") or {"check_runs":[]}
        c={}
        for x in cr["check_runs"]:
            k=x["conclusion"] or x["status"]; c[k]=c.get(k,0)+1
        print("\t".join(map(str,[r,p["number"],"draft" if p["draft"] else "ready",p["base"]["ref"],d["mergeable_state"],",".join(f"{k}:{v}" for k,v in sorted(c.items())) or "no-ci",p["created_at"][:16],p["title"]])))

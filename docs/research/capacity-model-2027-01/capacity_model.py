#!/usr/bin/env python3
"""OceanGrid capacity model (project #207). MODEL only: no radio, no simulator run.

    python3 capacity_model.py                 # the full report tables (Markdown)
    python3 capacity_model.py --case mid --fleet 50000
    python3 capacity_model.py --case mid --set msg_kib=2 --set channels=64 --fleet 20000

Every input is a named parameter below with its source. Labels:
  MEAS-SIM  measured in the S0 simulator (Mercury 2433fa0d, Watterson channel). Not on-air evidence.
  MODEL     calculated from other numbers, in this script or in a cited report.
  ASSUME    an assumption made to get a number. Change it and the answer changes.
  DESIGN    a value set by a proposed design (ADR-032), not a measurement.
Standard library only; the output is the same on every run.
"""
import argparse
import math

# --- Session time on one channel (MEAS-SIM, fitted here) ---------------------
# Channel occupancy of one OCP session = OVERHEAD + KiB * PER_KIB, fitted by least
# squares to the OCP 0.1 C4 matrix (small, medium and burst20 workloads, seeds 1-4,
# 0 late blocks): oceanmail-research transport-measurement-2026-12-04/
# s0-results-ocp-2026-12/matrix-summary.csv. The 100 KiB attachment is left out:
# mail here is 1 to 10 KiB, and on `poor` the attachment ran at 2x the burst's rate.
# tier01 (0 dB) has no OCP run: it is `poor` times 1.15, the ratio of the 2 KiB
# session channel time at 0 dB (175-188 s) to `poor` (140-176 s) in station
# lab/s0-sim/grid/ONE2MANY.md section 4 (MODEL from MEAS-SIM).
LEVELS = ("good", "moderate", "poor", "tier01")
OVERHEAD_S = {"good": 72.6, "moderate": 51.7, "poor": 75.0, "tier01": 86.3}
PER_KIB_S = {"good": 1.47, "moderate": 4.83, "poor": 14.04, "tier01": 16.15}

# Presence or CQ frame on DATAC16: 3.7 s of air (MEAS-SIM, ONE2MANY.md section 1).
PRESENCE_S = 3.7
# Air per member when a Station joins with an active query: 255 s at 40 Stations
# (MODEL, station lab/s0-sim/grid/REPORT.md), so about 6.4 s per member.
JOIN_S_PER_MEMBER = 6.4

# --- Ocean areas (ASSUME) ---------------------------------------------------
# Share of the fleet and a rough centre (lat, lon). The split is a guess at where
# cruising boats are, uneven on purpose; no survey was used.
AREAS = {
    "Caribbean and West Atlantic": (0.28, 15, -65),
    "Mediterranean": (0.22, 38, 15),
    "North Atlantic and Europe coast": (0.08, 45, -20),
    "Northeast Pacific (Alaska to Mexico)": (0.12, 40, -130),
    "South Pacific": (0.10, -18, -160),
    "Southeast Asia and Australia": (0.10, -10, 120),
    "Indian Ocean and Red Sea": (0.06, -5, 65),
    "South Atlantic": (0.04, -20, -15),
}

# --- Cases: low (light load, optimistic), mid, high (heavy load, pessimistic) -----
# Each key: (low, mid, high), label, source.
PARAMS = {
    "offline_share": ((0.2, 0.4, 0.7), "ASSUME", "share of boats with no Internet at sea (Starlink uptake unknown)"),
    "msgs_per_day": ((2, 5, 10), "ASSUME", "messages per boat per day, both directions; #207 used 2"),
    "msg_kib": ((2, 4, 10), "ASSUME", "mean message size after compression; research 9.1 assumed 30 KB/day per boat"),
    "msgs_per_session": ((2, 2, 1), "ASSUME", "messages carried in one session (batching)"),
    "signal_mix": (((0.4, 0.3, 0.2, 0.1), (0.25, 0.3, 0.3, 0.15), (0.1, 0.2, 0.4, 0.3)), "ASSUME",
                   "share of sessions at good / moderate / poor / tier01"),
    "relayed_share": ((0.1, 0.25, 0.5), "ASSUME", "share of messages that need a relay to reach a gateway"),
    "relay_hops": ((2, 2, 3), "ASSUME", "HF hops for a relayed message, the last one to the gateway included"),
    "copies": ((1, 2, 3), "DESIGN", "relays the origin hands an item to (ADR-032 decision 12: 2, at most 3)"),
    "control_cap": ((0.10, 0.10, 0.10), "DESIGN", "control share of a channel (ADR-032 decision 14)"),
    "presence_period_s": ((1500, 900, 600), "ASSUME", "presence interval needed for discovery (REPORT.md: 600 s too slow passively)"),
    "group_size": ((20, 20, 20), "DESIGN", "Stations per calling channel (ADR-032 decision 17)"),
    "moves_per_day": ((0.05, 0.1, 0.3), "ASSUME", "group changes (joins) per boat per day"),
    "usable_hours": ((20, 16, 12), "ASSUME", "hours a day a channel reaches its area (research 9.1: 12-20)"),
    "utilisation": ((0.5, 0.4, 0.3), "ASSUME", "busy share reachable with collisions and gaps (research 9.1: 30-50 %)"),
    "channels": ((64, 30, 10), "ASSUME", "legal 2.4 kHz channels in the catalog; OPEN (research 3.1)"),
    "reuse_km": ((4000, 6000, 10000), "ASSUME", "areas closer than this cannot use the same channel at once"),
    "gateways_per_area": ((5, 3, 1), "ASSUME", "shore gateways (one transceiver each) per ocean area"),
    "internet_gateway_share": ((0.0, 0.0, 0.0), "ASSUME", "share of Internet boats that act as gateways (a fix below)"),
    "dir_churn": ((0.2, 0.5, 1.0), "ASSUME", "directory entries that change per boat per day"),
    "dir_entry_bytes": ((100, 150, 250), "ASSUME", "bytes per directory change"),
    "dir_entries": ((0, 0, 0), "DESIGN", "0: every change worldwide goes to every Station; n: only n needed entries"),
    "overhead_scale": ((1.0, 1.0, 1.0), "MEAS-SIM", "multiplier on session overhead (simulator vs on air)"),
    "per_kib_scale": ((1.0, 1.0, 1.0), "MEAS-SIM", "multiplier on per-KiB time (simulator vs on air)"),
}
CASES = ("low", "mid", "high")
SENS_BASE = {"dir_entries": 50}  # the full directory swamps every other input
FLEETS = (100, 1000, 5000, 10000, 20000, 50000, 100000)
RESOURCES = ("mail airtime", "control airtime", "calling channels", "legal channels", "gateways", "directory updates")


def case(name, **over):
    i = CASES.index(name)
    p = {k: v[0][i] for k, v in PARAMS.items()}
    p.update(over)
    return p


def km(a, b):
    (la1, lo1), (la2, lo2) = [(math.radians(x), math.radians(y)) for x, y in (a, b)]
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def neighbours(reuse_km):
    c = {n: (v[1], v[2]) for n, v in AREAS.items()}
    return {a: [b for b in AREAS if km(c[a], c[b]) < reuse_km] for a in AREAS}


def session_s(p):
    """Mean channel time per message, and the mean per-KiB time, over the signal mix."""
    bm = max(1, min(p["msgs_per_session"], p["msgs_per_day"]))
    t = kib = 0.0
    for w, lv in zip(p["signal_mix"], LEVELS):
        o, r = OVERHEAD_S[lv] * p["overhead_scale"], PER_KIB_S[lv] * p["per_kib_scale"]
        t += w * (o / bm + p["msg_kib"] * r)
        kib += w * r
    return t, kib


def evaluate(p, fleet):
    """Ratios of need to what is there, per area and resource. Above 1 runs out."""
    cap_s = 86400 * p["usable_hours"] / 24 * p["utilisation"] * (1 - p["control_cap"])
    t_msg, r_kib = session_s(p)
    hf_hops = (1 - p["relayed_share"]) + p["relayed_share"] * p["copies"] * p["relay_hops"]
    gw_hops = (1 - p["relayed_share"]) + p["relayed_share"] * p["copies"]
    dir_n = p["dir_entries"] or fleet
    dir_s = dir_n * p["dir_churn"] * p["dir_entry_bytes"] / 1024 * r_kib  # per Station per day, in open sessions
    area = {}
    for a, (share, _, _) in AREAS.items():
        n = fleet * share
        off, on = n * p["offline_share"], n * (1 - p["offline_share"])
        groups = math.ceil(off / p["group_size"]) if off >= 1 else 0
        g = off / groups if groups else 0.0
        mail = g * p["msgs_per_day"] * hf_hops * t_msg / cap_s
        dirr = g * dir_s / cap_s
        ctrl = (g * PRESENCE_S / p["presence_period_s"] + g * p["moves_per_day"] * g * JOIN_S_PER_MEMBER / 86400) / p["control_cap"]
        gws = p["gateways_per_area"] + on * p["internet_gateway_share"]
        gw = off * p["msgs_per_day"] * gw_hops * t_msg / (gws * cap_s) if gws else math.inf
        area[a] = dict(groups=groups, mail=mail, ctrl=ctrl, dir=dirr, gw=gw, off=off)
    nb = neighbours(p["reuse_km"])
    out = {}
    for a, v in area.items():
        calling = sum(area[b]["groups"] for b in nb[a]) / p["channels"]
        legal = sum(area[b]["groups"] * area[b]["mail"] for b in nb[a]) / p["channels"]
        dirr = sum(area[b]["groups"] * area[b]["dir"] for b in nb[a]) / p["channels"]
        need = sum(area[b]["groups"] * max(1.0, area[b]["mail"] + area[b]["dir"]) for b in nb[a])
        out[a] = {"mail airtime": v["mail"], "control airtime": v["ctrl"], "calling channels": calling,
                  "legal channels": legal, "gateways": v["gw"], "directory updates": dirr,
                  "_groups": v["groups"], "_off": v["off"], "_need": need}
    return out


def need(p, fleet):
    """Channels needed at once in the worst interference region: one per group, more
    where a group's mail and directory traffic fill more than one channel."""
    return max(v["_need"] for v in evaluate(p, fleet).values())


def rough_checks():
    """The two rough figures in #207, recomputed."""
    L = ["| One 2 KiB message per session | channel s | a day, channel busy 24 h | a day, 16 h at 40 % (mid) |",
         "|---|---|---|---|"]
    mid = case("mid")
    frac = mid["usable_hours"] / 24 * mid["utilisation"] * (1 - mid["control_cap"])
    for lv in ("poor", "tier01"):
        t = OVERHEAD_S[lv] + 2 * PER_KIB_S[lv]
        L.append(f"| OCP, `{lv}` (MODEL from MEAS-SIM) | {t:.0f} | {86400 / t:.0f} | {86400 * frac / t:.0f} |")
    for lo, hi in ((175, 188),):
        L.append(f"| bare Mercury session at 0 dB, ONE2MANY.md (MEAS-SIM) | {lo}-{hi} | {86400 / hi:.0f}-{86400 / lo:.0f} | "
                 f"{86400 * frac / hi:.0f}-{86400 * frac / lo:.0f} |")
    t = OVERHEAD_S["tier01"] + 2 * PER_KIB_S["tier01"]
    per = 86400 * frac / t
    L.append(f"\n10,000 boats without Internet at 2 messages a day, one message per session at `tier01`, no relay: "
             f"{20000 / per:.0f} channels at the mid usable time (the #207 estimate was 41 at 490 a day).")
    return "\n".join(L)


def worst(res):
    """Per resource, the worst area and its ratio."""
    return {r: max(((v[r], a) for a, v in res.items()), key=lambda x: x[0]) for r in RESOURCES}


def first_out(res):
    w = worst(res)
    r = max(RESOURCES, key=lambda k: w[k][0])
    return r, w[r][0], w[r][1]


def max_fleet(p, hi=2_000_000):
    """Largest fleet, below the smallest fleet at which something runs out.

    Need does not only rise with the fleet: each new group makes the groups
    smaller, so control airtime drops a little. So this scans upward (steps of
    10 boats to 10,000, then 0.5 %) and stops at the first fleet that runs out,
    rather than searching for one boundary."""
    n, last = 10, 0
    while n <= hi:
        if max(worst(evaluate(p, n)).values())[0] > 1:
            return last
        last = n
        n = n + 10 if n < 10000 else int(n * 1.005)
    return None


def fmt_n(n):
    if n is None:
        return "over 2,000,000"
    if n == 0:
        return "none (runs out at any size)"
    d = 10 ** max(0, len(str(n)) - 2)
    return f"{(n // d) * d:,}"


def fmt_r(x):
    return "inf" if x == math.inf else (f"{x:.2f}" if x < 10 else f"{x:.0f}")


def report():
    L = ["# Capacity model results (#207)\n",
         "**MODEL.** Generated by `python3 capacity_model.py`; do not edit by hand. Inputs and sources: [README.md](README.md).\n",
         "## The rough figures in #207, recomputed\n", rough_checks()]
    L.append("\n## Per-message channel time (MODEL from MEAS-SIM)\n")
    L.append("| Case | channel s per message | HF hops per message | one channel, messages a day |")
    L.append("|---|---|---|---|")
    for c in CASES:
        p = case(c)
        t, _ = session_s(p)
        cap = 86400 * p["usable_hours"] / 24 * p["utilisation"] * (1 - p["control_cap"])
        hops = (1 - p["relayed_share"]) + p["relayed_share"] * p["copies"] * p["relay_hops"]
        L.append(f"| {c} | {t:.0f} | {hops:.2f} | {cap / t:.0f} |")

    L.append("\n## What runs out first (worst area; ratio of need to what is there, above 1 runs out)\n")
    L.append("| Fleet | " + " | ".join(CASES) + " |")
    L.append("|---|" + "---|" * len(CASES))
    for n in FLEETS:
        row = []
        for c in CASES:
            r, x, a = first_out(evaluate(case(c), n))
            row.append(f"{r} {fmt_r(x)}" + (" (OK)" if x <= 1 else ""))
        L.append(f"| {n:,} | " + " | ".join(row) + " |")

    for c in CASES:
        L.append(f"\n### All ratios, {c} case (worst area)\n")
        L.append("| Fleet | " + " | ".join(RESOURCES) + " | groups (worst area) | channels needed (worst region) |")
        L.append("|---|" + "---|" * (len(RESOURCES) + 2))
        for n in FLEETS:
            res = evaluate(case(c), n)
            w = worst(res)
            g = max(v["_groups"] for v in res.values())
            L.append(f"| {n:,} | " + " | ".join(fmt_r(w[r][0]) for r in RESOURCES) + f" | {g} | {need(case(c), n):,.0f} |")
        L.append(f"\nLargest fleet with nothing run out: {fmt_n(max_fleet(case(c)))}.")

    L.append("\n## Fixes, mid case\n")
    base = case("mid")
    fixes = fix_list(base)
    L.append("| Fix | largest fleet | channels needed at 10,000 | at 50,000 | first to run out at 50,000 | ratio |")
    L.append("|---|---|---|---|---|---|")
    for name, p in fixes:
        r, x, a = first_out(evaluate(p, 50000))
        L.append(f"| {name} | {fmt_n(max_fleet(p))} | {need(p, 10000):,.0f} | {need(p, 50000):,.0f} | {r} ({a}) | {fmt_r(x)} |")

    L.append("\n## Sensitivity: mid case with the needed-only directory (50 entries), one input at a time to its low and high value\n")
    L.append("| Input | largest fleet at low value | at high value | spread | channels needed at 10,000, low / high value |")
    L.append("|---|---|---|---|---|")
    rows = []
    for k, (vals, label, _) in PARAMS.items():
        if k in ("control_cap", "group_size", "internet_gateway_share", "dir_entries"):  # fixed by design or a fix
            continue
        lo_v, hi_v = vals[0], vals[2]
        if k in ("overhead_scale", "per_kib_scale"):
            lo_v, hi_v = 0.7, 1.5
        a, b = max_fleet(case("mid", **dict(SENS_BASE, **{k: lo_v}))), max_fleet(case("mid", **dict(SENS_BASE, **{k: hi_v})))
        a2, b2 = a if a is not None else 2_000_000, b if b is not None else 2_000_000
        ca, cb = need(case("mid", **dict(SENS_BASE, **{k: lo_v})), 10000), need(case("mid", **dict(SENS_BASE, **{k: hi_v})), 10000)
        rows.append((abs(math.log10(max(a2, 1)) - math.log10(max(b2, 1))), k, a, b, ca, cb))
    for s, k, a, b, ca, cb in sorted(rows, reverse=True):
        L.append(f"| `{k}` | {fmt_n(a)} | {fmt_n(b)} | x{10 ** s:.1f} | {ca:,.0f} / {cb:,.0f} |")
    return "\n".join(L)


def fix_list(base):
    better = {"good": "good", "moderate": "good", "poor": "moderate", "tier01": "poor"}
    mix = [0.0] * 4
    for w, lv in zip(base["signal_mix"], LEVELS):
        mix[LEVELS.index(better[lv])] += w
    fixes = [
        ("none (mid case)", {}),
        ("more gateways (3 to 9 per area)", {"gateways_per_area": 9}),
        ("Internet boats as gateways (2 % of them)", {"internet_gateway_share": 0.02}),
        ("smaller messages (4 to 2 KiB)", {"msg_kib": 2}),
        ("better signal (each session one level up)", {"signal_mix": tuple(mix)}),
        ("more channels (30 to 64)", {"channels": 64}),
        ("fewer copies (2 to 1)", {"copies": 1}),
        ("directory entries only where needed (50 per Station)", {"dir_entries": 50}),
    ]
    allf = {}
    for _, o in fixes:
        allf.update(o)
    fixes.append(("all of these together", allf))
    fixes.append(("needed-only directory and Internet-boat gateways", {"dir_entries": 50, "internet_gateway_share": 0.02}))
    return [(n, dict(base, **o)) for n, o in fixes]


def params_table():
    L = ["| Input | low | mid | high | label | source |", "|---|---|---|---|---|---|"]
    for k, (v, label, src) in PARAMS.items():
        L.append(f"| `{k}` | {v[0]} | {v[1]} | {v[2]} | {label} | {src} |")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--case", choices=CASES)
    ap.add_argument("--fleet", type=int)
    ap.add_argument("--set", action="append", default=[], help="key=value, a Python literal")
    ap.add_argument("--params", action="store_true", help="print the inputs table")
    a = ap.parse_args()
    if a.params:
        print(params_table())
        return
    if a.case:
        import ast
        over = {k: ast.literal_eval(v) for k, v in (s.split("=", 1) for s in a.set)}
        p = case(a.case, **over)
        fleets = [a.fleet] if a.fleet else FLEETS
        for n in fleets:
            res = evaluate(p, n)
            r, x, ar = first_out(res)
            print(f"fleet {n:,}: first to run out {r} {fmt_r(x)} in {ar}")
            for area, v in res.items():
                print(f"  {area}: HF Stations {v['_off']:.0f}, groups {v['_groups']}, "
                      + ", ".join(f"{k} {fmt_r(v[k])}" for k in RESOURCES))
        print(f"largest fleet with nothing run out: {fmt_n(max_fleet(p))}")
        return
    print(report())


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Pick the pilot-16: top Wave-1 entities across the first five template
families, spanning ≥6 metros and both build types (per ACTION_PLAN Phase 1).

Writes data/pilot-16.json. Deterministic given the registry.
"""

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = json.loads((ROOT / "data" / "registry-index.json").read_text(encoding="utf-8"))

QUOTA = {
    "roofing-exteriors": 4,
    "hvac": 3,
    "plumbing": 3,
    "electrical": 3,
    "auto-services": 3,
}
MIN_METROS = 6
MIN_NEW_BUILDS = 3


def main():
    picked = []
    for family, quota in QUOTA.items():
        pool = sorted(
            (e for e in INDEX if e["family"] == family and e["wave"] == 1),
            key=lambda e: -(e["overall"] or 0))
        chosen = []
        for e in pool:
            if len(chosen) == quota:
                break
            # Prefer spreading metros inside a family too.
            if any(c["metro"] == e["metro"] for c in chosen) and \
                    any(x["metro"] != e["metro"] for x in pool[pool.index(e) + 1:quota + 8]):
                continue
            chosen.append(e)
        chosen += [e for e in pool if e not in chosen][: quota - len(chosen)]
        picked += chosen

    # Ensure the new-build quota by swapping in the best-scoring Wave-1
    # new-builds from the same families for the lowest-scoring rebuilds.
    def new_builds():
        return [e for e in picked if e["build_type"] == "new"]

    if len(new_builds()) < MIN_NEW_BUILDS:
        candidates = sorted(
            (e for e in INDEX
             if e["family"] in QUOTA and e["wave"] == 1
             and e["build_type"] == "new" and e not in picked),
            key=lambda e: -(e["overall"] or 0))
        for cand in candidates:
            if len(new_builds()) >= MIN_NEW_BUILDS:
                break
            swappable = sorted(
                (e for e in picked
                 if e["build_type"] == "rebuild" and e["family"] == cand["family"]),
                key=lambda e: (e["overall"] or 0))
            if swappable:
                picked.remove(swappable[0])
                picked.append(cand)

    metros = Counter(e["metro"] for e in picked)
    assert len(picked) == 16, f"picked {len(picked)}"
    assert len(metros) >= MIN_METROS, f"only {len(metros)} metros"

    out = {
        "criteria": {
            "wave": 1,
            "families": QUOTA,
            "min_metros": MIN_METROS,
            "min_new_builds": MIN_NEW_BUILDS,
        },
        "metro_spread": dict(metros.most_common()),
        "build_types": dict(Counter(e["build_type"] for e in picked)),
        "entities": [
            {"slug": e["slug"], "name": e["name"], "family": e["family"],
             "metro": e["metro"], "overall": e["overall"],
             "build_type": e["build_type"], "tier": e["tier"]}
            for e in sorted(picked, key=lambda e: (e["family"], -(e["overall"] or 0)))
        ],
    }
    path = ROOT / "data" / "pilot-16.json"
    path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"pilot-16 → {path}")
    print(f"  metros: {len(metros)}  new builds: {len(new_builds())}")
    for e in out["entities"]:
        print(f"  {e['family']:<18} {e['overall']:<6} {e['metro']:<16} {e['name']}")


if __name__ == "__main__":
    main()

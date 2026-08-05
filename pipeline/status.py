#!/usr/bin/env python3
"""Pipeline progress report from the registry (single source of truth).

Usage:
    python3 pipeline/status.py            # print summary
    python3 pipeline/status.py --csv      # data/reports/status.csv for outreach
"""

import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "data" / "registry"


def load():
    for path in sorted(REGISTRY.glob("*.json")):
        yield json.loads(path.read_text(encoding="utf-8"))


def main():
    entities = list(load())
    by_status = Counter(e["pipeline"]["status"] for e in entities)
    by_wave_status = Counter(
        (e["commercial"]["wave"], e["pipeline"]["status"]) for e in entities)

    print(f"Entities: {len(entities)}")
    print("\nPipeline status:")
    for status, n in by_status.most_common():
        print(f"  {status:<10} {n}")
    print("\nBy wave:")
    for wave in (1, 2, 3):
        row = {s: n for (w, s), n in by_wave_status.items() if w == wave}
        total = sum(row.values())
        if total:
            detail = ", ".join(f"{s}: {n}" for s, n in sorted(row.items()))
            print(f"  Wave {wave} ({total}): {detail}")

    if "--csv" in sys.argv:
        out = ROOT / "data" / "reports" / "status.csv"
        with out.open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["slug", "name", "metro", "trade", "wave", "tier",
                        "status", "theme", "preview_url", "updated_at",
                        "source_file", "source_row"])
            for e in entities:
                w.writerow([
                    e["slug"], e["identity"]["name"], e["identity"]["metro"],
                    e["identity"]["trade_label"], e["commercial"]["wave"],
                    e["commercial"]["tier"], e["pipeline"]["status"],
                    e["pipeline"].get("theme") or "",
                    e["pipeline"].get("preview_url") or "",
                    e["pipeline"]["updated_at"],
                    e["provenance"]["source_file"], e["provenance"]["source_row"],
                ])
        print(f"\nCSV → {out}")


if __name__ == "__main__":
    main()

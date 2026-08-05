#!/usr/bin/env python3
"""Build every generated site (or a named subset) through the factory.

Usage:
    python3 pipeline/build_batch.py            # all of sites/*
    python3 pipeline/build_batch.py slug1 slug2

Each entity builds to dist/<slug>/ and its registry status advances to
`built`. Build failures don't stop the batch; they're reported at the end
and exit non-zero.
"""

import json
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITES = ROOT / "sites"
FACTORY = ROOT / "factory"
REGISTRY = ROOT / "data" / "registry"


def build(slug):
    proc = subprocess.run(
        ["npm", "run", "--silent", "build"],
        cwd=FACTORY,
        env={**__import__("os").environ, "SITE_SLUG": slug},
        capture_output=True,
        text=True,
    )
    return proc.returncode == 0, proc.stdout + proc.stderr


def main():
    slugs = sys.argv[1:] or sorted(
        p.name for p in SITES.iterdir() if (p / "config.json").exists()
    )
    if not slugs:
        sys.exit("Nothing to build — run pipeline/generate.py first.")

    failures = []
    for slug in slugs:
        ok, output = build(slug)
        if ok:
            reg_path = REGISTRY / f"{slug}.json"
            if reg_path.exists():
                entity = json.loads(reg_path.read_text(encoding="utf-8"))
                if entity["pipeline"]["status"] in ("queued", "generated"):
                    entity["pipeline"]["status"] = "built"
                entity["pipeline"]["updated_at"] = date.today().isoformat()
                reg_path.write_text(
                    json.dumps(entity, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8")
            print(f"✓ {slug}")
        else:
            failures.append(slug)
            print(f"✗ {slug}\n{output[-1200:]}")

    print(f"\n{len(slugs) - len(failures)}/{len(slugs)} built → dist/")
    if failures:
        sys.exit(f"Failed: {', '.join(failures)}")


if __name__ == "__main__":
    main()

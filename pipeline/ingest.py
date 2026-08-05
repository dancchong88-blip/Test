#!/usr/bin/env python3
"""Ingest the two SMB lead spreadsheets into the canonical entity registry.

Usage:
    python3 pipeline/ingest.py <curated_trades.xlsx> <contractor_leads.xlsx>

Outputs (git-tracked):
    data/registry/<slug>.json    one canonical record per unique entity
    data/registry-index.json     compact index for pipeline tooling
    data/reports/ingest-report.md  validation, dedup, and mapping report

The spreadsheets themselves stay outside the repo; this script records their
filenames and SHA-256 hashes in the report for provenance.
"""

import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import openpyxl

REPO_ROOT = Path(__file__).resolve().parent.parent
REGISTRY_DIR = REPO_ROOT / "data" / "registry"
REPORTS_DIR = REPO_ROOT / "data" / "reports"
INDEX_PATH = REPO_ROOT / "data" / "registry-index.json"

# Trade label -> template family (see ACTION_PLAN.md section 2).
FAMILY_MAP = {
    "roofing": "roofing-exteriors",
    "siding": "roofing-exteriors",
    "gutters": "roofing-exteriors",
    "hvac": "hvac",
    "plumbing/hvac": "hvac",
    "hvac/plumbing": "hvac",
    "plumbing": "plumbing",
    "electrical": "electrical",
    "auto repair": "auto-services",
    "auto detailing": "auto-services",
    "auto glass": "auto-services",
    "realtor/real estate": "real-estate",
    "real estate": "real-estate",
    "cleaning/housekeeping": "cleaning",
    "cleaning": "cleaning",
    "janitorial": "cleaning",
    "power washing/exterior cleaning": "cleaning",
    "power washing": "cleaning",
    "window cleaning": "cleaning",
    "landscaping/lawn/tree": "landscaping-tree",
    "landscaping": "landscaping-tree",
    "lawn care": "landscaping-tree",
    "tree service": "landscaping-tree",
    "irrigation": "landscaping-tree",
    "painting/drywall": "painting-finishes",
    "painting": "painting-finishes",
    "drywall": "painting-finishes",
    "general/other contractor": "build-remodel",
    "handyman/general contractor": "build-remodel",
    "handyman": "build-remodel",
    "remodeling/gc": "build-remodel",
    "remodeling": "build-remodel",
    "general contractor": "build-remodel",
    "gc": "build-remodel",
    "construction": "build-remodel",
    "pest control": "pest-control",
    "garage door": "specialty-install",
    "fencing": "specialty-install",
    "flooring": "specialty-install",
    "masonry/concrete": "specialty-install",
    "masonry": "specialty-install",
    "concrete": "specialty-install",
    "paving": "specialty-install",
    "pool services": "specialty-install",
    "pool": "specialty-install",
    "appliance repair": "specialty-install",
    "locksmith": "specialty-install",
    "glass": "specialty-install",
    "insulation": "specialty-install",
    "waterproofing": "specialty-install",
    "foundation": "specialty-install",
    "solar": "specialty-install",
    "septic": "plumbing",
    "excavation": "plumbing",
    "restoration": "build-remodel",
    "deck": "build-remodel",
    "windows/doors": "specialty-install",
    "windows": "specialty-install",
}
FALLBACK_FAMILY = "specialty-install"


def norm_phone(value):
    if not value:
        return None
    digits = re.sub(r"\D", "", str(value))
    return digits[-10:] if len(digits) >= 10 else None


def norm_domain(value):
    if not value:
        return None
    s = str(value).strip().lower()
    if not s or s in {"none", "n/a", "-", "no website"}:
        return None
    s = re.sub(r"^https?://", "", s).replace("www.", "", 1).rstrip("/")
    s = s.split("/")[0].split("?")[0]
    # Platform pages (facebook, yelp, ...) are presence, not owned domains.
    if not s or "." not in s:
        return None
    return s


PLATFORM_HOSTS = (
    "facebook.com", "yelp.com", "google.com", "angi.com", "homeadvisor.com",
    "thumbtack.com", "instagram.com", "nextdoor.com", "linkedin.com",
    "yellowpages.com", "bbb.org", "houzz.com", "porch.com",
)


def is_platform(domain):
    return bool(domain) and any(domain == h or domain.endswith("." + h) for h in PLATFORM_HOSTS)


def slugify(name, city):
    base = f"{name} {city or ''}".lower()
    base = unicodedata.normalize("NFKD", base).encode("ascii", "ignore").decode()
    base = re.sub(r"[^a-z0-9]+", "-", base).strip("-")
    return re.sub(r"-{2,}", "-", base)[:70].rstrip("-")


def family_for(trade):
    if not trade:
        return FALLBACK_FAMILY, False
    key = str(trade).strip().lower()
    if key in FAMILY_MAP:
        return FAMILY_MAP[key], True
    for label, fam in FAMILY_MAP.items():
        if label in key:
            return fam, True
    return FALLBACK_FAMILY, False


def wave_number(text):
    m = re.search(r"wave\s*(\d)", str(text or ""), re.I)
    return int(m.group(1)) if m else None


def num(value):
    if isinstance(value, (int, float)):
        return value
    if value is None:
        return None
    try:
        return float(re.sub(r"[^\d.\-]", "", str(value)))
    except ValueError:
        return None


def clean(value):
    if value is None:
        return None
    s = str(value).strip()
    if s in {"", "—", "-", "–", "N/A", "n/a", "None", "none", "?"}:
        return None
    return s


def find_header_row(ws, probe="Business", max_scan=10):
    for r in range(1, max_scan + 1):
        values = [c.value for c in ws[r]]
        if probe in values:
            return r, {str(v).strip(): i for i, v in enumerate(values) if v is not None}
    raise ValueError(f"Header row with '{probe}' not found in sheet '{ws.title}'")


def sheet_records(path, sheet_name):
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb[sheet_name]
    header_row, columns = find_header_row(ws)
    records = []
    for idx, row in enumerate(ws.iter_rows(min_row=header_row + 1, values_only=True), start=header_row + 1):
        rec = {col: (row[i] if i < len(row) else None) for col, i in columns.items()}
        if rec.get("Business"):
            records.append((idx, rec.get))
    return records


def parse_curated(path):
    """List 1: SMB_Curated_Trades_List — 'Core by Wave' sheet."""
    entities = []
    for row_no, get in sheet_records(path, "Core by Wave (1,130)"):
        name = clean(get("Business"))
        city = clean(get("City / Location"))
        trade = clean(get("Trade"))
        family, mapped = family_for(trade)
        solutions = str(get("Recommended Solutions") or "").lower()
        build_type = "new" if ("first website" in solutions or "new website" in solutions) else "rebuild"
        domain = norm_domain(get("Website"))
        entities.append({
            "identity": {
                "name": name,
                "trade_label": trade,
                "template_family": family,
                "trade_mapped": mapped,
                "metro": clean(get("Metro")),
                "city_state": city,
                "phone": clean(get("Phone")),
                "phone_norm": norm_phone(get("Phone")),
                "owner": clean(get("Owner / Principal")),
            },
            "digital": {
                "domain": None if is_platform(domain) else domain,
                "platform_only": is_platform(domain),
                "website_status": None,
                "build_type": build_type,
                "recommended_solutions": clean(get("Recommended Solutions")),
            },
            "commercial": {
                "package_usd": num(get("Package")),
                "deposit_usd": num(get("Deposit @55%")),
                "mrr_usd": num(get("MRR Potential")),
                "arr_usd": num(get("ARR Potential")),
                "wave": wave_number(get("Outreach Wave")),
                "wave_label": clean(get("Outreach Wave")),
                "tier": clean(get("Priority Tier")),
                "ai_receptionist_fit": num(get("AI Receptionist Fit")),
                "scores": {
                    "authenticity": num(get("Authenticity")),
                    "need": num(get("Need")),
                    "receptivity": num(get("Receptivity")),
                    "contactability": num(get("Contactability")),
                    "capacity": num(get("Capacity")),
                    "overall": num(get("Overall Score")),
                    "outreach_priority": num(get("Outreach Priority Score")),
                },
            },
            "evidence": {
                "need": clean(get("Digital Need Evidence")),
                "activity": clean(get("Activity Evidence (28 Jul sweep)")),
                "cash_flow": clean(get("Cash-Flow Viability")),
                "verification": clean(get("Verification")),
                "license_status": None,
                "license_number": None,
                "established": clean(get("Established")),
                "years": num(get("Years")),
                "employees": num(get("Employees")),
                "source_url": clean(get("Source URL")),
                "notes": clean(get("Notes")),
            },
            "provenance": {
                "source_file": Path(path).name,
                "source_sheet": "Core by Wave (1,130)",
                "source_row": row_no,
                "source_rank": num(get("Curated Rank")),
                "list": "curated-trades",
            },
        })
    return entities


def parse_contractors(path):
    """List 2: SMB_HighMargin_Contractor_Leads — audited sheet (fresher, 02 Aug)."""
    entities = []
    for row_no, get in sheet_records(path, "Contractors — Audited by Wave"):
        name = clean(get("Business"))
        trade = clean(get("Trade"))
        family, mapped = family_for(trade)
        status = clean(get("Website Status (audited 02 Aug)")) or clean(get("Website Status"))
        build_type = "rebuild" if status and "live" in status.lower() else "new"
        domain = norm_domain(get("Domain")) or norm_domain(get("Website (as sourced)"))
        entities.append({
            "identity": {
                "name": name,
                "trade_label": trade,
                "template_family": family,
                "trade_mapped": mapped,
                "metro": clean(get("Metro")),
                "city_state": clean(get("City, ST")),
                "phone": clean(get("Phone")),
                "phone_norm": norm_phone(get("PhoneNorm")) or norm_phone(get("Phone")),
                "owner": None,
            },
            "digital": {
                "domain": None if is_platform(domain) else domain,
                "platform_only": is_platform(domain) or (status or "").lower().startswith("no website"),
                "website_status": status,
                "build_type": build_type,
                "recommended_solutions": None,
            },
            "commercial": {
                "package_usd": num(get("Setup Package ($)")),
                "deposit_usd": None,
                "mrr_usd": num(get("Est. MRR ($)")),
                "arr_usd": num(get("Est. ARR ($)")),
                "year1_usd": num(get("Year-1 Value ($)")),
                "ltv3_usd": num(get("3-Yr LTV ($)")),
                "wave": wave_number(get("Outreach Wave")),
                "wave_label": clean(get("Outreach Wave")),
                "tier": clean(get("Tier")),
                "ai_receptionist_fit": num(get("AI Receptionist Fit")),
                "scores": {
                    "authenticity": num(get("Authenticity")),
                    "need": num(get("Demand Score")) or num(get("Need")),
                    "receptivity": num(get("Receptivity")),
                    "contactability": num(get("Contactability")),
                    "capacity": num(get("Capacity")),
                    "overall": num(get("Overall Score")),
                    "outreach_priority": num(get("Outreach Priority Score")),
                },
            },
            "evidence": {
                "need": clean(get("Digital Need Evidence")),
                "activity": clean(get("Verified Activity Evidence (2025–26)")) or clean(get("Re-Audit Evidence (02 Aug)")),
                "cash_flow": clean(get("Cash-Flow Viability (audited)")),
                "verification": clean(get("Business Registration Status")),
                "license_status": clean(get("License Status")),
                "license_number": clean(get("License # (as verified)")),
                "established": None,
                "years": None,
                "employees": None,
                "source_url": clean(get("Source URL")),
                "notes": clean(get("Scale Evidence")),
            },
            "provenance": {
                "source_file": Path(path).name,
                "source_sheet": "Contractors — Audited by Wave",
                "source_row": row_no,
                "source_rank": num(get("Overall Rank")),
                "list": "contractor-leads",
            },
        })
    return entities


def dedupe(curated, contractors):
    """Contractor records (audited 02 Aug, fresher) win; curated data is folded in."""
    by_phone, by_domain = {}, {}
    for e in contractors:
        p, d = e["identity"]["phone_norm"], e["digital"]["domain"]
        if p:
            by_phone.setdefault(p, e)
        if d:
            by_domain.setdefault(d, e)

    merged, overlaps = list(contractors), []
    for e in curated:
        p, d = e["identity"]["phone_norm"], e["digital"]["domain"]
        winner = (p and by_phone.get(p)) or (d and by_domain.get(d))
        if winner:
            winner.setdefault("overlap", []).append({
                "list": e["provenance"]["list"],
                "source_row": e["provenance"]["source_row"],
                "name_as_listed": e["identity"]["name"],
                "package_usd": e["commercial"]["package_usd"],
                "wave": e["commercial"]["wave"],
            })
            if not winner["identity"].get("owner"):
                winner["identity"]["owner"] = e["identity"]["owner"]
            for k in ("established", "years", "employees"):
                if winner["evidence"].get(k) is None:
                    winner["evidence"][k] = e["evidence"].get(k)
            overlaps.append((e["identity"]["name"], winner["identity"]["name"],
                             "phone" if (p and by_phone.get(p)) else "domain"))
        else:
            merged.append(e)
    return merged, overlaps


def assign_slugs(entities):
    seen = {}
    for e in entities:
        base = slugify(e["identity"]["name"], e["identity"]["city_state"]) or "entity"
        slug = base
        n = seen.get(base, 0)
        if n:
            slug = f"{base}-{n + 1}"
        seen[base] = n + 1
        e["slug"] = slug
        e["id"] = hashlib.sha256(slug.encode()).hexdigest()[:12]
    return entities


def validate(entities):
    issues = defaultdict(list)
    for e in entities:
        ident, com = e["identity"], e["commercial"]
        if not ident["phone_norm"]:
            issues["missing_phone"].append(e["slug"])
        if not ident["metro"]:
            issues["missing_metro"].append(e["slug"])
        if not ident.get("trade_mapped"):
            issues["unmapped_trade"].append(f"{e['slug']} (trade={ident['trade_label']!r})")
        if com["wave"] is None:
            issues["missing_wave"].append(e["slug"])
        if not com["package_usd"]:
            issues["missing_package"].append(e["slug"])
        if e["digital"]["build_type"] == "rebuild" and not e["digital"]["domain"] \
                and not e["digital"]["platform_only"]:
            issues["rebuild_without_domain"].append(e["slug"])
    return issues


def main(curated_path, contractors_path):
    curated = parse_curated(curated_path)
    contractors = parse_contractors(contractors_path)
    entities, overlaps = dedupe(curated, contractors)
    entities = assign_slugs(entities)

    today = date.today().isoformat()
    for e in entities:
        e["pipeline"] = {
            "status": "hold" if e["commercial"]["wave"] == 3 else "queued",
            "preview_url": None,
            "production_url": None,
            "theme": None,
            "updated_at": today,
        }

    issues = validate(entities)

    REGISTRY_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    for old in REGISTRY_DIR.glob("*.json"):
        old.unlink()
    for e in entities:
        (REGISTRY_DIR / f"{e['slug']}.json").write_text(
            json.dumps(e, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    index = [{
        "slug": e["slug"],
        "name": e["identity"]["name"],
        "family": e["identity"]["template_family"],
        "trade": e["identity"]["trade_label"],
        "metro": e["identity"]["metro"],
        "wave": e["commercial"]["wave"],
        "tier": e["commercial"]["tier"],
        "overall": e["commercial"]["scores"]["overall"],
        "build_type": e["digital"]["build_type"],
        "package_usd": e["commercial"]["package_usd"],
        "status": e["pipeline"]["status"],
        "list": e["provenance"]["list"],
    } for e in entities]
    INDEX_PATH.write_text(json.dumps(index, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    def sha(p):
        return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]

    waves = Counter(e["commercial"]["wave"] for e in entities)
    families = Counter(e["identity"]["template_family"] for e in entities)
    builds = Counter(e["digital"]["build_type"] for e in entities)
    lines = [
        f"# Ingest report — {today}",
        "",
        "## Sources",
        f"- `{Path(curated_path).name}` (sha256:{sha(curated_path)}) — {len(curated)} rows",
        f"- `{Path(contractors_path).name}` (sha256:{sha(contractors_path)}) — {len(contractors)} rows",
        "",
        "## Result",
        f"- **{len(entities)} unique entities** ({len(overlaps)} cross-list overlaps merged; "
        f"contractor-audited record kept)",
        f"- Waves: " + ", ".join(f"W{w or '?'}: {c}" for w, c in sorted(waves.items(), key=lambda x: (x[0] is None, x[0]))),
        f"- Build types: " + ", ".join(f"{k}: {c}" for k, c in builds.most_common()),
        "",
        "## Template families",
    ]
    lines += [f"- {fam}: {c}" for fam, c in families.most_common()]
    lines += ["", "## Cross-list overlaps (merged)"]
    lines += [f"- {a} ↔ {b} (matched on {how})" for a, b, how in overlaps] or ["- none"]
    lines += ["", "## Validation issues"]
    if not any(issues.values()):
        lines.append("- none")
    for kind, slugs in sorted(issues.items()):
        lines.append(f"- **{kind}**: {len(slugs)}")
        preview = ", ".join(slugs[:8])
        lines.append(f"  - {preview}{' …' if len(slugs) > 8 else ''}")
    (REPORTS_DIR / "ingest-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"Registry: {len(entities)} entities → {REGISTRY_DIR}")
    print(f"Overlaps merged: {len(overlaps)}")
    for kind, slugs in sorted(issues.items()):
        print(f"  issue {kind}: {len(slugs)}")
    print(f"Report: {REPORTS_DIR / 'ingest-report.md'}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])

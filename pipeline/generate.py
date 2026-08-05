#!/usr/bin/env python3
"""Resolve registry entities into buildable site configs.

Usage:
    python3 pipeline/generate.py <slug> [<slug> ...]
    python3 pipeline/generate.py --family roofing-exteriors --wave 1 --limit 3
    ... [--mode preview|production]

Reads   data/registry/<slug>.json, themes/themes.json,
        content/frameworks/<family>.json
Writes  sites/<slug>/config.json  (consumed by factory/ at build time)
        and stamps the assigned theme back into the registry entry.

Theme assignment is deterministic: within each (metro, family) group,
entities ordered by (wave, -overall score) take themes round-robin, so
same-market, same-trade neighbors never share a look.

Copy rules: every claim is slot-filled from registry facts; template
segments carry a `requires` list and are dropped when a fact is missing
("!field" requires absence). Nothing is invented.
"""

import argparse
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "data" / "registry"
THEMES = json.loads((ROOT / "themes" / "themes.json").read_text(encoding="utf-8"))["themes"]
SITES = ROOT / "sites"

MIN_CONTRAST = 4.5
CONTRAST_PAIRS = [
    ("ink", "bg"), ("ink_soft", "bg"), ("ink", "surface"), ("ink_soft", "surface"),
    ("ink", "wash"), ("ink_soft", "wash"), ("on_primary", "primary"),
    ("on_accent", "accent"), ("accent_ink", "bg"),
]


def _lum(hexcolor):
    rgb = [int(hexcolor.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def validate_theme(theme):
    errors = []
    p = theme["palette"]
    for fg, bg in CONTRAST_PAIRS:
        ratio = contrast(p[fg], p[bg])
        if ratio < MIN_CONTRAST:
            errors.append(f"{theme['id']}: {fg} on {bg} = {ratio:.2f} (< {MIN_CONTRAST})")
    return errors


def load_entity(slug):
    path = REGISTRY / f"{slug}.json"
    if not path.exists():
        sys.exit(f"No registry entry: {slug}")
    return json.loads(path.read_text(encoding="utf-8"))


def facts_for(entity):
    ident, ev = entity["identity"], entity["evidence"]
    city_state = ident.get("city_state") or ident.get("metro") or ""
    m = re.match(r"^(.*?),\s*([A-Z]{2})$", city_state.strip())
    city, state = (m.group(1), m.group(2)) if m else (city_state.strip(), None)

    owner_short = None
    if ident.get("owner"):
        owner_short = re.sub(r"\s*\(.*?\)", "", ident["owner"]).split(";")[0].strip() or None

    est_year = None
    if ev.get("established"):
        ym = re.search(r"(18|19|20)\d{2}", str(ev["established"]))
        est_year = ym.group(0) if ym else None

    years = ev.get("years")
    years = int(years) if isinstance(years, (int, float)) and years >= 3 else None
    employees = ev.get("employees")
    employees = int(employees) if isinstance(employees, (int, float)) and employees >= 2 else None

    license_number = ev.get("license_number")
    if license_number and not re.search(r"\d", str(license_number)):
        license_number = None  # "Verified"-style notes are not a displayable number

    # Compact form for display: authority + number, minus audit-trail noise
    # ("ACTIVE - IL IDFPR Roofing Contractor #104018821" -> "IL #104018821").
    license_display = None
    if license_number:
        s = str(license_number)
        num = re.search(r"#[\w.-]+", s)
        if not num:
            num = re.search(r"\b\d[\w.-]{3,}\b", s)
        if num:
            token = num.group(0)
            authority = next(
                (t for t in re.findall(r"\b[A-Z]{2,3}\b", s.split(token)[0])
                 if t not in {"HIC", "LLC", "INC"}), None)
            license_display = f"{authority} {token}" if authority else token
        else:
            license_display = s[:24]

    name = ident["name"].strip()
    short_name = re.sub(r",?\s+(Co\.|Company|Inc\.?|LLC|L\.L\.C\.|Corp\.?|Ltd\.?)$", "", name, flags=re.I)
    words = [w for w in re.findall(r"[A-Za-z0-9]+", short_name) if w.lower() not in {"the", "and", "of"}]
    initials = "".join(w[0].upper() for w in words[:2]) or name[0].upper()

    phone = ident.get("phone")
    phone_href = f"tel:+1{ident['phone_norm']}" if ident.get("phone_norm") else None

    metro = ident.get("metro") or city
    return {
        "name": name, "short_name": short_name, "initials": initials,
        "city": city, "state": state, "city_state": city_state,
        "metro": metro,
        "metro_differs": True if metro.strip().lower() != city.strip().lower() else None,
        "phone": phone, "phone_href": phone_href,
        "owner": ident.get("owner"), "owner_short": owner_short,
        "years": years, "est_year": est_year, "employees": employees,
        "license_number": license_number,
        "license_display": license_display,
        "license_status": ev.get("license_status"),
        "domain": entity["digital"].get("domain"),
    }


def fill(template, facts):
    def sub(m):
        key = m.group(1)
        val = facts.get(key)
        return str(val) if val is not None else m.group(0)
    return re.sub(r"\{(\w+)\}", sub, template)


def requires_met(requires, facts):
    for req in requires:
        if req.startswith("!"):
            if facts.get(req[1:]) is not None:
                return False
        elif facts.get(req) is None:
            return False
    return True


def pick_segments(templates, facts, key="text"):
    return [fill(t[key], facts) for t in templates if requires_met(t.get("requires", []), facts)]


def theme_pool(family):
    pool = [t for t in THEMES if family in t["families"]]
    if not pool:
        sys.exit(f"No themes defined for family {family}")
    return pool


def assign_themes(family):
    """Deterministic round-robin within each metro so neighbors differ."""
    index = json.loads((ROOT / "data" / "registry-index.json").read_text(encoding="utf-8"))
    members = [e for e in index if e["family"] == family]
    members.sort(key=lambda e: (e["metro"] or "", e["wave"] or 9, -(e["overall"] or 0), e["slug"]))
    pool = theme_pool(family)
    assignment, counter, current_metro = {}, 0, None
    for e in members:
        if e["metro"] != current_metro:
            current_metro = e["metro"]
            # Stable per-metro offset so the top entity of every metro
            # starts at a different point in the pool.
            digest = hashlib.md5((current_metro or "").encode()).hexdigest()
            counter = int(digest, 16) % len(pool)
        assignment[e["slug"]] = pool[counter % len(pool)]["id"]
        counter += 1
    return assignment


def seo_description(framework, facts, limit=165):
    desc = fill(framework["seo"]["description"], facts)
    if len(desc) > limit and facts.get("license_suffix"):
        desc = fill(framework["seo"]["description"], {**facts, "license_suffix": ""})
    if len(desc) > limit:
        desc = desc[:limit].rsplit(" ", 1)[0].rstrip(",;: ") + "…"
    return desc


def pick_voice(framework, theme, facts):
    voices = framework["hero_voices"]
    if facts.get("years") and facts["years"] >= 25 and facts.get("est_year") and "heritage" in voices:
        return voices["heritage"]
    return voices["direct"] if theme["hero_variant"] == "banner" else voices["craft"]


# specialty-install is a theme family shared by distinct trades; copy comes
# from per-trade sub-frameworks resolved off the trade label. First match wins.
SPECIALTY_FRAMEWORKS = [
    (("garage",), "garage-door"),
    (("appliance",), "appliance-repair"),
    (("floor",), "flooring"),
    (("pool",), "pool-services"),
    (("masonry", "concrete", "foundation", "paving", "tuckpointing"), "masonry-concrete"),
    (("fenc",), "fencing"),
    (("solar",), "solar"),
    (("window", "door"), "windows-doors"),
]


def framework_name_for(entity):
    family = entity["identity"]["template_family"]
    if family == "specialty-install":
        trade = (entity["identity"]["trade_label"] or "").lower()
        for keys, name in SPECIALTY_FRAMEWORKS:
            if any(k in trade for k in keys):
                return name
    return family


class MissingFramework(Exception):
    pass


def build_config(entity, mode):
    family = entity["identity"]["template_family"]
    fw_name = framework_name_for(entity)
    fw_path = ROOT / "content" / "frameworks" / f"{fw_name}.json"
    if not fw_path.exists():
        raise MissingFramework(
            f"'{fw_name}' (family {family}, trade {entity['identity']['trade_label']!r})")
    framework = json.loads(fw_path.read_text(encoding="utf-8"))

    slug = entity["slug"]
    facts = facts_for(entity)
    facts["license_suffix"] = f"; licensed ({facts['license_display']})" if facts["license_display"] else ""

    theme = next(t for t in THEMES if t["id"] == assign_themes(family)[slug])
    errors = validate_theme(theme)
    if errors:
        sys.exit("Theme contrast failures:\n  " + "\n  ".join(errors))

    voice = pick_voice(framework, theme, facts)

    hero_facts = [
        {"value": fill(t["value"], facts), "label": fill(t["label"], facts)}
        for t in framework["hero_facts"] if requires_met(t.get("requires", []), facts)
    ][:3]

    services = []
    for svc in framework["services"]:
        services.append({
            "slug": svc["slug"],
            "title": fill(svc["title"], facts),
            "nav_label": svc["nav_label"],
            "summary": fill(svc["summary"], facts),
            "body": [fill(p, facts) for p in svc["body"]],
            "bullets": [fill(b, facts) for b in svc["bullets"]],
            "faq": [{"q": fill(f["q"], facts), "a": fill(f["a"], facts)} for f in svc["faq"]],
        })

    about_paras = pick_segments(framework["about"]["paragraphs"], facts)
    owner_tmpl = framework["about"]["owner_line_template"]
    owner_line = fill(owner_tmpl["text"], facts) if requires_met(owner_tmpl["requires"], facts) else None

    config = {
        "slug": slug,
        "mode": mode,
        "family": family,
        "generated": date.today().isoformat(),
        "entity": {k: facts[k] for k in (
            "name", "phone", "phone_href", "city", "state", "city_state", "metro",
            "owner", "owner_short", "years", "est_year", "employees",
            "license_number", "license_display", "license_status", "domain")},
        "brand": {
            "display_name": facts["name"],
            "short_name": facts["short_name"],
            "initials": facts["initials"],
            "tagline": framework["tagline"],
        },
        "theme": {
            "id": theme["id"], "label": theme["label"], "dark": theme["dark"],
            "fonts": theme["fonts"], "palette": theme["palette"],
            "radius": theme["radius"], "hero_variant": theme["hero_variant"],
            "motif": theme["motif"],
        },
        "hero": {
            "eyebrow": fill(voice["eyebrow"], facts),
            "headline": fill(voice["headline"], facts),
            "subhead": fill(voice["subhead"], facts),
            "cta_primary": framework["cta_primary"],
            "cta_secondary": fill(framework["cta_secondary"], facts) if facts["phone"] else None,
            "facts": hero_facts,
        },
        "trust_points": pick_segments(framework["trust_templates"], facts)[:4],
        "services": services,
        "service_area": {
            "heading": framework["service_area"]["heading"],
            "blurb": pick_segments(framework["service_area"]["blurb"], facts)[0],
            "localities_line": pick_segments(framework["service_area"]["localities_line"], facts)[0],
        },
        "about": {
            "heading": fill(framework["about"]["heading"], facts),
            "paragraphs": about_paras,
            "owner_line": owner_line,
        },
        "contact": {
            "form_intro": fill(framework["contact"]["form_intro"], facts),
            "endpoint": None if mode == "preview" else "",
            "hours_note": framework["contact"]["hours_note"],
        },
        "cta_band": {
            "heading": fill(framework["cta_band"]["heading"], facts),
            "sub": fill(framework["cta_band"]["sub"], facts),
        },
        "ui": {
            "services_lede": fill(framework["ui"]["services_lede"], facts),
            "services_page": {
                "headline": fill(framework["ui"]["services_page"]["headline"], facts),
                "lede": fill(framework["ui"]["services_page"]["lede"], facts),
            },
            "panel_caption": fill(framework["ui"]["panel_caption"], facts),
            "form_message_label": framework["ui"]["form_message_label"],
            "form_placeholder": framework["ui"]["form_placeholder"],
        },
        "seo": {
            "title": fill(framework["seo"]["title"], facts),
            "description": seo_description(framework, facts),
            "schema_type": framework["schema_type"],
        },
        "footer": {"line": fill(framework["footer_line"], facts)},
    }
    return config, theme["id"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slugs", nargs="*")
    ap.add_argument("--family")
    ap.add_argument("--wave", type=int)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--mode", choices=["preview", "production"], default="preview")
    args = ap.parse_args()

    slugs = list(args.slugs)
    if not slugs:
        if not args.family:
            ap.error("give slugs or --family")
        index = json.loads((ROOT / "data" / "registry-index.json").read_text(encoding="utf-8"))
        rows = [e for e in index if e["family"] == args.family and e["status"] != "hold"]
        if args.wave:
            rows = [e for e in rows if e["wave"] == args.wave]
        rows.sort(key=lambda e: -(e["overall"] or 0))
        slugs = [e["slug"] for e in rows[: args.limit or len(rows)]]

    skipped = []
    for slug in slugs:
        entity = load_entity(slug)
        try:
            config, theme_id = build_config(entity, args.mode)
        except MissingFramework as exc:
            skipped.append(f"{slug}: no framework {exc}")
            continue
        out = SITES / slug
        out.mkdir(parents=True, exist_ok=True)
        (out / "config.json").write_text(
            json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        entity["pipeline"]["theme"] = theme_id
        if entity["pipeline"]["status"] == "queued":
            entity["pipeline"]["status"] = "generated"
        entity["pipeline"]["updated_at"] = date.today().isoformat()
        (REGISTRY / f"{slug}.json").write_text(
            json.dumps(entity, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"{slug}  theme={theme_id}  → sites/{slug}/config.json")

    if skipped:
        print(f"\nSkipped {len(skipped)} (no framework yet):")
        for line in skipped:
            print(f"  {line}")


if __name__ == "__main__":
    main()

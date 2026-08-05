# Multi-Entity Website Factory

One pipeline that builds a deployment-ready, individually-themed static
website for every business on the two SMB lead lists (1,619 unique entities).
Strategy, phases, and quality bar: [ACTION_PLAN.md](ACTION_PLAN.md).

## How it works

```
source xlsx ─► pipeline/ingest.py ─► data/registry/<slug>.json   (canonical facts)
                                          │
              themes/themes.json ─────────┤
              content/frameworks/<family>.json
                                          ▼
              pipeline/generate.py ─► sites/<slug>/config.json   (resolved site)
                                          ▼
              pipeline/build_batch.py ─► dist/<slug>/            (static site)
                                          ▼
              qa/check.py            gates every build
```

## Commands

```bash
# 1. Refresh the registry from the source spreadsheets (kept outside the repo)
python3 pipeline/ingest.py <curated_trades.xlsx> <contractor_leads.xlsx>

# 2. Resolve entities into buildable site configs
python3 pipeline/generate.py --family roofing-exteriors --wave 1 --limit 3
python3 pipeline/generate.py <slug> [...]

# 3. Build (factory/ needs `npm install` once)
python3 pipeline/build_batch.py            # everything in sites/
python3 pipeline/build_batch.py <slug>

# 4. QA gates (same checks CI runs)
python3 qa/check.py --all

# Progress / exports
python3 pipeline/status.py --csv
python3 pipeline/select_pilot.py
```

## Layout

| Path | What |
|---|---|
| `data/registry/` | Canonical per-entity JSON — the single source of truth |
| `data/pilot-16.json` | Phase-1 pilot selection |
| `themes/themes.json` | Theme matrix (palette + type + hero variant + motif) |
| `content/frameworks/` | Per-family copy frameworks (slot-filled, facts-only). The `specialty-install` theme family resolves copy per trade — garage-door, fencing, masonry-concrete, flooring, appliance-repair, pool-services — via `SPECIALTY_FRAMEWORKS` in `pipeline/generate.py`; solar and windows/doors have no framework yet and fail loudly by design |
| `factory/` | Astro project; `SITE_SLUG=<slug> npm run build` → `dist/<slug>/` |
| `sites/` | Generated per-entity configs (committed pipeline state) |
| `qa/check.py` | Post-build gates: links, schema, a11y, NAP, robots, weight |
| `.github/workflows/factory.yml` | CI: builds affected sites + runs gates |

## Rules that keep quality up

- **Facts only**: every rendered claim (years, license, owner, crew) comes from
  the registry's verified evidence; template segments drop silently when a fact
  is missing. Nothing is invented — no fake reviews, no invented credentials.
- **No two neighbors alike**: themes assign round-robin within (metro, family),
  with a per-metro offset — same-market same-trade entities never share a look.
- **Previews are honest**: `noindex`, "Design preview" badge, demo-mode form
  that says so. Production mode flips robots, wires the form endpoint, and
  targets the real domain.
- **Contrast is enforced**: `generate.py` fails hard if any theme pair drops
  below WCAG 4.5:1.

## Deployment

Preview hosting: one R2 bucket + one Worker router (`deploy/worker.js`) —
scales to the full registry with no per-site projects. Two modes from the
same builds: path URLs on `workers.dev` immediately, wildcard
`https://<slug>.preview.<domain>/` once a domain is attached. Account-side
setup (~10 min) and commands: **`deploy/SETUP.md`**. Then:

```bash
PREVIEWS_ENDPOINT=... DEPLOY_TOKEN=... python3 pipeline/deploy.py --all-built
```

The deployer rewrites root-relative URLs per mode, smoke-checks every
homepage, stamps `preview_url` into the registry, and advances status to
`preview_live`. The worker adds `X-Robots-Tag: noindex` on every response
and serves no directory listing. Production go-live per entity stays per
ACTION_PLAN §3 "Production conversion lane".

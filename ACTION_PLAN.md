# Multi-Entity Website Factory — Single Action Plan

**Goal:** Build deployment-ready, studio-quality websites for every business entity on the two curated lists — simultaneously, through one shared pipeline — aligned to the existing outreach waves.

**Sources (inputs, kept outside the repo):**
- `SMB_Curated_Trades_List_v3_WaveSorted_2.xlsx` — 1,130 curated core prospects (extended universe: 1,987), 18 trades, 14 metros, wave-sorted 29 Jul 2026
- `SMB_HighMargin_Contractor_Leads_v3.xlsx` — 500 audited high-margin contractors, re-audited 02 Aug 2026

---

## 1. What we are building — portfolio snapshot

| Dimension | Curated Trades (List 1) | High-Margin Contractors (List 2) | Combined |
|---|---|---|---|
| Entities | 1,130 core (+857 universe expansion) | 500 audited | **1,630 gross ≈ 1,619 unique** (~11 domain overlaps) |
| Wave 1 (build first) | 153 — verified cash flow + high need | 448 — Priority | **601** |
| Wave 2 | 977 — likely active | 11 — Standard | **988** |
| Wave 3 (verify first) | — | 41 | **41** |
| Net-new builds (no usable site) | ~137 | 115 no site + 8 dead | **~260** |
| Rebuilds (live but deficient site) | ~993 | 377 | **~1,370** |
| Package mix | $5k ×383 · $7.5k ×721 · $10k ×26 | $7.5k ×500 | **$11.33M setup pipeline** |
| Recurring potential | $434,650 MRR (~$5.2M ARR) | $3.15M ARR | **~$8.4M ARR** |
| AI Receptionist fit ≥80 | 958 / 1,130 | 500 / 500 | **1,458 / 1,630** |
| Priority tier A | 580 | 460 | **1,040** |

**Trade coverage (unified):** Roofing, HVAC, Plumbing, Electrical, Auto repair/detailing, Real estate, Cleaning/housekeeping, Landscaping/lawn/tree, Painting/drywall, GC/remodeling/handyman, Pest control, Fencing, Masonry/concrete, Garage door, Flooring, Power washing, Pool services, Appliance repair — **~20 trade labels across 14 metros** (Seattle, Houston, DC–Philly–Baltimore, Las Vegas, Chicago, SF, NY, Phoenix, Kansas City, St. Louis, LA, Denver, Boston, Atlanta).

**Business model this plan serves:** each entity is sold a setup package (55% deposit + 9-month balance) plus a monthly care/AI-receptionist plan (MRR). Websites are therefore built in two states:
1. **Preview site** — built at factory scale *before/during outreach*, hosted on our subdomain, `noindex`, used as the demo that closes the sale.
2. **Production site** — the preview hardened after deposit: owner content, custom domain, SSL, indexed, analytics, integrations live.

---

## 2. Operating model — one factory, not 1,619 projects

The only way to ship studio quality at this volume simultaneously is to industrialize everything *except* the design taste, which is invested once per trade vertical and reused:

```
xlsx lists ──► ingest ──► Entity Registry (canonical JSON, deduped, validated)
                              │
                              ▼
              Vertical template families (12) × Theme matrix (per-brand variation)
                              │
                              ▼
              Batch site generation (SSG) ──► Automated QA gates ──► Preview deploy
                                                                        │ (sale closes)
                                                                        ▼
                                              Production lane: customize → custom domain → launch
```

**Design quality strategy — why this won't look cookie-cutter:**
- **12 vertical template families** cover all ~20 trade labels. Each family is designed *bespoke for its trade* — hero structure, service architecture, proof modules, conversion flow all reflect how that trade actually sells (a roofer's storm-damage CTA ≠ a realtor's listing showcase ≠ an auto shop's booking flow).
- **Theme matrix per entity:** each site draws a curated combination of palette, type pairing, imagery treatment, and section variants, seeded deterministically per business. Two plumbers in the same metro never receive the same-looking site. The repo's committed design skills are the engine here: `.claude/skills/frontend-design` (art direction, distinctiveness bar) and `.claude/skills/ui-ux-pro-max` (84 styles, 192 palettes, 74 font pairings, UX guidelines, per-stack checklists).
- **Human design review** on every pilot site and a sampled % of every factory batch, with a written quality bar (Section 7).

**Template families → trade labels:**

| # | Family | Covers |
|---|---|---|
| 1 | Roofing & Exteriors | Roofing, siding, gutters |
| 2 | HVAC | HVAC, plumbing/HVAC combos |
| 3 | Plumbing | Plumbing |
| 4 | Electrical | Electrical |
| 5 | Auto Services | Auto repair, auto detailing |
| 6 | Real Estate | Realtor/real estate |
| 7 | Cleaning | Housekeeping, janitorial, power washing |
| 8 | Landscaping & Tree | Landscaping, lawn, tree service |
| 9 | Painting & Finishes | Painting, drywall |
| 10 | Build & Remodel | GC, remodeling, handyman |
| 11 | Pest Control | Pest control |
| 12 | Specialty Install & Service | Garage door, fencing, flooring, masonry/concrete, pool, appliance repair |

---

## 3. Phased execution

### Phase 0 — Foundation (Days 1–10)

**0.1 Entity Registry (Days 1–3)**
- `pipeline/ingest.py`: parse both xlsx files (List 1 headers at row 4 of *Core by Wave*; List 2 at row 4 of *Contractors — Audited by Wave*) into one canonical schema: identity (name, slug, trade label → template family, metro, city/ST, phone-normalized, owner/principal), digital state (existing domain, website status, build type: `new|rebuild`), commercial (package, wave, tier, scores, MRR/ARR, AI-fit), evidence (need evidence, activity evidence, license status/# where verified, source URL).
- Dedupe on normalized phone + domain (11 known domain overlaps); keep the richer record, cross-reference the other.
- Validation report: missing phones, dead domains, malformed rows. Wave 3 "verify first" (41) flagged `hold`.
- Output: `data/registry/*.json` (one file per entity, git-tracked) + `data/registry-index.json`.

**0.2 Monorepo + factory scaffold (Days 2–5)**
- Astro + Tailwind static-site factory (fast, zero-JS-by-default, top Lighthouse scores; one codebase, per-entity config → per-entity build).
- Repo layout:
  ```
  /pipeline        ingest, generate, deploy, status scripts
  /data/registry   canonical entity JSON
  /templates       12 vertical families (Astro layouts + section variants)
  /components      shared library (nav, hero variants, service cards, review walls,
                   quote/booking forms, service-area maps, license/trust blocks,
                   before-after galleries, sticky call CTA, footers)
  /themes          curated palette+type+imagery tokens (from ui-ux-pro-max data)
  /content         per-trade copy frameworks + per-entity generated copy
  /sites           generated per-entity site configs
  /qa              Lighthouse/a11y/schema/link/form test harness
  ```
- CI (GitHub Actions): matrix builds of changed entities only; artifact = deployable static bundle per entity.

**0.3 Design system + first 3 template families (Days 3–10)**
- Build the shared component library and theme matrix first.
- Ship template families in pipeline-value order: **Roofing & Exteriors, HVAC, Plumbing** first (they dominate List 2's Wave 1), then Auto Services and Real Estate (List 1's biggest trades).
- Standard page architecture per site (SEO/GEO-driven, matching the lists' recommended solutions — "website rebuild; local SEO; GEO/AI-search"):
  - Home · Services hub + one page per core service (local-SEO surface) · Service Area (metro/city pages) · About/Owner story (names, years established, license #) · Reviews · Projects/Gallery · Contact + quote/booking form
  - `LocalBusiness` (+trade subtype) JSON-LD, FAQ schema, geo meta, llms.txt & clean semantic markup for AI-search retrieval (GEO)
  - Click-to-call everywhere on mobile; form → email/webhook lead capture; slot for AI-receptionist number swap (1,458 entities score ≥80 fit)
  - Performance budget: Lighthouse ≥95 perf / ≥95 SEO / ≥95 a11y, LCP <1.8s on mobile

**0.4 Deployment rails (Days 5–8)**
- Host: Cloudflare Pages (or equivalent) — wildcard previews `{slug}.preview.<ourdomain>.com`, free SSL, instant rollback, scales to thousands of sites.
- Previews ship `noindex,nofollow` + robots-blocked until sale (no SEO squatting on a business's name before engagement).
- Forms via serverless endpoint; uptime + Core Web Vitals monitoring; Plausible/GA4 provisioned per production site.
- Production go-live playbook: domain purchase/transfer or DNS delegation, SSL, redirect map from old site (rebuilds), index on, GBP link-up.

### Phase 1 — Pilot: set the quality bar (Days 8–15)
- Build **16 pilot sites**: top Wave-1 entities across the first 3–5 template families and ≥6 metros, including both build types (new + rebuild). (E.g., Excelsior Roofing Co. — SF, roofing, rank #1.)
- Full design review against the written quality bar; iterate templates, not individual sites — every fix upstreams to the family.
- Exit criteria: all 16 pass automated gates; reviewer signs off "this is sellable studio work"; per-site factory cost/time measured.

### Phase 2 — Wave 1 factory run (Weeks 3–7)
- **Scope: 601 entities** (153 List-1 W1 + 448 List-2 W1), minus dedupe overlap.
- Finish remaining template families in parallel (all 12 live by end of Week 4).
- Batch cadence: generate → QA → deploy in metro×trade batches of 25–50/day; ramp to **~150/week steady state**. Wave 1 previews complete in ~4–5 weeks.
- 100% automated QA on every site; manual design-review sampling ≥10% per batch (any failure → fix template, re-run batch).
- Registry status advances per entity: `queued → generated → qa_pass → preview_live`; exported as a wave-progress dashboard for the outreach team.

### Phase 3 — Wave 2 + verify lane (Weeks 7–12)
- **Wave 2: 988 entities** at full factory speed (~200/week once templates are mature).
- **Wave 3 (41 "verify first"):** hold; build only after re-verification confirms the entity. Same rule for any List-1 row whose activity evidence fails a spot check.
- **Universe expansion (+857):** the factory makes marginal cost low; schedule after Wave 2 or on-demand when outreach needs inventory in a metro/trade.

### Continuous — Production conversion lane (starts the day the first deposit lands)
- **Always priority over preview batches.** SLA: deposit → production-ready in **5 business days**.
- Steps: owner intake (photos, license/insurance docs, service list confirmation, testimonial permissions) → content swap + copy polish → custom domain + SSL → redirects (rebuilds) → analytics + call tracking → AI-receptionist number live where sold → index on → GBP/website field updated → handoff doc.
- Care-plan hooks (the MRR): monthly content/SEO updates, review syndication, report email — templatized from day one.

---

## 4. Quality bar (what "studio-quality" means here, enforced per site)
1. **Distinct at a glance** — no two sites in the same metro+trade share palette+type+hero composition; passes the "side-by-side" test.
2. **Trade-native conversion** — the #1 action for that trade is one tap from anywhere (call/quote/book); trust proof (license #, years, reviews) above the fold.
3. **Real facts only** — name, phone, city, years established, license #, and review claims come from the registry's verified evidence; no fabricated testimonials, credentials, or service claims. Anything unverified is omitted, never invented.
4. **Technical floor** — Lighthouse ≥95/95/95, WCAG 2.1 AA, valid structured data, zero broken links, forms tested end-to-end, flawless at 360px/768px/1440px.
5. **GEO/AI-search ready** — semantic HTML, schema, question-shaped service content, consistent NAP.

## 5. Automated QA gates (CI, every site, every build)
- Lighthouse CI thresholds · axe-core a11y scan · schema.org validation · link checker · form submission test → webhook assert · viewport screenshot diff vs. family baseline · NAP consistency check vs. registry · `noindex` present on previews / absent on production.

## 6. Tracking & reporting
- Registry is the single source of truth; every pipeline stage writes back status + timestamps + preview URL.
- `pipeline/status.py` exports: wave progress (built/QA'd/live vs. target), per-metro and per-trade counts, conversion lane SLA compliance — a weekly one-pager and a CSV the outreach team can merge into the original spreadsheets.

## 7. Risks & mitigations
| Risk | Mitigation |
|---|---|
| Cookie-cutter perception kills the premium price | Theme matrix + per-family bespoke design + side-by-side review sampling |
| Building for a defunct business (wasted factory time) | Wave 3 hold; spot-check activity evidence before each batch; List 2 already re-audited 02 Aug |
| Trademark / passing-off concerns on spec previews | Previews on our subdomain, `noindex`, plainly framed as proposals in outreach; never register a business's name as a domain pre-engagement |
| Inaccurate claims (license, years, services) | Registry-verified facts only (quality bar #3); license # only where the audit verified it |
| QA bottleneck at 150–200 sites/week | Automation-first gates; manual review samples templates, not every site; template fixes propagate to whole family |
| Sold-site work starves preview factory (or vice versa) | Separate lanes; conversion lane has hard priority + 5-day SLA; factory throughput sized with 30% slack |
| Data drift between spreadsheets and registry | Spreadsheets ingested once, then registry is canonical; re-ingests are diffed, never blind-overwritten |

## 8. Throughput & timeline summary

| When | Milestone |
|---|---|
| Days 1–10 | Registry live (1,619 entities) · factory scaffold · 3 template families · deploy rails |
| Days 8–15 | 16 pilot sites pass quality bar |
| Weeks 3–7 | **Wave 1: ~601 preview sites live** · all 12 families shipped |
| Weeks 7–12 | **Wave 2: ~988 preview sites live** · Wave 3 verify lane |
| Continuous | Deposit → production launch in ≤5 business days |
| Optional | +857 universe expansion on demand |

## 9. Immediate next actions
1. Commit `pipeline/ingest.py` + run first ingest → `data/registry/` (1,619 entities, dedup report).
2. Scaffold Astro factory + shared component library + theme matrix (seeded from `.claude/skills/ui-ux-pro-max` data).
3. Design Template Family #1 (Roofing & Exteriors) end-to-end; generate 3 candidate sites from real Wave-1 roofing entities for design review.
4. Stand up Cloudflare Pages project + wildcard preview domain + form endpoint.
5. Wire CI matrix build + QA gates on the 3 candidates.
6. Lock the pilot-16 list (top Wave-1 across families 1–5, ≥6 metros, both build types).

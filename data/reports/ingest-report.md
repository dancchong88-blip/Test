# Ingest report — 2026-08-05

## Sources
- `5aede89e-SMB_Curated_Trades_List_v3_WaveSorted_2.xlsx` (sha256:f8a5d2a2730169bf) — 1130 rows
- `c8845203-SMB_HighMargin_Contractor_Leads_v3.xlsx` (sha256:3f34d8c474bf1fb3) — 500 rows

## Result
- **1619 unique entities** (11 cross-list overlaps merged; contractor-audited record kept)
- Waves: W1: 600, W2: 978, W3: 41
- Build types: rebuild: 1359, new: 260

## Template families
- auto-services: 201
- plumbing: 181
- specialty-install: 180
- roofing-exteriors: 172
- real-estate: 172
- build-remodel: 164
- cleaning: 164
- hvac: 127
- landscaping-tree: 87
- electrical: 73
- painting-finishes: 53
- pest-control: 45

## Cross-list overlaps (merged)
- Nuzzo Sewer & Plumbing ↔ Nuzzo Plumbing (matched on domain)
- Bolton Family Overhead Door ↔ Bolton Family Overhead Door (matched on domain)
- The Lindsay Company Plumbing ↔ The Lindsay Company Plumbing (matched on domain)
- Nicks Pro Painting ↔ Nicks Pro Painting (matched on domain)
- Custom Comfort Air ↔ Custom Comfort Air (matched on domain)
- Father & Son Masonry, Inc. ↔ Father & Son Masonry (matched on domain)
- Fenway Masonry & Waterproofing ↔ Fenway Masonry & Waterproofing (matched on domain)
- Marietta Roofing Company ↔ Marietta Roofing Company (matched on domain)
- First Mate Heating & Cooling ↔ First Mate Heating & Cooling (matched on domain)
- Ainsworth & Co. ↔ Ainsworth & Co. Air Conditioning - Heating (matched on domain)
- Gutter Cover KC ↔ Gutter Cover Kansas City (matched on domain)

## Validation issues
- **missing_phone**: 279
  - james-wu-hvac-and-plumbing-quincy, popeye-s-handyman-service-daly-city, m-hughes-plumbing-heating-cooling-inc-philadelphia, fence-right-denver, katy-foreign-domestic-auto-inc-katy, maruffi-plumbing-and-heating-perry-hall, g-t-drywall-inc-chandler, nadeau-tree-service-brockton …
- **rebuild_without_domain**: 28
  - phinney-ridge-painting-seattle-wa, right-away-heating-denver-co, kansas-city-siding-and-windows-kansas-city-mo, absolute-construction-group-llc-quincy-ma, chet-s-roofing-construction-kent-wa, payless-rooter-wheat-ridge-co, i-need-a-plumber-now-kent-wa, my-denver-plumber-lakewood-co …

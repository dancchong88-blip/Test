# Claude's Auto Services — Business Website

A single-page, studio-grade website for **Claude's Auto Services**, the family-owned
auto repair shop at **2930 S Big Bend Blvd, St. Louis, MO 63143** — in business
since 1976.

## Viewing

Open `index.html` in a browser, or serve the folder statically:

```sh
python3 -m http.server 8000
# → http://localhost:8000
```

No build step. Plain HTML + CSS with a small progressive-enhancement script
(scroll reveals, auto-updating copyright year). Fonts load from Google Fonts;
the map is a keyless Google Maps embed of the real address.

## Design rationale

The visual language is drawn from the shop's real-world identity — a 50-year-old
independent garage, not a chain:

- **"The work order and the work shirt."** Hero signature is a carbon-copy
  repair-order card set in typed monospace, stamped *Since 1976*. Palette:
  work-shirt navy (`#23394A`), inspection-sticker amber (`#E8A64B`),
  STL brick red (`#96432F`), carbon ink on invoice paper.
- **Type:** Alfa Slab One (painted-sign display) · Archivo (body) ·
  IBM Plex Mono (work-order data, eyebrows, hours).
- **Imagery:** a flat SVG illustration of the brick two-bay shop rather than
  stock photography, plus a live map embed of the actual location.
- Responsive to mobile, visible keyboard focus, `prefers-reduced-motion`
  respected.

## Content research

All facts on the page come from public listings and reviews of the real business:

- Founded **1/1/1976** by owner **Claude Davis**; ~6–10 employees
  ([Chamber of Commerce](https://www.chamberofcommerce.com/business-directory/missouri/saint-louis/auto-repair-shop/4318885-claude-s-auto-services))
- **4.8★** from ~210 reviews ([Birdeye](https://reviews.birdeye.com/claudes-auto-services-156042565612468));
  4.8★ from 175 reviewers (Chamber of Commerce); 35 Yelp reviews
  ([Yelp](https://www.yelp.com/biz/claudes-auto-service-saint-louis))
- **Nextdoor Neighborhood Favorite** 2017, 2019, 2020, 2022, 2023
  ([Nextdoor](https://nextdoor.com/pages/claudes-auto-service-saint-louis-mo/))
- Hours **Mon–Fri 8:00–5:00**, closed weekends; phone **(314) 647-6701**
- Services: oil & lube, brakes, suspension/shocks, steering & power steering,
  tune-ups, engine replacement, exhaust/custom exhaust, tires, windshield
  repair, diagnostics, **Missouri safety inspections, emissions testing, and
  motorcycle safety inspections**
  ([AutoTechIQ](https://www.autotechiq.com/auto-repair-shop/13723/claudes-auto-services),
  [Loc8NearMe](https://www.loc8nearme.com/missouri/st.-louis/claudes-auto-services/4431011/))
- Review themes used on the page: honest "only-what's-needed" repairs, the
  $214 oil-change/inspection/brakes visit, the free loose-headlight fix,
  30-year regulars ([BBB](https://www.bbb.org/us/mo/saint-louis/profile/auto-repair/claudes-auto-service-0734-110201294),
  Yelp, Nextdoor, Birdeye)
- Location context: S Big Bend between Maplewood and the Ellendale
  neighborhood, just off I-44
  ([iExit](https://www.iexitapp.com/business/Claude's%20Auto%20Service/1579692?esmid=23086&order=rank),
  [Car Talk](https://www.cartalk.com/mo/maplewood/143529/claudes-auto-service))

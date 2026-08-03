# Claude's Auto Services — Business Website

A single-page, dependency-free website for **Claude's Auto Services**, an independent auto repair shop at **2930 S Big Bend Blvd, St. Louis, MO 63143** — (314) 647-6701, open Monday–Friday 8 AM–5 PM.

Everything lives in [`index.html`](index.html): semantic HTML, embedded CSS and vanilla JS, Google Fonts as the only external asset besides the map embed. Drop it on any static host (GitHub Pages works as-is).

## About the business (research summary)

The site's content is grounded in public information about the shop:

- **Owner-run shop** — owned by Claude Davis; listed as both "Claude's Auto Service" and "Claude's Auto Services" across directories.
- **Rating** — 4.8★ from roughly 175–210 aggregated Google reviews (counts vary by directory snapshot); additional reviews on Yelp (35), Nextdoor, and a BBB profile.
- **Nextdoor Neighborhood Favorite** in 2017, 2019, 2020, 2022, and 2023.
- **Services** — general mechanical repair, brakes, engine repair/replacement, stock & custom exhaust, oil changes, diagnostics, Missouri state safety inspections (cars and motorcycles), and emissions testing.
- **Reputation themes from reviews** — honesty, fair prices, no upselling ("do only what needs to be done"), customers of 30+ years. Two review stories are featured on the page: a $214 bill covering an oil change, safety & emissions inspection, and rear brakes; and a loose headlight pushed back into place free of charge.
- **Hours** — Mon–Fri 8:00 AM–5:00 PM, closed weekends.

## Design notes

The visual language borrows from the shop's own world — the paper trail of an honest garage:

- **Hero** — a painted signboard (motor-oil black, inspection-sign gold keyline).
- **Services** — an inspection-form checklist with red check marks.
- **Signature element** — a carbon-copy receipt itemizing the real $214 review story, finished with a "No surprises" rubber stamp that animates in on scroll.
- **Reviews** — quote cards plus the five Nextdoor Neighborhood Favorite years rendered as windshield inspection stickers.
- **Type** — Alfa Slab One (sign), Oswald (headings), Public Sans (body), Courier Prime (forms, receipts, labels).

Built to a quality floor: responsive to small phones, keyboard-visible focus states, `prefers-reduced-motion` respected, content fully visible without JavaScript, `AutoRepair` JSON-LD schema for local SEO, and a live open/closed indicator computed in the shop's timezone.

## Sources

- [Yelp — Claude's Auto Service](https://www.yelp.com/biz/claudes-auto-service-saint-louis)
- [Birdeye reviews](https://reviews.birdeye.com/claudes-auto-services-156042565612468)
- [Nextdoor business page](https://nextdoor.com/pages/claudes-auto-service-saint-louis-mo/)
- [BBB business profile](https://www.bbb.org/us/mo/saint-louis/profile/auto-repair/claudes-auto-service-0734-110201294)
- [Loc8NearMe listing](https://www.loc8nearme.com/missouri/st.-louis/claudes-auto-services/4431011/)
- [Chamber of Commerce directory](https://www.chamberofcommerce.com/business-directory/missouri/saint-louis/auto-repair-shop/4318885-claude-s-auto-services)
- [AutoTechIQ listing](https://www.autotechiq.com/auto-repair-shop/13723/claudes-auto-services)
- [Yahoo Local listing](https://local.yahoo.com/info-17713818-claude-s-auto-service-st-louis/)
- [RepairCost listing](https://repaircost.net/places/claude-s-auto-services)
- [Waze map link](https://www.waze.com/live-map/directions/us/mo/st.-louis/claudes-auto-services?to=place.ChIJvaYPtFjK2IcRTeQrC-SrxZk)

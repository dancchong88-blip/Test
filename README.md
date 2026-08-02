# Pedro's Tire Shop — Website

A bilingual (English / Español) single-page website for **Pedro's Tire Shop**,
a family-owned tire shop at **1802 N Main St, Houston, TX 77009**, serving the
Near Northside since 2006.

## Features

- **Bilingual toggle** — a flip-sign EN/ES switch in the header swaps all copy,
  the page `lang` attribute and the document title. The choice persists in
  `localStorage`, and Spanish-language browsers get Spanish by default.
- **Content grounded in research** — hours, phone, founding story (15+ years at
  Firestone & Pep Boys before opening in 2006), 4.8★ rating across 500+ public
  reviews, and services (new & used tires, flat repair, balancing, alignment,
  brakes, oil changes, mobile tire service).
- **Client segments** — sections for daily drivers, trucks & SUVs, work
  trucks/vans, and rideshare & delivery drivers.
- **Embedded Google Map** + one-tap call and directions links.
- **SEO & local search** — meta description and `schema.org/TireShop` JSON-LD
  with address, hours and languages.
- **Accessible & responsive** — semantic HTML, visible keyboard focus,
  `prefers-reduced-motion` respected, mobile-first layout.

## Stack

Plain HTML + CSS + vanilla JS — no build step. Fonts: Anton, Archivo,
IBM Plex Mono (Google Fonts).

## Run locally

Open `index.html` in a browser, or serve the folder:

```sh
python3 -m http.server 8000
# → http://localhost:8000
```

## Structure

```
index.html      Page markup (English defaults, data-i18n keys)
css/styles.css  Design system & layout
js/main.js      EN/ES dictionaries, language toggle, scroll reveals
```

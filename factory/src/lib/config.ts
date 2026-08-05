import { readFileSync } from 'node:fs';

const slug = process.env.SITE_SLUG;
if (!slug) throw new Error('SITE_SLUG env var is required');

export interface Service {
  slug: string;
  title: string;
  nav_label: string;
  summary: string;
  body: string[];
  bullets: string[];
  faq: { q: string; a: string }[];
}

export interface SiteConfig {
  slug: string;
  mode: 'preview' | 'production';
  family: string;
  entity: {
    name: string;
    phone: string | null;
    phone_href: string | null;
    city: string;
    state: string | null;
    city_state: string;
    metro: string;
    owner: string | null;
    owner_short: string | null;
    years: number | null;
    est_year: string | null;
    employees: number | null;
    license_number: string | null;
    license_display: string | null;
    license_status: string | null;
    domain: string | null;
  };
  brand: { display_name: string; short_name: string; initials: string; tagline: string };
  theme: {
    id: string;
    label: string;
    dark: boolean;
    fonts: {
      display: string;
      body: string;
      display_weight: number;
      display_tracking: string;
      display_transform: string;
    };
    palette: Record<string, string>;
    radius: string;
    hero_variant: 'ledger' | 'banner' | 'split';
    motif: string;
  };
  hero: {
    eyebrow: string;
    headline: string;
    subhead: string;
    cta_primary: string;
    cta_secondary: string | null;
    facts: { value: string; label: string }[];
  };
  trust_points: string[];
  services: Service[];
  service_area: { heading: string; blurb: string; localities_line: string };
  about: { heading: string; paragraphs: string[]; owner_line: string | null };
  contact: { form_intro: string; endpoint: string | null; hours_note: string };
  cta_band: { heading: string; sub: string };
  ui: {
    services_lede: string;
    services_page: { headline: string; lede: string };
    panel_caption: string;
    form_message_label: string;
    form_placeholder: string;
  };
  seo: { title: string; description: string; schema_type: string };
  footer: { line: string };
}

export const site: SiteConfig = JSON.parse(
  readFileSync(new URL(`../../../sites/${slug}/config.json`, import.meta.url), 'utf8'),
);

import { defineConfig } from 'astro/config';
import tailwindcss from '@tailwindcss/vite';
import { readFileSync } from 'node:fs';

const slug = process.env.SITE_SLUG;
if (!slug) throw new Error('SITE_SLUG env var is required (a slug from data/registry)');

const cfg = JSON.parse(
  readFileSync(new URL(`../sites/${slug}/config.json`, import.meta.url), 'utf8'),
);

const previewHost = process.env.PREVIEW_HOST ?? 'preview.example.com';
const site =
  cfg.mode === 'production' && cfg.entity.domain
    ? `https://${cfg.entity.domain}`
    : `https://${slug}.${previewHost}`;

export default defineConfig({
  site,
  outDir: `../dist/${slug}`,
  vite: { plugins: [tailwindcss()] },
});

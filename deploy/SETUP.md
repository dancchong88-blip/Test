# Preview hosting setup — one time, ~10 minutes

Architecture: one R2 bucket holds every built site (`<slug>/<path>`); one
Worker routes requests to it. Scales to all 1,619 entities on Cloudflare's
free/cheap tiers — no per-site projects, no per-site DNS.

Works in two stages: **stage 1** gives working preview URLs today on
`workers.dev` (path mode). **Stage 2** (optional, later) attaches your domain
for `https://<slug>.preview.<yourdomain>.com` links.

## Stage 1 — live today on workers.dev

Prereq: a Cloudflare account (free plan is fine) and Node 18+ locally.

```bash
cd deploy

# 1. Authenticate wrangler (opens browser; or set CLOUDFLARE_API_TOKEN with
#    a token scoped to Workers Scripts:Edit + Workers R2 Storage:Edit)
npx wrangler login

# 2. Create the bucket
npx wrangler r2 bucket create factory-previews

# 3. Deploy the router worker
npx wrangler deploy
#    -> note the printed URL: https://factory-previews.<account>.workers.dev

# 4. Set the upload credential (generate any long random string)
npx wrangler secret put DEPLOY_TOKEN
```

Then from the repo root, deploy built sites:

```bash
export PREVIEWS_ENDPOINT=https://factory-previews.<account>.workers.dev
export DEPLOY_TOKEN=<the same secret>
python3 pipeline/deploy.py --all-built
```

Preview URLs land in the registry (`pipeline.preview_url`) and print to the
console — e.g. `https://factory-previews.<account>.workers.dev/excelsior-roofing-co-san-francisco-ca/`.

## Stage 2 — wildcard subdomains on your domain (when ready)

1. Add (or move) a domain to the Cloudflare account, e.g. `yourdomain.com`.
2. DNS: add `*.preview` as a proxied CNAME to `yourdomain.com` (target is
   irrelevant once the route exists; proxy status must be on).
3. In `deploy/wrangler.toml`: set `PREVIEW_SUFFIX = "preview.yourdomain.com"`
   and uncomment the `routes` block with your domain. Redeploy:
   `npx wrangler deploy`.
4. Redeploy sites in subdomain mode so registry URLs and HTML are canonical:

```bash
export PREVIEW_HOST=preview.yourdomain.com
python3 pipeline/deploy.py --all-built --subdomain
```

Links become `https://<slug>.preview.yourdomain.com/`.

## Notes

- **Path vs subdomain mode:** builds use root-relative URLs, which is exactly
  right for subdomain serving. In path mode `deploy.py` rewrites
  `href/src/action="/..."` to `/<slug>/...` at upload time, so both modes
  serve correctly from the same builds.
- **noindex, twice:** every page carries a `noindex` robots meta in preview
  mode, and the worker adds `X-Robots-Tag: noindex` on every response.
- **No directory listing:** the worker serves known slugs only; the root
  returns 404 so the client list is never enumerable from a URL.
- **Removing a preview** (e.g. after a client signs, before production
  cutover): `python3 pipeline/deploy.py --delete <slug>`.
- **CI deploys (optional):** add `PREVIEWS_ENDPOINT` and `DEPLOY_TOKEN` as
  GitHub Actions secrets and append a deploy step to
  `.github/workflows/factory.yml` calling the same script.

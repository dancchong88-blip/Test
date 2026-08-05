#!/usr/bin/env python3
"""Upload built sites to the preview worker (deploy/worker.js + R2).

Usage:
    PREVIEWS_ENDPOINT=https://factory-previews.<acct>.workers.dev \
    DEPLOY_TOKEN=... \
    python3 pipeline/deploy.py <slug> [...]          # or --all-built

Options:
    --all-built      deploy every slug with a dist/ build
    --subdomain      subdomain mode: upload untouched and record
                     https://<slug>.<PREVIEW_HOST>/ preview URLs
                     (default is path mode for workers.dev, which rewrites
                     root-relative URLs to /<slug>/... at upload time)
    --delete <slug>  remove a site's objects from the bucket

After upload the homepage is smoke-checked (200 + business name) and the
registry entry advances: preview_url set, status -> preview_live.
"""

import concurrent.futures
import json
import mimetypes
import os
import re
import sys
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SITES = ROOT / "sites"
REGISTRY = ROOT / "data" / "registry"

ENDPOINT = os.environ.get("PREVIEWS_ENDPOINT", "").rstrip("/")
TOKEN = os.environ.get("DEPLOY_TOKEN", "")
PREVIEW_HOST = os.environ.get("PREVIEW_HOST", "")

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".mjs": "text/javascript; charset=utf-8",
    ".json": "application/json",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".avif": "image/avif",
    ".ico": "image/x-icon",
    ".woff2": "font/woff2",
    ".woff": "font/woff",
    ".txt": "text/plain; charset=utf-8",
    ".xml": "application/xml",
}

REWRITE_ATTRS = re.compile(r'(href|src|action)="/(?!/)')


def content_type(path):
    return CONTENT_TYPES.get(path.suffix.lower()) or \
        mimetypes.guess_type(path.name)[0] or "application/octet-stream"


def api(method, key, data=None, ctype=None):
    req = urllib.request.Request(
        f"{ENDPOINT}/__upload/{urllib.parse.quote(key)}",
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            **({"Content-Type": ctype} if ctype else {}),
        },
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.status


def upload_site(slug, path_mode):
    dist = DIST / slug
    if not dist.exists():
        return slug, f"no build at dist/{slug} — run build_batch first"

    files = [p for p in dist.rglob("*") if p.is_file()]
    if not files:
        return slug, "empty dist"

    def push(path):
        rel = path.relative_to(dist).as_posix()
        data = path.read_bytes()
        ctype = content_type(path)
        if path_mode and path.suffix == ".html":
            data = REWRITE_ATTRS.sub(rf'\1="/{slug}/', data.decode("utf-8")).encode("utf-8")
        for attempt in (1, 2, 3):
            try:
                api("PUT", f"{slug}/{rel}", data, ctype)
                return
            except Exception as exc:
                if attempt == 3:
                    raise RuntimeError(f"{rel}: {exc}") from exc

    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        list(pool.map(push, files))

    # Smoke check: homepage serves and carries the business name.
    preview_url = (
        f"https://{slug}.{PREVIEW_HOST}/" if not path_mode and PREVIEW_HOST
        else f"{ENDPOINT}/{slug}/"
    )
    config = json.loads((SITES / slug / "config.json").read_text(encoding="utf-8"))
    name = config["brand"]["display_name"]
    try:
        with urllib.request.urlopen(preview_url, timeout=30) as resp:
            body = resp.read().decode("utf-8", "replace")
        if resp.status != 200 or name not in body:
            return slug, f"smoke check failed at {preview_url}"
    except Exception as exc:
        return slug, f"smoke check error at {preview_url}: {exc}"

    reg_path = REGISTRY / f"{slug}.json"
    entity = json.loads(reg_path.read_text(encoding="utf-8"))
    entity["pipeline"]["preview_url"] = preview_url
    if entity["pipeline"]["status"] in ("queued", "generated", "built", "qa_pass"):
        entity["pipeline"]["status"] = "preview_live"
    entity["pipeline"]["updated_at"] = date.today().isoformat()
    reg_path.write_text(json.dumps(entity, indent=2, ensure_ascii=False) + "\n",
                        encoding="utf-8")
    return slug, None


def main():
    if not ENDPOINT or not TOKEN:
        sys.exit("Set PREVIEWS_ENDPOINT and DEPLOY_TOKEN (see deploy/SETUP.md).")

    args = sys.argv[1:]
    path_mode = "--subdomain" not in args
    args = [a for a in args if a != "--subdomain"]

    if args[:1] == ["--delete"]:
        for slug in args[1:]:
            api("DELETE", slug)
            print(f"deleted {slug}")
        return

    if "--all-built" in args:
        slugs = sorted(p.name for p in DIST.iterdir() if (p / "index.html").exists())
    else:
        slugs = args
    if not slugs:
        sys.exit(__doc__)

    failures = []
    for slug in slugs:
        slug, err = upload_site(slug, path_mode)
        if err:
            failures.append(slug)
            print(f"✗ {slug}: {err}")
        else:
            entity = json.loads((REGISTRY / f"{slug}.json").read_text(encoding="utf-8"))
            print(f"✓ {slug}  {entity['pipeline']['preview_url']}")

    mode = "path (workers.dev)" if path_mode else f"subdomain (*.{PREVIEW_HOST})"
    print(f"\n{len(slugs) - len(failures)}/{len(slugs)} deployed — mode: {mode}")
    if failures:
        sys.exit(1)


if __name__ == "__main__":
    main()

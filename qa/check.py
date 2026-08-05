#!/usr/bin/env python3
"""Post-build QA gates for factory output.

Usage:
    python3 qa/check.py <slug> [<slug> ...]
    python3 qa/check.py --all

Checks every HTML page in dist/<slug>/ against the quality bar:
  structure   exactly one h1; <title>; meta description (40-170 chars);
              viewport meta; lang attribute
  links       every internal href/src resolves inside the built site
  schema      JSON-LD parses; @type, name, address present; name matches
              the registry entity
  robots      preview builds are noindex; production builds are not
  nap         registry phone appears on every page (when the entity has one)
  forms       every input/select/textarea has an associated <label>;
              honeypot field present
  a11y        inline svgs are aria-hidden or labelled; no empty links
  weight      page HTML <= 200 KB; site CSS total <= 150 KB

Exit code 1 if any site fails; per-site findings printed.
"""

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SITES = ROOT / "sites"
REGISTRY = ROOT / "data" / "registry"


class PageScan(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.h1 = 0
        self.title = None
        self._in_title = False
        self.meta = {}
        self.lang = None
        self.links = []
        self.assets = []
        self.jsonld = []
        self._in_jsonld = False
        self._jsonld_buf = []
        self.inputs = []
        self.labels_for = set()
        self.svgs_unlabelled = 0
        self._svg_depth = 0
        self._a_stack = []
        self.empty_links = 0
        self.text = []
        self._open = []          # (tag, sets_hidden)
        self._hidden_depth = 0

    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "source", "track", "wbr"}

    def _push(self, tag, hidden):
        if tag not in self.VOID:
            self._open.append((tag, hidden))
            if hidden:
                self._hidden_depth += 1

    @property
    def in_hidden(self):
        return self._hidden_depth > 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self._push(tag, a.get("aria-hidden") == "true")
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "h1":
            self.h1 += 1
        elif tag == "title":
            self._in_title = True
        elif tag == "meta":
            if a.get("name"):
                self.meta[a["name"]] = a.get("content", "")
        elif tag == "a":
            href = a.get("href", "")
            self.links.append(href)
            self._a_stack.append({"has_content": False, "labelled": "aria-label" in a})
        elif tag in ("img", "script", "link"):
            src = a.get("src") or a.get("href")
            if src:
                self.assets.append(src)
            if tag == "img" and "alt" not in a:
                self.svgs_unlabelled += 1  # counts as unlabelled graphic
        elif tag == "script" and a.get("type") == "application/ld+json":
            pass
        elif tag == "svg":
            self._svg_depth += 1
            if self._a_stack:
                self._a_stack[-1]["has_content"] = True
            if (not self.in_hidden and a.get("aria-hidden") != "true"
                    and "aria-label" not in a and "role" not in a):
                self.svgs_unlabelled += 1
        elif tag in ("input", "select", "textarea"):
            if (a.get("type") not in ("hidden", "submit")
                    and not self.in_hidden and a.get("aria-hidden") != "true"):
                self.inputs.append(a.get("id"))
        elif tag == "label" and a.get("for"):
            self.labels_for.add(a["for"])

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        for i in range(len(self._open) - 1, -1, -1):
            if self._open[i][0] == tag:
                if self._open[i][1]:
                    self._hidden_depth -= 1
                del self._open[i]
                break
        if tag == "title":
            self._in_title = False
        elif tag == "a" and self._a_stack:
            st = self._a_stack.pop()
            if not st["has_content"] and not st["labelled"]:
                self.empty_links += 1
        elif tag == "svg":
            self._svg_depth = max(0, self._svg_depth - 1)
        elif tag == "script":
            if self._in_jsonld:
                self.jsonld.append("".join(self._jsonld_buf))
                self._in_jsonld = False
                self._jsonld_buf = []

    def handle_data(self, data):
        if self._in_title:
            self.title = (self.title or "") + data
        if self._in_jsonld:
            self._jsonld_buf.append(data)
        if data.strip():
            self.text.append(data.strip())
            if self._a_stack:
                self._a_stack[-1]["has_content"] = True


def extract_jsonld(html):
    return re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', html, re.S)


def check_site(slug):
    problems = []
    dist = DIST / slug
    if not dist.exists():
        return [f"dist/{slug} missing — build it first"]

    config = json.loads((SITES / slug / "config.json").read_text(encoding="utf-8"))
    entity = json.loads((REGISTRY / f"{slug}.json").read_text(encoding="utf-8"))
    phone = entity["identity"].get("phone")
    mode = config["mode"]

    pages = sorted(dist.rglob("index.html"))
    if not pages:
        return [f"{slug}: no pages built"]

    css_total = sum(p.stat().st_size for p in dist.rglob("*.css"))
    if css_total > 150_000:
        problems.append(f"css weight {css_total // 1000}KB > 150KB")

    for page in pages:
        rel = "/" + str(page.parent.relative_to(dist)).replace(".", "").strip("/")
        rel = rel if rel == "/" else rel + "/"
        html = page.read_text(encoding="utf-8")
        scan = PageScan()
        scan.feed(html)

        if page.stat().st_size > 200_000:
            problems.append(f"{rel}: HTML {page.stat().st_size // 1000}KB > 200KB")
        if scan.h1 != 1:
            problems.append(f"{rel}: {scan.h1} h1 elements (want exactly 1)")
        if not scan.title:
            problems.append(f"{rel}: missing <title>")
        desc = scan.meta.get("description", "")
        if not 40 <= len(desc) <= 170:
            problems.append(f"{rel}: meta description length {len(desc)} outside 40-170")
        if "viewport" not in scan.meta:
            problems.append(f"{rel}: missing viewport meta")
        if scan.lang != "en":
            problems.append(f"{rel}: html lang != en")

        robots = scan.meta.get("robots", "")
        if mode == "preview" and "noindex" not in robots:
            problems.append(f"{rel}: preview build missing noindex")
        if mode == "production" and "noindex" in robots:
            problems.append(f"{rel}: production build is noindex")

        for href in scan.links + scan.assets:
            if href.startswith(("http://", "https://", "tel:", "mailto:", "#", "data:")):
                continue
            target = href.split("#")[0].split("?")[0]
            if not target:
                continue
            fs = dist / target.lstrip("/")
            ok = fs.exists() or (fs / "index.html").exists() or (
                fs.with_suffix("") / "index.html").exists()
            if not ok:
                problems.append(f"{rel}: broken internal link {href}")

        blobs = extract_jsonld(html)
        if rel == "/":
            if not blobs:
                problems.append(f"{rel}: no JSON-LD structured data")
            for blob in blobs:
                try:
                    data = json.loads(blob)
                    for key in ("@type", "name", "address"):
                        if key not in data:
                            problems.append(f"{rel}: JSON-LD missing {key}")
                    if data.get("name") != entity["identity"]["name"]:
                        problems.append(f"{rel}: JSON-LD name != registry name")
                except json.JSONDecodeError:
                    problems.append(f"{rel}: JSON-LD does not parse")

        if phone:
            page_text = " ".join(scan.text)
            if phone not in page_text:
                problems.append(f"{rel}: registry phone {phone} not visible on page")

        for input_id in scan.inputs:
            if input_id is None or input_id not in scan.labels_for:
                problems.append(f"{rel}: form control without label ({input_id})")
        if rel == "/contact/" and 'name="company_website"' not in html:
            problems.append(f"{rel}: honeypot field missing")

        if scan.svgs_unlabelled:
            problems.append(f"{rel}: {scan.svgs_unlabelled} svg/img without aria-hidden/alt")
        if scan.empty_links:
            problems.append(f"{rel}: {scan.empty_links} links with no accessible text")

    return problems


def main():
    if "--all" in sys.argv:
        slugs = sorted(p.name for p in SITES.iterdir() if (p / "config.json").exists())
    else:
        slugs = [a for a in sys.argv[1:] if not a.startswith("-")]
    if not slugs:
        sys.exit(__doc__)

    failed = False
    for slug in slugs:
        problems = check_site(slug)
        if problems:
            failed = True
            print(f"✗ {slug}")
            for p in problems:
                print(f"    {p}")
        else:
            print(f"✓ {slug}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

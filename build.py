"""Build the portfolio site.

    python build.py            # writes the site to ./dist
    python build.py --check    # build, then verify every local link and #anchor

All content lives in content/profile.yaml. You should not need to edit this
file to update the portfolio.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import sys
from html.parser import HTMLParser
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup, escape

ROOT = Path(__file__).parent
CONTENT = ROOT / "content" / "profile.yaml"
TEMPLATES = ROOT / "templates"
STATIC = ROOT / "static"
DIST = ROOT / "dist"

# Small inline line icons (24x24, stroke = currentColor). Add more here if needed.
_ICONS = {
    "code": '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/>',
    "flow": '<rect x="2" y="4" width="6" height="5" rx="1"/><rect x="16" y="4" width="6" height="5" rx="1"/><rect x="9" y="15" width="6" height="5" rx="1"/><path d="M8 6.5h8M5 9v3.5h7V15M19 9v3.5h-7"/>',
    "cloud": '<path d="M7 18h10a4 4 0 0 0 .6-7.96A6 6 0 0 0 6.1 9.2 4.5 4.5 0 0 0 7 18z"/>',
    "cluster": '<circle cx="12" cy="5" r="2.2"/><circle cx="5" cy="18" r="2.2"/><circle cx="19" cy="18" r="2.2"/><circle cx="12" cy="13" r="2.2"/><path d="M12 7.2v3.6M10.3 14.4l-3.6 2.4M13.7 14.4l3.6 2.4"/>',
    "warehouse": '<path d="M3 9l9-5 9 5v11H3z"/><path d="M7 20v-7h10v7M7 16h10"/>',
    "orchestrate": '<circle cx="5" cy="6" r="2"/><circle cx="5" cy="18" r="2"/><circle cx="19" cy="12" r="2"/><path d="M7 6h3a3 3 0 0 1 3 3v0a3 3 0 0 0 3 3h1M7 18h3a3 3 0 0 0 3-3v0a3 3 0 0 1 3-3"/>',
    "database": '<ellipse cx="12" cy="5.5" rx="7" ry="2.5"/><path d="M5 5.5v13c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5v-13M5 12c0 1.4 3.1 2.5 7 2.5s7-1.1 7-2.5"/>',
    "infra": '<rect x="3" y="4" width="18" height="6" rx="1.5"/><rect x="3" y="14" width="18" height="6" rx="1.5"/><path d="M7 7h.01M7 17h.01M11 7h6M11 17h6"/>',
    "api": '<path d="M4 12h4l2-5 4 10 2-5h4"/>',
    "ai": '<rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9.5" y="9.5" width="5" height="5" rx="1"/><path d="M9 3v3M15 3v3M9 18v3M15 18v3M3 9h3M3 15h3M18 9h3M18 15h3"/>',
    "doc": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>',
    "download": '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
    "pin": '<path d="M12 21s-7-6.1-7-11.5a7 7 0 0 1 14 0C19 14.9 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "model": '<rect x="3" y="4" width="7" height="6" rx="1"/><rect x="14" y="4" width="7" height="6" rx="1"/><rect x="8.5" y="15" width="7" height="6" rx="1"/><path d="M10 7h4M6.5 10v2.5H12V15M17.5 10v2.5H12"/>',
    "shield": '<path d="M12 3l7 3v5c0 4.5-3 8.3-7 10-4-1.7-7-5.5-7-10V6z"/><path d="M9 12l2 2 4-4"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z"/>',
    "star": '<circle cx="12" cy="12" r="3"/><circle cx="12" cy="3.5" r="1.8"/><circle cx="20" cy="9" r="1.8"/><circle cx="17" cy="19.5" r="1.8"/><circle cx="7" cy="19.5" r="1.8"/><circle cx="4" cy="9" r="1.8"/><path d="M12 9V5.3M14.8 11l3.5-1.5M13.8 14.4l2.2 3.4M10.2 14.4L8 17.8M9.2 11L5.7 9.5"/>',
    "grid": '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M3 15h18M9 3v18M15 3v18"/>',
    "columns": '<rect x="3" y="4" width="4" height="16" rx="1"/><rect x="10" y="4" width="4" height="16" rx="1"/><rect x="17" y="4" width="4" height="16" rx="1"/>',
    "transfer": '<path d="M4 8h13M13 4l4 4-4 4M20 16H7M11 12l-4 4 4 4"/>',
    "key": '<circle cx="8" cy="15" r="4"/><path d="M11 12l9-9M16 7l2 2M14 9l2 2"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3M12 15v2"/>',
    "cubes": '<path d="M12 2l4 2.3v4.6L12 11 8 8.9V4.3z"/><path d="M7 11l4 2.3v4.6L7 20l-4-2.1v-4.6z"/><path d="M17 11l4 2.3v4.6L17 20l-4-2.1v-4.6z"/>',
    "bolt": '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
    "trend": '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
    "function": '<rect x="3" y="3" width="18" height="18" rx="4"/><path d="M14.5 7.5c-1.8-.6-3 .2-3.3 2L10 16.5c-.3 1.6-1.5 2.2-3 1.6M8.5 11.5h6"/>',
    "container": '<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9z"/><path d="M4 7.5l8 4.5 8-4.5M12 12v9"/>',
    "queue": '<rect x="3" y="8" width="4" height="8" rx="1"/><rect x="10" y="8" width="4" height="8" rx="1"/><rect x="17" y="8" width="4" height="8" rx="1"/><path d="M2 20h20"/>',
    "bucket": '<ellipse cx="12" cy="6" rx="8" ry="2.5"/><path d="M4 6l1.8 13c.2 1.2 2.9 2 6.2 2s6-.8 6.2-2L20 6"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M16 16l5 5M8 11h6M11 8v6"/>',
    "server": '<rect x="4" y="3" width="16" height="7" rx="1.5"/><rect x="4" y="14" width="16" height="7" rx="1.5"/><path d="M8 6.5h.01M8 17.5h.01M12 6.5h5M12 17.5h5"/>',
    "image": '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="M21 16l-5-5-9 9"/>',
    "chart": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
    "catalog": '<path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3z"/><path d="M5 17a3 3 0 0 1 3-3h11M9 8h6"/>',
    "bell": '<path d="M6 16V11a6 6 0 1 1 12 0v5l2 2H4z"/><path d="M10 20a2 2 0 0 0 4 0"/>',
    "sketch": '<path d="M3 18c2-6 4-9 6-9s2 6 4 6 3-7 5-9 3-1 3-1"/><path d="M3 21h18"/>',
    "check": '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l2.6 2.6L16 9.6"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "chat": '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 9h8M8 12h5"/>',
    "linkedin": '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10.5V17M8 7.2v.01M12 17v-6.5M12 13.5c0-1.7 1-3 2.6-3S17 11.6 17 13.3V17"/>',
    "github": '<path d="M9 19c-4.3 1.4-4.3-2.5-6-3m12 5v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12.3 12.3 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/>',
}


def icon(name: str) -> Markup:
    body = _ICONS.get(name)
    if body is None:
        raise KeyError(f"Unknown icon '{name}'. Choose one of: {', '.join(sorted(_ICONS))}")
    return Markup(
        '<svg class="icon" viewBox="0 0 24 24" width="20" height="20" fill="none" '
        'stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true" focusable="false">{body}</svg>'
    )


def json_ld(data: dict) -> str:
    p = data["person"]
    doc = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": p["name"],
        "jobTitle": p["title"],
        "url": data["site"]["url"],
        "email": f"mailto:{p['email']}",
        "address": {"@type": "PostalAddress", "addressRegion": p["location"]},
        "sameAs": [p["linkedin"], p["github"]],
        "alumniOf": [{"@type": "CollegeOrUniversity", "name": e["school"]} for e in data["education"]],
        "knowsAbout": [i for s in data["skills"][:6] for i in s["items"][:3]],
    }
    if data.get("experience"):
        doc["worksFor"] = {"@type": "Organization", "name": data["experience"][0]["company"]}
    # Escape "</" so the JSON can never close the <script> tag early.
    return json.dumps(doc, ensure_ascii=False).replace("</", "<\\/")


def build() -> Path:
    data = yaml.safe_load(CONTENT.read_text(encoding="utf-8"))
    if not data["site"]["url"].endswith("/"):
        data["site"]["url"] += "/"

    env = Environment(
        loader=FileSystemLoader(TEMPLATES),
        autoescape=True,
        undefined=StrictUndefined,
        trim_blocks=False,
        lstrip_blocks=True,
    )
    env.globals["icon"] = icon

    # tool name -> static/logos/tech/<file>.svg (case-insensitive), see `icons:` in profile.yaml
    icon_map = {str(k).strip().lower(): v for k, v in (data.get("icons") or {}).items()}
    missing = sorted({v for v in icon_map.values() if not str(v).startswith("glyph:") and not (STATIC / "logos" / "tech" / f"{v}.svg").exists()})
    bad_glyphs = sorted({v for v in icon_map.values() if str(v).startswith("glyph:") and v[6:] not in _ICONS})
    if bad_glyphs:
        raise SystemExit(f"icons: unknown glyphs {', '.join(bad_glyphs)}. Available: {', '.join(sorted(_ICONS))}")
    if missing:
        raise SystemExit(f"icons: these files are missing from static/logos/tech/: {', '.join(missing)}")

    def tech_icon(name: str) -> str:
        """Logo path for a tool, "glyph:<name>" for a drawn symbol, or ""."""
        stem = icon_map.get(str(name).strip().lower())
        if not stem:
            return ""
        return stem if stem.startswith("glyph:") else f"logos/tech/{stem}.svg"

    env.globals["tech_icon"] = tech_icon

    # Bold the measurable results inside a sentence (40+, 30%, ~500 GB, 140–180 million, 99.9%).
    metric_re = re.compile(r"(~?\d[\d,.]*(?:\s?[–-]\s?\d[\d,.]*)?(?:\s?(?:%|\+|GB|TB|million|billion)))")

    def metrics(text: str) -> Markup:
        return Markup(metric_re.sub(r'<strong class="num">\1</strong>', str(escape(text))))

    env.filters["metrics"] = metrics
    html = env.get_template("index.html.j2").render(
        **data,
        json_ld=json_ld(data),
        year=dt.date.today().year,
        build_id=dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d%H%M"),
    )

    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(STATIC, DIST)
    (DIST / "index.html").write_text(html, encoding="utf-8")
    (DIST / ".nojekyll").write_text("", encoding="utf-8")
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {data['site']['url']}sitemap.xml\n")
    (DIST / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f"<url><loc>{data['site']['url']}</loc><lastmod>{dt.date.today().isoformat()}</lastmod></url>"
        "</urlset>\n"
    )
    return DIST / "index.html"


class _Links(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: set[str] = set()
        self.refs: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        for key in ("href", "src"):
            if a.get(key):
                self.refs.append(a[key])


def check(index: Path) -> int:
    parser = _Links()
    parser.feed(index.read_text(encoding="utf-8"))
    problems, external = [], set()
    for ref in parser.refs:
        if ref.startswith(("http://", "https://")):
            external.add(ref)
        elif ref.startswith("mailto:"):
            if not re.fullmatch(r"mailto:[^@\s]+@[^@\s]+\.\w+", ref):
                problems.append(f"bad mailto: {ref}")
        elif ref.startswith("#"):
            if ref != "#" and ref[1:] not in parser.ids:
                problems.append(f"missing anchor: {ref}")
        else:
            path = ref.split("?")[0].split("#")[0]
            if not (DIST / path).exists():
                problems.append(f"missing file: {ref}")
    for p in problems:
        print("  ✗", p)
    print(f"Checked {len(parser.refs)} links: {len(problems)} problem(s); "
          f"{len(external)} external links (check with: python build.py --check-external).")
    return 1 if problems else 0


def check_external(index: Path) -> int:
    import urllib.request

    site_url = yaml.safe_load(CONTENT.read_text(encoding="utf-8"))["site"]["url"].rstrip("/")

    parser = _Links()
    parser.feed(index.read_text(encoding="utf-8"))
    bad = 0
    for url in sorted({r for r in parser.refs if r.startswith("http")}):
        if url.rstrip("/") == site_url:
            print("  ~ skipped (your own site; live only after deployment):", url)
            continue
        if "linkedin.com" in url:
            print("  ~ skipped (LinkedIn blocks automated checks):", url)
            continue
        try:
            req = urllib.request.Request(url, method="GET", headers={"User-Agent": "portfolio-link-check"})
            with urllib.request.urlopen(req, timeout=15) as r:
                print(f"  ✓ {r.status} {url}")
        except Exception as e:  # noqa: BLE001
            bad += 1
            print(f"  ✗ {url}: {e}")
    return 1 if bad else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="verify local links and anchors")
    ap.add_argument("--check-external", action="store_true", help="also request every external link")
    args = ap.parse_args()
    out = build()
    print(f"Built {out.relative_to(ROOT)}")
    code = 0
    if args.check or args.check_external:
        code |= check(out)
    if args.check_external:
        code |= check_external(out)
    sys.exit(code)

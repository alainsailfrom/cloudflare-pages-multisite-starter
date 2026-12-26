#!/usr/bin/env python3
"""Build one or more static sites from shared templates and per-site content.

Usage:
    python3 build.py              # build all sites
    python3 build.py harbor-city  # build one site
"""
import html
import json
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITES = ROOT / "sites"
TEMPLATES = ROOT / "shared" / "templates"
SHARED_STATIC = ROOT / "shared" / "static"


def parse_page(path: Path) -> dict:
    """Read a content file: 'key: value' metadata, a blank line, then the body."""
    text = path.read_text(encoding="utf-8")
    head, _, body = text.partition("\n\n")
    meta = {}
    for line in head.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip()
    slug = meta.get("slug") or ("" if path.stem == "index" else path.stem)
    return {"meta": meta, "body": body.strip(), "slug": slug, "name": path.stem}


def render_body(body: str) -> str:
    """Convert a tiny subset of Markdown (headings and paragraphs) to HTML."""
    out = []
    for block in body.split("\n\n"):
        block = block.strip()
        if not block:
            continue
        if block.startswith("## "):
            out.append(f"<h2>{html.escape(block[3:].strip())}</h2>")
        elif block.startswith("# "):
            out.append(f"<h1>{html.escape(block[2:].strip())}</h1>")
        else:
            out.append(f"<p>{html.escape(' '.join(block.split()))}</p>")
    return "\n".join(out)


def page_url(base: str, slug: str) -> str:
    return f"{base}/" if not slug else f"{base}/{slug}/"


def build_site(site_dir: Path) -> None:
    config = json.loads((site_dir / "site.json").read_text(encoding="utf-8"))
    base = config["url"].rstrip("/")
    layout = (TEMPLATES / "page.html").read_text(encoding="utf-8")
    dist = site_dir / "dist"
    if dist.exists():
        shutil.rmtree(dist)
    dist.mkdir(parents=True)

    pages = [parse_page(p) for p in sorted((site_dir / "pages").glob("*.txt"))]
    nav = "\n".join(
        f'      <a href="{html.escape(item["href"])}">{html.escape(item["label"])}</a>'
        for item in config.get("nav", [])
    )

    for page in pages:
        meta = page["meta"]
        title = meta.get("title", config["name"])
        description = meta.get("description", config.get("description", ""))
        canonical = page_url(base, page["slug"])
        doc = (
            layout.replace("{{lang}}", html.escape(config.get("lang", "en")))
            .replace("{{title}}", html.escape(title))
            .replace("{{description}}", html.escape(description))
            .replace("{{canonical}}", html.escape(canonical))
            .replace("{{site_name}}", html.escape(config["name"]))
            .replace("{{nav}}", nav)
            .replace("{{content}}", render_body(page["body"]))
            .replace("{{year}}", str(date.today().year))
        )
        target = dist / "index.html" if not page["slug"] else dist / page["slug"] / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(doc, encoding="utf-8")

    write_sitemap(dist, base, pages)
    (dist / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {base}/sitemap.xml\n", encoding="utf-8"
    )
    shutil.copytree(SHARED_STATIC, dist / "static", dirs_exist_ok=True)
    site_static = site_dir / "static"
    if site_static.exists():
        shutil.copytree(site_static, dist / "static", dirs_exist_ok=True)
    print(f"built {site_dir.name}: {len(pages)} pages -> {dist.relative_to(ROOT)}")


def write_sitemap(dist: Path, base: str, pages: list) -> None:
    today = date.today().isoformat()
    urls = "\n".join(
        f"  <url><loc>{html.escape(page_url(base, p['slug']))}</loc><lastmod>{today}</lastmod></url>"
        for p in pages
    )
    (dist / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}\n</urlset>\n",
        encoding="utf-8",
    )


def main(argv: list) -> int:
    if argv:
        targets = [SITES / name for name in argv]
        missing = [t.name for t in targets if not (t / "site.json").exists()]
        if missing:
            print("unknown site(s): " + ", ".join(missing), file=sys.stderr)
            return 1
    else:
        targets = sorted(d for d in SITES.iterdir() if (d / "site.json").exists())
    for site_dir in targets:
        build_site(site_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

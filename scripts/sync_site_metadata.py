#!/usr/bin/env python3
import json, re
from pathlib import Path
from html import escape
from urllib.parse import urljoin

root = Path(__file__).resolve().parents[1]
config = json.loads((root / "data/site.json").read_text(encoding="utf-8"))
seo, hero, header = config.get("seo", {}), config.get("hero", {}), config.get("header", {})
canonical = seo.get("canonicalUrl", "").strip()
if not canonical:
    raise SystemExit("seo.canonicalUrl is empty; refusing incomplete canonical metadata.")
title = escape(seo.get("title", ""), quote=True)
description = escape(seo.get("description", ""), quote=True)
og_image = escape(urljoin(canonical, seo.get("ogImage", "")), quote=True)
canonical_e = escape(canonical, quote=True)
desktop = escape(hero.get("desktopBanner", ""), quote=True)
mobile = escape(hero.get("mobileBanner", ""), quote=True)
logo = escape(header.get("logo", ""), quote=True)
if not all((title, description, og_image, desktop)):
    raise SystemExit("Missing SEO title/description, OG image, or desktop hero.")
block = f"""<!-- SEO:BEGIN -->
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" id="canonicalLink" href="{canonical_e}">
<meta property="og:type" content="website">
<meta property="og:locale" content="vi_VN">
<meta property="og:site_name" content="Báo và Phát thanh, Truyền hình Thanh Hóa">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{canonical_e}">
<meta property="og:image" content="{og_image}">
<meta property="og:image:alt" content="{title}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{description}">
<meta name="twitter:image" content="{og_image}">
<link rel="preload" as="image" href="{escape(urljoin(canonical, hero.get('desktopBanner','')), quote=True)}" fetchpriority="high">
<!-- SEO:END -->"""
index = root / "index.html"
html = index.read_text(encoding="utf-8")
if "<!-- SEO:BEGIN -->" in html and "<!-- SEO:END -->" in html:
    a = html.index("<!-- SEO:BEGIN -->")
    b = html.index("<!-- SEO:END -->") + len("<!-- SEO:END -->")
    html = html[:a] + block + html[b:]
else:
    html = re.sub(r"<title>[\\s\\S]*?</title>", lambda _: block, html, count=1)
if logo:
    html = re.sub(r'<img src="[^"]*" data-site-logo', f'<img src="{logo}" data-site-logo', html)
if desktop:
    html = re.sub(r'(<img id="heroDesktopImage" src=")[^"]*(")', lambda m: m.group(1)+desktop+m.group(2), html)
if mobile:
    html = re.sub(r'<source id="heroMobileSource"[^>]*>', f'<source id="heroMobileSource" srcset="{mobile}" media="(max-width: 767px)">', html)
index.write_text(html, encoding="utf-8")
print("Synchronized static SEO and CMS-managed image paths.")

import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from urllib.parse import urljoin, urlparse, parse_qs, urlencode, urlunparse
# Scheduled topic feed synchronizer; metadata is sourced from the official topic pages.
import requests
from bs4 import BeautifulSoup

DEFAULT_TOPIC = "https://baothanhhoa.vn/topic/80-nam-ngay-toan-quoc-khang-chien-t68"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE_FILE = os.path.join(ROOT, "data", "site.json")
OUT_FILE = os.path.join(ROOT, "data", "articles.json")
TOPIC_PATH = urlparse(DEFAULT_TOPIC).path.rstrip("/")
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; ThanhHoaLandingPageBot/1.0; +https://github.com/hungpvttv/80-nam-ngay-toan-quoc-khang-chien)",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "vi-VN,vi;q=0.9,en;q=0.8",
}
SESSION = requests.Session()
SESSION.headers.update(HEADERS)

def read_json(path, fallback):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return fallback

def clean_text(value):
    return re.sub(r"\s+", " ", value or "").strip()

def absolute_url(value, base):
    if not value:
        return ""
    url = urljoin(base, value.strip())
    p = urlparse(url)
    if p.scheme not in ("http", "https") or p.netloc.lower() not in ("baothanhhoa.vn", "www.baothanhhoa.vn"):
        return ""
    return urlunparse((p.scheme, p.netloc, p.path, "", "", ""))

def article_links(soup, page_url):
    found = {}
    for a in soup.select("a[href]"):
        href = absolute_url(a.get("href"), page_url)
        title = clean_text(a.get_text(" ", strip=True)) or clean_text(a.get("title", ""))
        if not href or not href.lower().endswith(".htm") or len(title) < 12:
            continue
        if href in found:
            continue
        found[href] = title
    return found

def next_page_urls(soup, current_url):
    urls = []
    for a in soup.select('a[rel="next"], a[href]'):
        label = clean_text(a.get_text(" ", strip=True)).lower()
        href = a.get("href", "")
        if a.get("rel") and "next" in a.get("rel"):
            u = urljoin(current_url, href)
            if urlparse(u).netloc.endswith("baothanhhoa.vn"):
                urls.append(u)
        elif any(x in label for x in ("xem thêm", "trang sau", "tiếp theo", "next")):
            u = urljoin(current_url, href)
            if urlparse(u).netloc.endswith("baothanhhoa.vn") and u != current_url:
                urls.append(u)
    for node in soup.select("[data-url], [data-href]"):
        label = clean_text(node.get_text(" ", strip=True)).lower()
        if any(x in label for x in ("xem thêm", "trang sau", "tiếp theo", "next")):
            u = node.get("data-url") or node.get("data-href")
            if u:
                urls.append(urljoin(current_url, u))
    return list(dict.fromkeys(urls))

def fetch_listing(topic_url):
    collected = {}
    visited = set()
    queue = [topic_url]
    page_number = 1
    while page_number <= 50:
        if queue:
            url = queue.pop(0)
        else:
            # Fallback for sites whose “load more” control uses a page query parameter.
            parsed = urlparse(topic_url)
            params = parse_qs(parsed.query)
            params["page"] = [str(page_number)]
            url = urlunparse((parsed.scheme, parsed.netloc, parsed.path, parsed.params, urlencode(params, doseq=True), parsed.fragment))
        if url in visited:
            page_number += 1
            continue
        visited.add(url)
        response = SESSION.get(url, timeout=30)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        before = len(collected)
        collected.update(article_links(soup, url))
        for nxt in next_page_urls(soup, url):
            if nxt not in visited and nxt not in queue:
                queue.append(nxt)
        # The topic page may expose pagination through a query parameter rather than a normal link.
        # Stop when the page repeats the same article set.
        if len(collected) == before:
            break
        page_number += 1
    return collected

def article_metadata(item):
    url, fallback_title = item
    try:
        response = SESSION.get(url, timeout=25)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        topic_present = any(
            urlparse(urljoin(url, a.get("href", ""))).path.rstrip("/") == TOPIC_PATH
            for a in soup.select("a[href]")
        ) or TOPIC_PATH in response.text
        # Video entries can be listed directly in the official topic feed
        # without carrying the topic backlink on their own video detail page.
        is_topic_video = urlparse(url).path.startswith("/video/")
        if not topic_present and not is_topic_video:
            return None
        def meta(*selectors):
            for selector in selectors:
                tag = soup.select_one(selector)
                if tag:
                    value = tag.get("content") or tag.get("datetime") or tag.get_text(" ", strip=True)
                    if value:
                        return clean_text(value)
            return ""
        title = meta('meta[property="og:title"]', 'meta[name="twitter:title"]') or clean_text((soup.find("h1") or {}).get_text(" ", strip=True)) or fallback_title
        image = meta('meta[property="og:image"]', 'meta[name="twitter:image"]')
        if image:
            image = urljoin(url, image)
        date = meta('meta[property="article:published_time"]', 'meta[name="pubdate"]', 'time[datetime]', 'time')
        if date:
            try:
                dt = datetime.fromisoformat(date.replace("Z", "+00:00"))
                date = dt.strftime("%Y-%m-%d")
            except ValueError:
                match = re.search(r"(\d{1,2}:\d{2}\s+\d{1,2}/\d{1,2}/\d{4}|\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{2}-\d{2})", date)
                date = match.group(1) if match else date
                dmy = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", date)
                if dmy:
                    day, month, year = dmy.groups()
                    date = f"{year}-{int(month):02d}-{int(day):02d}"
        return {
            "title": title,
            "url": url,
            "source": "Báo Thanh Hóa",
            "date": date,
            "image": image,
            "visible": True,
            "pinned": False,
            "order": 100,
        }
    except Exception as exc:
        print(f"Article fetch failed: {url} :: {exc}", file=sys.stderr)
        return None

def main():
    site = read_json(SITE_FILE, {})
    article_config = site.get("articles") or {}
    event_name = os.getenv("GITHUB_EVENT_NAME", "")
    if article_config.get("autoUpdate", True) is False and event_name != "workflow_dispatch":
        print("Automatic topic sync is disabled in CMS; scheduled sync skipped.")
        return
    source = article_config.get("sourceUrl") or DEFAULT_TOPIC
    topic_url = source if source.startswith("https://baothanhhoa.vn/topic/") else DEFAULT_TOPIC
    print(f"Fetching topic: {topic_url}")
    candidates = fetch_listing(topic_url)
    print(f"Found {len(candidates)} candidate article links on topic listing.")
    previous = read_json(OUT_FILE, [])
    previous_by_url = {x.get("url"): x for x in previous if isinstance(x, dict) and x.get("url")}
    results = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = [pool.submit(article_metadata, item) for item in candidates.items()]
        for future in as_completed(futures):
            article = future.result()
            if not article:
                continue
            old = previous_by_url.get(article["url"], {})
            for key in ("visible", "pinned", "order"):
                if key in old:
                    article[key] = old[key]
            results.append(article)
    if not results:
        raise RuntimeError("No topic-tagged articles were verified. Keeping existing articles.json unchanged.")
    def date_key(item):
        raw = item.get("date", "")
        for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
            try:
                return datetime.strptime(raw[:10], fmt).timestamp()
            except ValueError:
                pass
        try:
            return datetime.fromisoformat(raw.replace("Z", "+00:00")).timestamp()
        except ValueError:
            return 0
    # Retain previously discovered topic articles if the publisher changes pagination or removes older cards.
    known = {x.get("url"): x for x in results if x.get("url")}
    for old in previous:
        if isinstance(old, dict) and old.get("url") and old["url"] not in known:
            results.append(old)
    results.sort(key=date_key, reverse=True)
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"Updated {OUT_FILE} with {len(results)} verified topic articles.")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Google News Scraper — free command-line tool.

Fetch Google News straight from the public RSS feeds: no API key,
no login, no proxy. One keyword search or one topic feed per run,
English (en-US) edition.

Free self-hosted version. A hosted version on Apify adds 40+ languages,
images, multi-topic batches, scheduled monitoring and dataset export:
https://apify.com/commanding_hotdog/google-news-scraper

Examples
--------
  python gnews_scraper.py --query "artificial intelligence" --time-filter lastDay
  python gnews_scraper.py --topic TECHNOLOGY --max-items 25
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import time
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from typing import Any, Dict, List
from urllib.parse import quote

import requests

USER_AGENT = "gnews-scraper-cli/1.0"
REQUEST_TIMEOUT = 30.0

# The free version is single-language (English, US edition).
LANGUAGE = "en-US"
COUNTRY = "US"

# RSS time suffixes appended to the query
TIME_SUFFIX = {
    "lastHour": " when:1h",
    "lastDay": " when:1d",
    "lastWeek": " when:7d",
    "lastMonth": " when:1m",
    "lastYear": " when:1y",
}

TOPICS = ("WORLD", "NATION", "BUSINESS", "TECHNOLOGY",
          "ENTERTAINMENT", "SPORTS", "SCIENCE", "HEALTH")


def parse_rss(xml_text: str, query: str, topic: str) -> List[Dict[str, Any]]:
    """Parse a Google News RSS feed into article rows."""
    rows: List[Dict[str, Any]] = []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        raise RuntimeError(f"Could not parse RSS feed: {exc}")
    for item in root.findall(".//item"):
        title_el = item.find("title")
        link_el = item.find("link")
        if title_el is None or not title_el.text:
            continue
        title = html.unescape(title_el.text.strip())
        # Google News puts "Title - Source" in the title; split it
        source = None
        if " - " in title:
            title, source = title.rsplit(" - ", 1)
        src_el = item.find("source")
        if src_el is not None and src_el.text:
            source = src_el.text.strip()
        pub = None
        pub_el = item.find("pubDate")
        if pub_el is not None and pub_el.text:
            try:
                pub = parsedate_to_datetime(pub_el.text).strftime("%Y-%m-%d %H:%M")
            except (TypeError, ValueError):
                pub = pub_el.text
        snippet = None
        desc_el = item.find("description")
        if desc_el is not None and desc_el.text:
            txt = re.sub(r"<[^>]+>", " ", desc_el.text)
            txt = html.unescape(txt)
            snippet = re.sub(r"\s+", " ", txt).strip() or None
        rows.append({
            "query": query or None,
            "topic": topic or None,
            "title": title,
            "link": link_el.text.strip() if link_el is not None and link_el.text else None,
            "source": source,
            "publishedAt": pub,
            "snippet": snippet,
        })
    return rows


def build_feed_url(query: str, topic: str, time_filter: str) -> str:
    """Build the Google News RSS URL for a keyword query or a topic feed."""
    ceid = f"{COUNTRY}:{LANGUAGE.split('-')[0]}"
    if topic:
        return (f"https://news.google.com/rss/headlines/section/topic/"
                f"{topic}?hl={quote(LANGUAGE)}&gl={quote(COUNTRY)}"
                f"&ceid={quote(ceid)}")
    full_q = query + TIME_SUFFIX.get(time_filter, "")
    return (f"https://news.google.com/rss/search?q={quote(full_q)}"
            f"&hl={quote(LANGUAGE)}&gl={quote(COUNTRY)}&ceid={quote(ceid)}")


def fetch_articles(query: str, topic: str, time_filter: str,
                   max_items: int) -> List[Dict[str, Any]]:
    """Fetch and parse one feed with a small retry loop."""
    url = build_feed_url(query, topic, time_filter)
    headers = {"User-Agent": USER_AGENT}
    last_exc: Exception | None = None
    for attempt in range(3):
        try:
            r = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
            r.raise_for_status()
            rows = parse_rss(r.text, query, topic)
            return rows[:max_items]
        except Exception as exc:  # noqa: BLE001
            last_exc = exc
            print(f"feed fetch failed (attempt {attempt + 1}/3): {exc}",
                  file=sys.stderr)
            if attempt < 2:
                time.sleep(1.0 * (attempt + 1))
    raise RuntimeError(f"Feed fetch failed after 3 attempts: {last_exc}")


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="gnews-scraper",
        description="Free Google News RSS CLI (single language: en-US).")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--query", help="Keyword search, e.g. 'artificial intelligence'")
    group.add_argument("--topic", choices=TOPICS,
                       help="Topic feed: " + ", ".join(TOPICS))
    parser.add_argument("--time-filter", default="anytime",
                        choices=["anytime"] + list(TIME_SUFFIX),
                        help="Keyword search time window (default: anytime)")
    parser.add_argument("--max-items", type=int, default=50,
                        help="Max articles to return (free version cap: 200)")
    args = parser.parse_args()

    max_items = max(1, min(200, args.max_items))
    rows = fetch_articles(args.query or "", args.topic or "",
                          args.time_filter, max_items)
    json.dump(rows, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")
    print(f"Done — {len(rows)} article(s).", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

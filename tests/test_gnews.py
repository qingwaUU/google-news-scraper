"""Unit tests for gnews_scraper.py pure helpers (no network needed)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from gnews_scraper import build_feed_url, parse_rss  # noqa: E402

SAMPLE_RSS = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
<channel>
  <item>
    <title>Big News Happened - Example Times</title>
    <link>https://news.google.com/rss/articles/abc</link>
    <pubDate>Mon, 01 Dec 2026 10:30:00 GMT</pubDate>
    <description>&lt;a href=&quot;x&quot;&gt;Big News Happened&lt;/a&gt; &lt;b&gt;A short lede.&lt;/b&gt;</description>
    <source url="https://example.com">Example Times</source>
  </item>
  <item>
    <title>No Source Here</title>
    <link>https://news.google.com/rss/articles/def</link>
    <pubDate>not a date</pubDate>
    <description></description>
  </item>
</channel>
</rss>
"""


def test_parse_rss_fields():
    rows = parse_rss(SAMPLE_RSS, "ai", "")
    assert len(rows) == 2
    r = rows[0]
    assert r["title"] == "Big News Happened"
    assert r["source"] == "Example Times"
    assert r["link"] == "https://news.google.com/rss/articles/abc"
    assert r["publishedAt"] == "2026-12-01 10:30"
    assert r["query"] == "ai"
    assert r["topic"] is None
    assert "A short lede." in r["snippet"]
    assert "<" not in r["snippet"]
    # second item: no " - " split, no source element
    r2 = rows[1]
    assert r2["title"] == "No Source Here"
    assert r2["source"] is None
    assert r2["snippet"] is None
    assert r2["publishedAt"] == "not a date"


def test_parse_rss_title_source_split():
    rows = parse_rss(SAMPLE_RSS, "", "TECHNOLOGY")
    assert rows[0]["query"] is None
    assert rows[0]["topic"] == "TECHNOLOGY"


def test_build_feed_url_query():
    url = build_feed_url("artificial intelligence", "", "lastDay")
    assert url.startswith("https://news.google.com/rss/search?q=")
    assert "when%3A1d" in url or "when:1d" in url
    assert "hl=en-US" in url and "gl=US" in url
    assert "ceid=US%3Aen" in url or "ceid=US:en" in url


def test_build_feed_url_topic():
    url = build_feed_url("", "TECHNOLOGY", "anytime")
    assert url.startswith(
        "https://news.google.com/rss/headlines/section/topic/TECHNOLOGY?")
    assert "when:" not in url


def test_build_feed_url_anytime_has_no_suffix():
    assert "when:" not in build_feed_url("x", "", "anytime")


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
    print("all tests passed")

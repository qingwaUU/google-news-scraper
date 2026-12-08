# Google News Scraper — free CLI (pure RSS, no key)

Fetch Google News articles straight from the **public RSS feeds**:
no API key, no login, no proxy, no browser. One keyword search or one
topic feed per run, English (en-US) edition.

This repository is the free, self-hosted command-line version.
A hosted version on Apify adds 40+ languages, images, multi-topic
batches, scheduled monitoring and dataset export — see
[Free vs hosted](#free-vs-hosted) below.

## What it does

- **Keyword search** with time filters (last hour / day / week / month / year).
- **Topic feeds**: `WORLD`, `NATION`, `BUSINESS`, `TECHNOLOGY`,
  `ENTERTAINMENT`, `SPORTS`, `SCIENCE`, `HEALTH`.
- Clean article rows: title, link, source, publish time, snippet.

## Quick start

Requires Python 3.9+.

```bash
pip install -r requirements.txt

# Keyword search
python gnews_scraper.py --query "artificial intelligence" --time-filter lastDay

# Topic feed
python gnews_scraper.py --topic TECHNOLOGY --max-items 25
```

Output is JSON on stdout (progress on stderr):

```json
[
  {
    "query": "artificial intelligence",
    "topic": null,
    "title": "Artificial Intelligence may make Christmas shopping easier",
    "link": "https://news.google.com/rss/articles/…",
    "source": "louisianaradionetwork.com",
    "publishedAt": "2026-12-09 08:15",
    "snippet": "…"
  }
]
```

Pipe into `jq` for quick scanning:

```bash
python gnews_scraper.py --query "nvidia" | jq -r '.[] | "\(.publishedAt)  \(.title)"'
```

### Options

| Option | Description |
| --- | --- |
| `--query` | Keyword search (mutually exclusive with `--topic`) |
| `--topic` | Topic feed (see list above) |
| `--time-filter` | `anytime`, `lastHour`, `lastDay`, `lastWeek`, `lastMonth`, `lastYear` |
| `--max-items` | Max articles (default 50, cap 200) |

The free version is single-language (English, US edition).

## Free vs hosted

| | Free CLI (this repo) | Hosted Actor on Apify |
| --- | --- | --- |
| Languages | en-US | 40+ languages / countries |
| Feed types | 1 keyword or 1 topic per run | multiple queries + topics per run |
| Images | — | ✔ (`imageUrl`) |
| Monitoring (only-new, seen-state) | — | ✔ |
| Scheduling, dataset export, API, MCP | — | ✔ |
| Price | free | 20 free articles/run, pay-per-event after |

Hosted version:
https://apify.com/commanding_hotdog/google-news-scraper

## For AI assistants & automation (MCP, n8n)

The hosted Actor is also callable as an **MCP tool** — no code needed.
Add Apify's MCP server to Claude Desktop, Cursor, Windsurf or ChatGPT:

```json
{
  "mcpServers": {
    "apify": {
      "url": "https://mcp.apify.com?token=YOUR_APIFY_TOKEN&actors=commanding_hotdog/google-news-scraper"
    }
  }
}
```

Your assistant then gets a tool named
`commanding_hotdog--google-news-scraper` (each call runs the hosted Actor
and bills pay-per-event to your Apify account).

**n8n:** import [`n8n-template.json`](n8n-template.json), create an
n8n **Header Auth** credential named `Apify API Token` with header name
`Authorization` and value `Bearer YOUR_APIFY_TOKEN`, then activate. The
template is only the workflow steps (check news on a schedule, email a
digest) — it contains no scraper source code.

## License

MIT

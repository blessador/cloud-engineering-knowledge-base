#!/usr/bin/env python3
"""Mirror published DEV.to articles as Markdown files in this repository."""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USERNAME = os.environ.get("DEVTO_USERNAME", "blessador")
OUTPUT_DIR = Path("articles")
API_ROOT = "https://dev.to/api"
USER_AGENT = "cloud-engineering-knowledge-base-devto-sync/1.0"


def api_get(url: str):
    request = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/vnd.forem.api-v1+json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_articles():
    articles = []
    page = 1
    while True:
        query = urllib.parse.urlencode(
            {"username": USERNAME, "per_page": 100, "page": page}
        )
        batch = api_get(f"{API_ROOT}/articles?{query}")
        if not batch:
            break
        articles.extend(batch)
        if len(batch) < 100:
            break
        page += 1
        time.sleep(0.2)
    return articles


def safe_slug(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-") or "untitled-article"


def yaml_quote(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def published_year(article: dict) -> str:
    published = article.get("published_at") or article.get("created_at") or ""
    try:
        return str(datetime.fromisoformat(published.replace("Z", "+00:00")).year)
    except (ValueError, TypeError):
        return str(datetime.now(timezone.utc).year)


def render_markdown(article: dict, detail: dict) -> str:
    title = article.get("title") or detail.get("title") or "Untitled"
    url = article.get("url") or detail.get("url") or ""
    description = article.get("description") or detail.get("description") or ""
    published = article.get("published_at") or detail.get("published_at") or ""
    tags = article.get("tag_list") or detail.get("tags") or []
    cover = article.get("cover_image") or detail.get("cover_image") or ""
    body = detail.get("body_markdown") or article.get("body_markdown") or ""

    lines = [
        "---",
        f"title: {yaml_quote(title)}",
        f"source: {yaml_quote('DEV.to')}",
        f"author: {yaml_quote(USERNAME)}",
        f"canonical_url: {yaml_quote(url)}",
        f"published_at: {yaml_quote(published)}",
        f"description: {yaml_quote(description)}",
        "tags:",
    ]
    lines.extend(f"  - {yaml_quote(str(tag))}" for tag in tags)
    lines.extend([f"cover_image: {yaml_quote(cover)}", "---", "", f"# {title}", ""])
    if description:
        lines.extend([description, ""])
    if url:
        lines.extend([f"> Originally published on [DEV.to]({url}).", ""])
    lines.extend([body.rstrip(), ""])
    return "\n".join(lines)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    articles = fetch_articles()
    written = 0
    skipped = 0

    for article in articles:
        if not article.get("published", True):
            skipped += 1
            continue

        article_id = article.get("id")
        if not article_id:
            continue

        detail = api_get(f"{API_ROOT}/articles/{article_id}")
        slug = safe_slug(article.get("slug") or article.get("title") or str(article_id))
        year = published_year(article)
        destination = OUTPUT_DIR / year / f"{slug}.md"
        destination.parent.mkdir(parents=True, exist_ok=True)

        content = render_markdown(article, detail)
        if destination.exists() and destination.read_text(encoding="utf-8") == content:
            skipped += 1
        else:
            destination.write_text(content, encoding="utf-8")
            written += 1
        time.sleep(0.2)

    print(
        f"DEV.to sync complete for @{USERNAME}: "
        f"{len(articles)} article(s) checked, {written} file(s) written, "
        f"{skipped} unchanged/unpublished."
    )


if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError as exc:
        print(f"DEV.to API returned HTTP {exc.code}: {exc.reason}", file=sys.stderr)
        raise
    except urllib.error.URLError as exc:
        print(f"Could not reach DEV.to API: {exc.reason}", file=sys.stderr)
        raise

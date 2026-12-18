#!/usr/bin/env python3
"""Mirror published DEV.to articles as Markdown files in this repository.

The public DEV.to API is rate-limited. This script spaces requests, honours
Retry-After, retries HTTP 429 responses, and only fetches article details when
an article is new or its updated_at timestamp has changed.
"""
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
from email.utils import parsedate_to_datetime
from pathlib import Path

USERNAME = os.environ.get("DEVTO_USERNAME", "blessador")
OUTPUT_DIR = Path("articles")
STATE_FILE = Path(".devto-sync-state.json")
API_ROOT = "https://dev.to/api"
USER_AGENT = "cloud-engineering-knowledge-base-devto-sync/1.1"
MIN_REQUEST_INTERVAL = 6.5
MAX_RETRIES = 6
_last_request_at = 0.0


def api_get(url: str):
    global _last_request_at

    for attempt in range(MAX_RETRIES):
        wait = MIN_REQUEST_INTERVAL - (time.monotonic() - _last_request_at)
        if wait > 0:
            time.sleep(wait)

        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "application/vnd.forem.api-v1+json",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                _last_request_at = time.monotonic()
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            _last_request_at = time.monotonic()
            if exc.code != 429 or attempt == MAX_RETRIES - 1:
                raise

            retry_after = exc.headers.get("Retry-After")
            delay = None
            if retry_after:
                try:
                    delay = float(retry_after)
                except ValueError:
                    try:
                        retry_date = parsedate_to_datetime(retry_after)
                        delay = (retry_date - datetime.now(timezone.utc)).total_seconds()
                    except (TypeError, ValueError, OverflowError):
                        delay = None

            if delay is None or delay <= 0:
                delay = min(60 * (2 ** attempt), 300)
            delay = min(max(delay, 15), 600)
            print(
                f"DEV.to rate limit (HTTP 429). Waiting {int(delay)} seconds "
                f"before retry {attempt + 2}/{MAX_RETRIES}...",
                flush=True,
            )
            time.sleep(delay)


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
    return articles


def safe_slug(value: str) -> str:
    value = re.sub(r"[^a-z0-9]+", "-", value.lower().strip())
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


def load_state():
    if not STATE_FILE.exists():
        return {}
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        print("Warning: sync state file is unreadable; rebuilding article state.")
        return {}


def save_state(state: dict):
    temporary = STATE_FILE.with_suffix(".tmp")
    temporary.write_text(
        json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    temporary.replace(STATE_FILE)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    state = load_state()
    articles = fetch_articles()
    written = 0
    unchanged = 0
    unpublished = 0

    for article in articles:
        if not article.get("published", True):
            unpublished += 1
            continue

        article_id = article.get("id")
        if not article_id:
            continue

        article_key = str(article_id)
        source_updated = article.get("updated_at") or article.get("published_at") or ""
        previous = state.get(article_key, {})
        if previous.get("updated_at") == source_updated and previous.get("path"):
            existing_path = Path(previous["path"])
            if existing_path.exists():
                unchanged += 1
                continue

        detail = api_get(f"{API_ROOT}/articles/{article_id}")
        slug = safe_slug(article.get("slug") or article.get("title") or article_key)
        year = published_year(article)
        destination = OUTPUT_DIR / year / f"{slug}.md"
        destination.parent.mkdir(parents=True, exist_ok=True)

        content = render_markdown(article, detail)
        destination.write_text(content, encoding="utf-8")
        state[article_key] = {
            "updated_at": source_updated,
            "path": destination.as_posix(),
        }
        save_state(state)
        written += 1
        print(f"Saved: {destination}", flush=True)

    print(
        f"DEV.to sync complete for @{USERNAME}: {len(articles)} article(s) checked, "
        f"{written} file(s) written/updated, {unchanged} unchanged, "
        f"{unpublished} unpublished skipped."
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

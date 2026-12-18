# Cloud Engineering Knowledge Base

A curated archive of technical articles, notes, and practical knowledge covering cloud engineering, DevOps, Linux, Kubernetes, networking, and security.

This repository also keeps a Markdown backup of my published [DEV.to articles](https://dev.to/blessador).

## Browse articles

**[Explore the 2026 Articles →](https://github.com/blessador/cloud-engineering-knowledge-base/tree/main/articles/2026)**

Browse the published technical articles archived for 2026, including cloud engineering, infrastructure as code, security, and DevOps.

## DEV.to article synchronization

Published articles from **@blessador** are automatically retrieved through the public DEV.to API and stored as Markdown files under `articles/<year>/`.

- **Automation:** GitHub Actions
- **Schedule:** Every 30 minutes, plus manual runs
- **Format:** Markdown with title, description, tags, publication date, cover image URL, and canonical DEV.to link
- **Authentication:** No DEV.to token is required for public articles. GitHub Actions uses the repository's built-in token with contents write permission.
- **Rate-limit handling:** Requests are spaced, HTTP 429 responses are retried, and article details are fetched only for new or updated articles.

### Run the sync manually

1. Open the repository's **Actions** tab.
2. Select **Sync DEV.to articles**.
3. Select **Run workflow** and confirm.

The first run imports currently published articles and may take several minutes because the public API is rate-limited. Later runs check for new or updated articles and avoid re-fetching unchanged article bodies. The workflow does not delete archived files if an article is removed or unpublished on DEV.to.

## Repository structure

```text
.
├── articles/
│   └── <year>/
│       └── <article-slug>.md
├── .github/
│   └── workflows/
│       └── sync-devto.yml
├── scripts/
│   └── sync_devto.py
├── .devto-sync-state.json
└── README.md
```

## Topics

Cloud Engineering · AWS · Microsoft Azure · DevOps · Linux · Kubernetes · Networking · Cloud Security

---

Maintained by [Valentine Stephen](https://github.com/blessador).
